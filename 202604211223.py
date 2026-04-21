"""文学质量与重复检测"""
import re
import json
import argparse
from pathlib import Path
from collections import Counter

class QualityAnalyzer:
    def analyze_repetition(self, text, min_len=8):
        sentences = re.split(r'[。！？\n]', text)
        sentences = [s.strip() for s in sentences if len(s.strip()) >= min_len]
        counter = Counter(sentences)
        return {s: c for s, c in counter.items() if c >= 3}
    
    def analyze_high_freq_phrases(self, text):
        phrases = re.findall(r'[\u4e00-\u9fa5]{4}', text)
        counter = Counter(phrases)
        return dict(counter.most_common(30))
    
    def analyze_punctuation(self, text):
        total = len(text)
        return {
            'ellipsis': text.count('…') + text.count('...'),
            'exclamation': text.count('！'),
            'question': text.count('？'),
            'em_dash': text.count('——'),
            'total_chars': total,
            'ellipsis_per_1k': round((text.count('…') + text.count('...')) / max(total, 1) * 1000, 2)
        }
    
    def detect_lazy_writing(self, text):
        lazy_phrases = [
            '不再赘述', '暂且不表', '按下不表', '具体过程',
            '总之', '反正', '不管怎样', '言归正传',
            '美得不可方物', '强得离谱', '帅得没边',
            '不知过了多久', '时间一晃', '此处省略'
        ]
        results = {}
        for phrase in lazy_phrases:
            count = text.count(phrase)
            if count > 0:
                results[phrase] = count
        return results
    
    def analyze_pace(self, chapters):
        lengths = [ch['char_count'] for ch in chapters]
        if not lengths:
            return {}
        avg = sum(lengths) / len(lengths)
        return {
            'avg_chapter_length': round(avg, 0),
            'max': max(lengths),
            'min': min(lengths),
            'too_uniform': (max(lengths) - min(lengths)) / max(avg, 1) < 0.3
        }
    
    def analyze(self, chapters):
        all_text = '\n'.join(ch['content'] for ch in chapters)
        
        return {
            'overall': {
                'total_chars': len(all_text),
                'total_chapters': len(chapters),
                'punctuation': self.analyze_punctuation(all_text),
                'lazy_writing': self.detect_lazy_writing(all_text),
                'pace': self.analyze_pace(chapters),
                'repetitive_sentences': self.analyze_repetition(all_text),
                'high_freq_phrases': self.analyze_high_freq_phrases(all_text)
            },
            'chapters': [
                {
                    'title': ch['title'],
                    'char_count': ch['char_count'],
                    'paragraph_count': len(ch['paragraphs']),
                    'lazy_writing': self.detect_lazy_writing(ch['content'])
                }
                for ch in chapters
            ]
        }

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--input', required=True)
    p.add_argument('--output', required=True)
    args = p.parse_args()
    
    chapters = json.loads(Path(args.input).read_text(encoding='utf-8'))
    analyzer = QualityAnalyzer()
    report = analyzer.analyze(chapters)
    
    Path(args.output).write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding='utf-8'
    )
    print(f"✅ Quality analysis complete")
