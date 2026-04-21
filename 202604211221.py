"""文本提取：支持 .txt / .docx / .epub / .md"""
import argparse
from pathlib import Path

def extract(input_path):
    path = Path(input_path)
    suffix = path.suffix.lower()
    
    if suffix in ('.txt', '.md'):
        return path.read_text(encoding='utf-8')
    
    elif suffix == '.docx':
        from docx import Document
        doc = Document(path)
        return '\n'.join(p.text for p in doc.paragraphs)
    
    elif suffix == '.epub':
        from ebooklib import epub
        from bs4 import BeautifulSoup
        book = epub.read_epub(path)
        text = []
        for item in book.get_items():
            if item.get_type() == 9:  # ITEM_DOCUMENT
                soup = BeautifulSoup(item.get_content(), 'html.parser')
                text.append(soup.get_text())
        return '\n'.join(text)
    
    else:
        raise ValueError(f"Unsupported format: {suffix}")

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--input', required=True)
    p.add_argument('--output', required=True)
    args = p.parse_args()
    
    text = extract(args.input)
    Path(args.output).write_text(text, encoding='utf-8')
    print(f"✅ Extracted {len(text)} chars to {args.output}")
