from text_buffer import find_lines, keyword_spans
assert find_lines('Hello\nworld\nHELLO', 'hello') == [1, 3]
assert keyword_spans('if x: return x') == [(0, 2), (6, 12)]
print('Editor model tests passed')
