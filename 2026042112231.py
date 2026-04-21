"""综合报告生成"""
import json
import argparse
from pathlib import Path
from datetime import datetime

def load_report(path):
    if not Path(path).exists():
        return {}
    return json.loads(Path(path).read_text(encoding='utf-8'))

def render_report(reports, template):
    ai = reports.get('ai', {})
    comp = reports.get('compliance', {})
    qual = reports.get('quality', {})
    
    overall = ai.get('overall', {})
    ai_score = overall.get('ai_score', 0)
    
    if ai_score > 70:
        ai_level = '🔴 浓郁（建议大幅修改）'
    elif ai_score > 40:
        ai_level = '🟡 中等（建议针对性优化）'
    else:
        ai_level = '🟢 较淡（保持即可）'
    
    top_words_md = '\n'.join(
        f"| {w} | {c} | 替换为更具体的描写 |"
        for w, c in list(ai.get('top_ai_words', {}).items())[:10]
    ) or '| - | - | 暂无 |'
    
    suspicious_md = '\n\n'.join(
        f"**{p['chapter']}**（命中 {p['ai_word_hits']} 个 AI 词）：\n> {p['text']}"
        for p in ai.get('suspicious_paragraphs', [])[:5]
    ) or '_暂无明显问题段落_'
    
    comp_summary = comp.get('summary', {})
    comp_high = comp_summary.get('by_level', {}).get('high', 0)
    comp_med = comp_summary.get('by_level', {}).get('medium', 0)
    
    qual_overall = qual.get('overall', {})
    lazy = qual_overall.get('lazy_writing', {})
    lazy_md = '\n'.join(f"- `{k}` × {v}" for k, v in lazy.items()) or '_无明显偷懒_'
    
    content = template.format(
        date=datetime.now().strftime('%Y-%m-%d %H:%M'),
        total_chars=overall.get('total_chars', 0),
        total_chapters=overall.get('total_chapters', 0),
        ai_score=ai_score,
        ai_level=ai_level,
        top_ai_words=top_words_md,
        suspicious_paragraphs=suspicious_md,
        compliance_total=comp_summary.get('total_issues', 0),
        compliance_high=comp_high,
        compliance_medium=comp_med,
        lazy_writing=lazy_md,
        platform=comp.get('platform', 'generic')
    )
    
    return content

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--ai', default='ai_report.json')
    p.add_argument('--compliance', default='compliance_report.json')
    p.add_argument('--quality', default='quality_report.json')
    p.add_argument('--outline', default='outline_report.json')
    p.add_argument('--template', default='templates/report_template.md')
    p.add_argument('--output', required=True)
    args = p.parse_args()
    
    reports = {
        'ai': load_report(args.ai),
        'compliance': load_report(args.compliance),
        'quality': load_report(args.quality),
        'outline': load_report(args.outline)
    }
    
    template = Path(args.template).read_text(encoding='utf-8')
    content = render_report(reports, template)
    
    Path(args.output).write_text(content, encoding='utf-8')
    print(f"✅ Report generated: {args.output}")
