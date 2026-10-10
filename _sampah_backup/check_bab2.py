import re

with open('bab2_dump.txt', 'r', encoding='utf-8') as f:
    text = f.read()

print('=== 1. TYPO CHECKS ===')
patterns = [
    r'User Acceptence Testing',
    r'Indikator',
    r'Antar Muka',
    r'antar muka',
    r'di bawah',
    r'berikut',
    r'star schema',
    r'dim_time dim_product',
    r'You tap',
    r'postgre\b'
]

for p in patterns:
    m = re.findall(rf'.{{0,35}}{p}.{{0,35}}', text, re.IGNORECASE)
    print(f'Pattern [{p}]: found {len(m)}')
    for match in m[:3]:
        print('  ...', match.replace('\n', ' '), '...')

print('\n=== 2. FRASA RUJUKAN GAMBAR/TABEL TERLARANG ===')
forbidden = [
    r'gambar di bawah',
    r'tabel di bawah',
    r'gambar berikut',
    r'tabel berikut',
    r'sebagaimana terlihat di bawah'
]
for p in forbidden:
    m = re.findall(rf'.{{0,35}}{p}.{{0,35}}', text, re.IGNORECASE)
    print(f'Forbidden [{p}]: found {len(m)}')
    for match in m:
        print('  ...', match.replace('\n', ' '), '...')

print('\n=== 3. CITATION ANALYSIS ===')
cites = re.findall(r'\[(\d+(?:,\s*\d+)*)\]', text)
print('Total citation occurrences:', len(cites))
# Flatten and count unique
all_nums = []
for c in cites:
    for n in c.split(','):
        all_nums.append(int(n.strip()))
print('Min citation:', min(all_nums) if all_nums else 'None')
print('Max citation:', max(all_nums) if all_nums else 'None')
print('Unique citation count:', len(set(all_nums)))
print('Sorted unique citations:', sorted(set(all_nums)))
