"""Apply validated line edits, track revision history, produce a unified diff, and compute syntax-highlight and search statistics."""
from difflib import unified_diff
from text_buffer import keyword_spans, find_lines

def base_run(data):
    original = data['text']
    lines = original.splitlines()
    history = []
    for edit in data['edits']:
        i = edit['line'] - 1
        op = edit['operation']
        if op == 'insert' and 0 <= i <= len(lines):
            lines.insert(i, edit['text'])
        elif op == 'replace' and 0 <= i < len(lines):
            lines[i] = edit['text']
        elif op == 'delete' and 0 <= i < len(lines):
            lines.pop(i)
        else:
            raise ValueError('Invalid edit')
        history.append({'operation': op, 'line': i + 1, 'line_count': len(lines)})
    text = '\n'.join(lines)
    return {'text': text, 'revisions': history, 'matches': find_lines(text, data['query']), 'keywords': len(keyword_spans(text)), 'diff': list(unified_diff(original.splitlines(), lines, fromfile='before', tofile='after', lineterm=''))}


from history_manager import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
