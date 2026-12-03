"""Shared semantic annotations for translated prose and reading reports."""
import re

from . import user_profile
from .schemas import obj

VERSION = 3
KINDS = ('motivation', 'claim', 'method', 'evidence', 'limit')
FIELDS = {'kind': {'type': 'string', 'enum': list(KINDS)}, 'focus': {'type': 'boolean'}}
SCHEMA = {'type': 'array', 'items': obj({'quote': {'type': 'string'}, **FIELDS})}
RULE = ('标注只作旁注，正文独立完整。只选值得回看的短句，普通段落可不标，每段至多一处。'
        'quote 须逐字出自本次写出的正文，不跨段、公式或 Markdown 标记，不超过 100 字。'
        'kind 按句意选择：motivation 为作者开展本研究的具体缘由，例如尚未解决的问题、既有方法的瓶颈及其后果。'
        '遇到这样的原句优先选取；泛泛背景无需标注，不推测作者意图。claim 为作者的核心主张，method 为具体方法或机制，evidence 为实际观察或实验证据，'
        'limit 为本研究结论的关键前提、失败情形或适用边界。不要把作者主张当成已验证的证据。'
        '只有直接回应所给研究主线或本篇关注问题时 focus 才为 true，不要求凑齐颜色。')


def focus_context(paper):
    return '\n'.join(value for value in (user_profile.mainline_context(),
                    paper.get('reading_focus', '') if paper.get('ai_recommended') else '') if value)


def checked(rows, paragraphs, *, focus=True):
    marks = []
    if not isinstance(rows, list):
        return marks
    used = set()
    for row in rows:
        if not isinstance(row, dict) or row.get('kind') not in KINDS:
            continue
        quote = row.get('quote')
        if not isinstance(quote, str) or not quote.strip() or len(quote) > 100 or re.search(r'[$`\n]|\*\*|\\[()\[\]]', quote):
            continue
        hits = [i for i, p in enumerate(paragraphs) if isinstance(p, str) and quote in p]
        if len(hits) != 1 or hits[0] in used or paragraphs[hits[0]].count(quote) != 1:
            continue
        used.add(hits[0])
        marks.append({'quote': quote, 'kind': row['kind'], 'focus': bool(focus and row.get('focus') is True)})
        if len(marks) == 3:
            break
    return marks
