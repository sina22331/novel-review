"""按章节切分文本，输出结构化 JSON"""
import re
import json
import argparse
from pathlib import Path

CHAPTER_PATTERN = re.compile(
    r'(第[\d零一二三四五六七八九十百千万]+[章回节卷][^\n]{0,50})',
    re.MULTILINE
)

def split_chapters(text):
    parts = CHAPTER_PATTERN.split(text)
    chapters = []
    
    if len(parts) == 1:
        return [{
            'index': 0,
            'title': '全文',
            'content': text,
            'char_count': len(text),
            'paragraphs': [p for p in text.split('\n') if p.strip()]
        }]
    
    if parts[0].strip():
        chapters.append({
            'index': 0,
            'title': '序言/楔子',
            'content': parts[0].strip(),
            'char_count': len(parts[0]),
            'paragraphs': [p for p in parts[0].split('\n') if p.strip()]
        })
    
    for i in range(1, len(parts), 2):
        title = parts[i].strip()
        content = parts[i+1].strip() if i+1 < len(parts) else ''
        chapters.append({
            'index': len(chapters),
            'title': title,
            'content': content,
            'char_count': len(content),
            'paragraphs': [p for p in content.split('\n') if p.strip()]
        })
    
    return chapters

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--input', required=True)
    p.add_argument('--output', required=True)
    args = p.parse_args()
    
    text = Path(args.input).read_text(encoding='utf-8')
    chapters = split_chapters(text)
    
    Path(args.output).write_text(
        json.dumps(chapters, ensure_ascii=False, indent=2),
        encoding='utf-8'
    )
    print(f"✅ Split into {len(chapters)} chapters")
