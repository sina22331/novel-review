"""AI 味检测核心脚本"""
import re
import json
import argparse
from pathlib import Path
from collections import Counter

class AIStyleDetector:
    def __init__(self, words_file, patterns_file):
        self.ai_words = json.loads(Path(words_file).read_text(encoding='utf-8'))
        self.ai_patterns = json.loads(Path(patterns_file).read_text(encoding='utf-8'))
    
    def detect_words(self, text):
        results = {}
        for category, words in self.ai_words.items():
            for word in words:
                count = text.count(word)
                if count > 0:
                    results[word] = {
                        'category': category,
                        'count': count,
                        'density_per_10k': round(count / max(len(text), 1) * 10000, 2)
                    }
        return results
    
    def detect_patterns(self, text):
        results = {}
        for item in self.ai_patterns:
            try:
                matches = re.findall(item['pattern'], text)
                if matches:
                    results[item['name']] = {
                        'count': len(matches),
                        'examples': [str(m)[:50] for m in matches[:3]]
                    }
            except re.error:
                continue
        return results
    
    def detect_structure(self, paragraphs):
        if not paragraphs:
            return {}
        
        lengths = [len(p) for p in paragraphs]
        avg = sum(lengths) / len(lengths)
        variance = sum((l - avg) ** 2 for l in lengths) / len(lengths)
        cv = (variance ** 0.5) / avg if avg > 0 else 0
        
        markers = ['也许', '或许', '总之', '毕竟', '终究', '原来', '不过', '罢了']
        sub_count = sum(
            1 for p in paragraphs
            if any(m in p[-15:] for m in markers)
        )
        
        return {
            'avg_paragraph_length': round(avg, 1),
            'length_cv': round(cv, 3),
            'too_uniform': cv < 0.5,
            'sublimation_ratio': round(sub_count / len(paragraphs), 2),
            'sublimation_overuse': sub_count / len(paragraphs) > 0.4
        }
    
    def calculate_score(self, words, patterns, structure, total_chars):
        wc = sum(v['count'] for v in words.values())
        word_score = min(40, wc / max(total_chars, 1) * 1000 * 8)
        
        pc = sum(v['count'] for v in patterns.values())
        pattern_score = min(30, pc / max(total_chars, 1) * 1000 * 6)
        
        struct_score = 0
        if structure.get('too_uniform'):
            struct_score += 15
        if structure.get('sublimation_overuse'):
            struct_score += 15
        
        return round(word_score + pattern_score + struct_score, 1)
    
    def analyze(self, chapters):
        report = {
            'overall': {},
            'chapters': [],
            'top_ai_words': {},
            'suspicious_paragraphs': []
        }
        
        all_counter = Counter()
        all_text = ''
        all_paras = []
        
        for ch in chapters:
            text = ch['content']
            paras = ch['paragraphs']
            all_text += text + '\n'
            all_paras.extend(paras)
            
            wr = self.detect_words(text)
            pr = self.detect_patterns(text)
            sr = self.detect_structure(paras)
            score = self.calculate_score(wr, pr, sr, len(text))
            
            for w, info in wr.items():
                all_counter[w] += info['count']
            
            for idx, para in enumerate(paras):
                hits = sum(
                    1 for words in self.ai_words.values()
                    for w in words if w in para
                )
                if hits >= 3 and len(para) > 50:
                    report['suspicious_paragraphs'].append({
                        'chapter': ch['title'],
                        'paragraph_index': idx,
                        'text': para[:200] + ('...' if len(para) > 200 else ''),
                        'ai_word_hits': hits
                    })
            
            report['chapters'].append({
                'title': ch['title'],
                'ai_score': score,
                'word_issues': len(wr),
                'pattern_issues': len(pr),
                'structure': sr
            })
        
        gw = self.detect_words(all_text)
        gp = self.detect_patterns(all_text)
        gs = self.detect_structure(all_paras)
        
        report['overall'] = {
            'total_chars': len(all_text),
            'total_chapters': len(chapters),
            'ai_score': self.calculate_score(gw, gp, gs, len(all_text)),
            'word_issues_count': len(gw),
            'pattern_issues': gp,
            'structure': gs
        }
        report['top_ai_words'] = dict(all_counter.most_common(20))
        report['suspicious_paragraphs'] = sorted(
            report['suspicious_paragraphs'],
            key=lambda x: -x['ai_word_hits']
        )[:30]
        
        return report

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--input', required=True)
    p.add_argument('--words', default='references/ai_cliche_words.json')
    p.add_argument('--patterns', default='references/ai_patterns.json')
    p.add_argument('--output', required=True)
    args = p.parse_args()
    
    chapters = json.loads(Path(args.input).read_text(encoding='utf-8'))
    detector = AIStyleDetector(args.words, args.patterns)
    report = detector.analyze(chapters)
    
    Path(args.output).write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding='utf-8'
    )
    print(f"✅ AI Style Score: {report['overall']['ai_score']}/100")
