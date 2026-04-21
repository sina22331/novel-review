"""大纲偏离：提取关键信息供 Claude 语义对比"""
import re
import json
import argparse
from pathlib import Path

class OutlineChecker:
    def extract_chapter_info(self, ch):
        text = ch['content']
        
        characters = set()
        for m in re.finditer(
            r'([\u4e00-\u9fa5]{2,4})(?:说道|说|道|笑道|喊道|问道|答道|叹道)',
            text
        ):
            characters.add(m.group(1))
        
        locations = set()
        for m in re.finditer(
            r'(?:在|到|去|来到|抵达)([\u4e00-\u9fa5]{2,6})',
            text
        ):
            loc = m.group(1)
            if len(loc) >= 2:
                locations.add(loc)
        
        dialogues = re.findall(
            r'[「""\'"]([^「」""\'"]{5,100})[」""\'"]',
            text
        )
        
        return {
            'title': ch['title'],
            'char_count': ch['char_count'],
            'characters': list(characters)[:20],
            'locations': list(locations)[:10],
            'dialogue_samples': dialogues[:5],
            'opening_300': text[:300],
            'ending_300': text[-300:] if len(text) > 300 else text
        }
    
    def analyze(self, chapters, outline):
        return {
            'outline': outline,
            'chapters_summary': [self.extract_chapter_info(ch) for ch in chapters],
            'total_chapters': len(chapters),
            'instruction': (
                '请基于 outline 与 chapters_summary 进行语义级对比，输出：\n'
                '1. 主线推进度（每章符合度评分）\n'
                '2. 人物 OOC 检测\n'
                '3. 设定冲突\n'
                '4. 伏笔追踪（已埋/已回收/被遗忘）'
            )
        }

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--text', required=True)
    p.add_argument('--outline', required=True)
    p.add_argument('--output', required=True)
    args = p.parse_args()
    
    chapters = json.loads(Path(args.text).read_text(encoding='utf-8'))
    outline = Path(args.outline).read_text(encoding='utf-8')
    
    checker = OutlineChecker()
    report = checker.analyze(chapters, outline)
    
    Path(args.output).write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding='utf-8'
    )
    print(f"✅ Prepared {len(chapters)} chapters for outline comparison")
