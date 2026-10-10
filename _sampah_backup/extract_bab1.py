with open('thesis_extracted.txt', 'r', encoding='utf-8') as f:
    text = f.read()

import re
match = re.search(r'(Latar Belakang.*?)(BAB 2|Dasar Teori)', text, re.DOTALL)
if match:
    print(match.group(1)[:4000])
else:
    print("Not found")
