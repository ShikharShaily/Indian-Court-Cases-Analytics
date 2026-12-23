import duckdb
con = duckdb.connect()
F = 'C:/ecourts/excel/fact_cases.csv'; D = 'C:/ecourts/excel/dim_district.csv'
T = "types={'state_code':'VARCHAR','dist_code':'VARCHAR'}"
con.execute(f"CREATE TABLE fact AS SELECT * FROM read_csv('{F}', {T})")
con.execute(f"CREATE TABLE dim AS SELECT * FROM read_csv('{D}', {T})")

print("=== Unmapped districts (cases in fact) ===")
print(con.sql("""SELECT f.state_code, f.dist_code, SUM(f.cases) AS cases FROM fact f
  LEFT JOIN dim d USING (state_code, dist_code) WHERE d.district_name IS NULL GROUP BY 1,2""").df().to_string(index=False))

con.execute("""INSERT INTO dim
  SELECT m.state_code, m.dist_code, 'Unmapped district ' || m.dist_code,
         (SELECT any_value(state_name) FROM dim x WHERE x.state_code = m.state_code)
  FROM (SELECT DISTINCT f.state_code, f.dist_code FROM fact f
        LEFT JOIN dim d USING (state_code, dist_code) WHERE d.district_name IS NULL) m""")

con.execute("""COPY (SELECT 'D'||state_code||'-'||dist_code AS district_key, state_code, dist_code, district_name, state_name
  FROM dim ORDER BY 1) TO 'C:/ecourts/excel/dim_district.csv' (HEADER)""")
con.execute("""COPY (SELECT 'D'||state_code||'-'||dist_code AS district_key, * FROM fact
  ORDER BY year, state_code, dist_code, category) TO 'C:/ecourts/excel/fact_cases.csv' (HEADER)""")

print("\n=== Final checks ===")
print(con.sql("SELECT COUNT(*) AS dim_rows, COUNT(DISTINCT 'D'||state_code||'-'||dist_code) AS unique_keys, COUNT(*) FILTER (WHERE state_name IS NULL) AS null_state FROM dim").df().to_string(index=False))
print(con.sql("SELECT COUNT(*) AS fact_rows, SUM(cases) AS total_cases FROM fact").df().to_string(index=False))
