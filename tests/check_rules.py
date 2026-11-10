import sys
sys.path.insert(0, ".")
import database, pandas as pd
from basket_analysis import mine_association_rules

eng = database.get_engine()
with eng.connect() as conn:
    df = pd.read_sql('SELECT f.id_transaksi, p.product_name, p.product_category FROM warehouse.fact_sales_transaction_item f JOIN warehouse.dim_product p ON f.product_id = p.product_id WHERE f.is_manual_name = false', conn)

rules, total, cat_map = mine_association_rules(df)
seen = set()
unique_rules = []
for _, r in rules.iterrows():
    pair = tuple(sorted([r['antecedent'], r['consequent']]))
    if pair not in seen:
        seen.add(pair)
        unique_rules.append(r)

u_df = pd.DataFrame(unique_rules)
for idx, r in u_df.head(20).iterrows():
    cat_a = cat_map.get(r['antecedent'])
    cat_b = cat_map.get(r['consequent'])
    print(f"{r['antecedent']} ({cat_a}) + {r['consequent']} ({cat_b}) -> Lift: {r['lift']:.2f}x | Conf: {r['confidence']*100:.1f}% | Supp: {r['support']*100:.2f}%")
