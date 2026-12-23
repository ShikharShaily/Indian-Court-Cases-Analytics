import duckdb, pandas as pd
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
con = duckdb.connect()
C = "read_parquet('C:/ecourts/parquet/cases_*.parquet')"
A = "read_parquet('C:/ecourts/parquet/acts_sections.parquet')"

print("=== Decision dates by month, 2019-2022 (find where the data stops) ===")
print(con.sql(f"""
SELECT strftime(date_of_decision, '%Y-%m') AS ym, COUNT(*) AS n
FROM {C} WHERE date_of_decision BETWEEN DATE '2019-01-01' AND DATE '2022-12-31'
GROUP BY 1 ORDER BY 1""").df().to_string(index=False))

print("\n=== Acts: null share ===")
print(con.sql(f"SELECT COUNT(*) AS rows, COUNT(*) FILTER (WHERE act IS NULL) AS null_act FROM {A}").df().to_string(index=False))

con.execute(f"""
COPY (
  WITH t AS (SELECT act, COUNT(*) AS n FROM {A} WHERE act IS NOT NULL GROUP BY act),
  k AS (SELECT act, MIN(act_s) AS act_name FROM read_csv('C:/ecourts/raw/keys/act_key.csv') GROUP BY act)
  SELECT t.act AS act_id, k.act_name, t.n AS cases
  FROM t LEFT JOIN k ON t.act = k.act ORDER BY t.n DESC LIMIT 700
) TO 'C:/ecourts/agg/acts_top700.csv' (HEADER, DELIMITER ',')""")

d = pd.read_csv("C:/ecourts/agg/acts_top700.csv")
print("\n=== acts_top700.csv ===", d.shape, "| cases covered:", int(d.cases.sum()))
print(d.head(5).to_string(index=False))
print(d.iloc[345:355].to_string(index=False))
print(d.tail(5).to_string(index=False))
