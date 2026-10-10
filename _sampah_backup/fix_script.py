import re

with open('build_full_proposal_ppt.py', 'r', encoding='utf-8') as f:
    code = f.read()

# Replace patterns like:
# var = p.add_run(EXPR)
# with:
# var = p.add_run()
# var.text = EXPR

def fix_add_run(match):
    var_name = match.group(1)
    p_name = match.group(2)
    arg = match.group(3)
    return f"{var_name} = {p_name}.add_run()\n        {var_name}.text = {arg}"

fixed = re.sub(r'(\w+)\s*=\s*(\w+)\.add_run\((.+?)\)', fix_add_run, code)

with open('build_full_proposal_ppt.py', 'w', encoding='utf-8') as f:
    f.write(fixed)

print("build_full_proposal_ppt.py fixed successfully")
