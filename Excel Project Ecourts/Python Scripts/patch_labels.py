import pandas as pd
p = r"C:\ecourts\agg\acts_labeled.csv"
m = pd.read_csv(p)
reg = m.act_name.str.contains(r"birth|death|\brbd\b", case=False, regex=True, na=False) & (m.category == "Other / Unclear")
arb = m.act_name.str.contains("arbitration", case=False, na=False)
print("Births/Deaths acts:", int(reg.sum()), "| cases:", int(m.loc[reg, "cases"].sum()))
print("Arbitration acts  :", int(arb.sum()), "| cases:", int(m.loc[arb, "cases"].sum()))
m.loc[reg, ["category", "confidence"]] = ["Civil Registration (Births & Deaths)", "high"]
m.loc[arb, ["category", "confidence"]] = ["Consumer & Commercial", "high"]
m.to_csv(p, index=False)
print("\nOther / Unclear now:", int(m.loc[m.category == "Other / Unclear", "cases"].sum()), "cases")
print(m.groupby("category").cases.sum().sort_values(ascending=False).head(20).to_string())
