import sys
sys.path.insert(0, ".")
import database, pandas as pd
from basket_analysis import mine_association_rules

eng = database.get_engine()
with eng.connect() as conn:
    df = pd.read_sql('SELECT f.id_transaksi, p.product_name, p.product_category FROM warehouse.fact_sales_transaction_item f JOIN warehouse.dim_product p ON f.product_id = p.product_id WHERE f.is_manual_name = false', conn)

rules, total, cat_map = mine_association_rules(df)

def is_valid_bundle_pair(a, b):
    # Abaikan jika salah satu nama adalah varian langsung dari yang lain (misal Mie Polos vs Mie Telur)
    clean_a = a.upper().strip()
    clean_b = b.upper().strip()
    if clean_a in clean_b or clean_b in clean_a:
        return False
    return True

filtered_rules = rules[rules.apply(lambda r: is_valid_bundle_pair(r['antecedent'], r['consequent']), axis=1)].copy()

used_pairs = set()
recs = []

# 1. Highest Lift
for _, r in filtered_rules.sort_values(by='lift', ascending=False).iterrows():
    pair = tuple(sorted([r['antecedent'], r['consequent']]))
    if pair not in used_pairs:
        used_pairs.add(pair)
        recs.append(('Kombinasi Korelasi Terkuat (Highest Lift)', r))
        break

# 2. Highest Confidence
for _, r in filtered_rules.sort_values(by='confidence', ascending=False).iterrows():
    pair = tuple(sorted([r['antecedent'], r['consequent']]))
    if pair not in used_pairs:
        used_pairs.add(pair)
        recs.append(('Kombinasi Kepastian Tertinggi (Highest Confidence)', r))
        break

# 3. Highest Support
for _, r in filtered_rules.sort_values(by='support', ascending=False).iterrows():
    pair = tuple(sorted([r['antecedent'], r['consequent']]))
    if pair not in used_pairs:
        used_pairs.add(pair)
        recs.append(('Kombinasi Paling Sering Muncul (Highest Support)', r))
        break

for title, r in recs:
    print(f"{title}: {r['antecedent']} + {r['consequent']} | Lift: {r['lift']:.2f}x | Conf: {r['confidence']*100:.1f}% | Supp: {r['support']*100:.2f}%")

