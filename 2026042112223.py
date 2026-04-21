"""合规性检测"""
import re
import json
import argparse
from pathlib import Path

class SensitiveChecker:
    def __init__(self, rules_file, platform='generic'):
        self.rules = json.loads(Path(rules_file).read_text(encoding='utf-8'))
        self.platform = platform
    
    def check(self, chapters):
        report = {'platform': self.platform, 'issues': [], 'summary': {}}
        cat_count = {}
        
        for ch in chapters:
            text = ch['content']
            for category, items in self.rules.items():
                for item in items:
                    platforms = item.get('platforms', ['generic'])
                    if self.platform != 'generic' and self.platform not in platforms and 'generic' not in platforms:
                        continue
                    
                    word = item['word']
                    for m in re.finditer(re.escape(word), text):
                        s = max(0, m.start() - 30)
                        e = min(len(text), m.end() + 30)
                        report['issues'].append({
                            'chapter': ch['title'],
                            'category': category,
                            'level': item.get('level', 'medium'),
                            'word': word,
                            'context': text[s:e],
                            'position': m.start(),
                            'suggestion': item.get('suggestion', '建议替换或删除')
                        })
                        cat_count[category] = cat_count.get(category, 0) + 1
        
        report['summary'] = {
            'total_issues': len(report['issues']),
            'by_category': cat_count,
            'by_level': {
                'high': sum(1 for i in report['issues'] if i['level'] == 'high'),
                'medium': sum(1 for i in report['issues'] if i['level'] == 'medium'),
                'low': sum(1 for i in report['issues'] if i['level'] == 'low')
            }
        }
        return report

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--input', required=True)
    p.add_argument('--rules', default='references/sensitive_words.json')
    p.add_argument('--platform', default='generic')
    p.add_argument('--output', required=True)
    args = p.parse_args()
    
    chapters = json.loads(Path(args.input).read_text(encoding='utf-8'))
    checker = SensitiveChecker(args.rules, args.platform)
    report = checker.check(chapters)
    
    Path(args.output).write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding='utf-8'
    )
    print(f"✅ Found {report['summary']['total_issues']} compliance issues")
