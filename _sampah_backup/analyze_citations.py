import re

with open('bab2_dump.txt', 'r', encoding='utf-8') as f:
    lines = f.readlines()

text_lines = []
for l in lines:
    # remove the prefix [line_num] [Style: ...]
    cleaned = re.sub(r'^\[\d+\]\s*\[Style:[^\]]+\]\s*', '', l)
    text_lines.append(cleaned)

full_text = ''.join(text_lines)

# Find actual citations [1], [2], [14, 15], etc.
cites = re.findall(r'\[(\d+(?:\s*,\s*\d+)*)\]', full_text)
citation_numbers = []
for c in cites:
    nums = [int(n.strip()) for n in c.split(',')]
    citation_numbers.extend(nums)

print('Actual citations in text:', sorted(set(citation_numbers)))

# Check citation order of first appearance
first_seen = {}
for c in cites:
    for n in c.split(','):
        num = int(n.strip())
        if num not in first_seen:
            first_seen[num] = len(first_seen) + 1

print('\nFirst appearance order:')
for num, order in sorted(first_seen.items(), key=lambda x: x[1]):
    print(f'Order {order}: [{num}]')
