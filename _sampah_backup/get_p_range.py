with open('thesis_extracted.txt', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for line in lines:
    for p_num in range(120, 155):
        if line.startswith(f"P{p_num} "):
            print(line, end='')
