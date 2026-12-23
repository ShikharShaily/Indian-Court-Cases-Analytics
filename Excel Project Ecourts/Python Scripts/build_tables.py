import duckdb, os, time
os.makedirs("C:/ecourts/excel", exist_ok=True)
con = duckdb.connect()
con.execute("SET temp_directory='C:/ecourts/tmp'")
con.execute("SET memory_limit='6GB'")
CUT = "DATE '2020-03-31'"
con.execute("CREATE TABLE lab AS SELECT act_id, category FROM read_csv('C:/ecourts/agg/acts_labeled.csv')")

def query(yr):
    d730 = "SUM((ok_dec AND dur<=730)::INT) AS dec_730" if yr <= 2017 else "CAST(NULL AS BIGINT) AS dec_730"
    d1095 = "SUM((ok_dec AND dur<=1095)::INT) AS dec_1095" if yr <= 2016 else "CAST(NULL AS BIGINT) AS dec_1095"
    return f"""
    WITH a AS (
      SELECT s.ddl_case_id,
             COALESCE(l.category, CASE WHEN s.act IS NULL THEN 'Unknown (no act)' ELSE 'Other acts (not labeled)' END) AS category
      FROM read_parquet('C:/ecourts/parquet/acts_sections.parquet') s
      LEFT JOIN lab l ON s.act = l.act_id
      WHERE right(s.ddl_case_id, 4) = '{yr}'
    ),
    c AS (
      SELECT *, date_diff('day', date_of_filing, date_of_decision) AS dur,
             (date_of_decision IS NOT NULL AND date_of_filing IS NOT NULL
              AND date_of_decision >= date_of_filing AND date_of_decision <= {CUT}) AS ok_dec
      FROM read_parquet('C:/ecourts/parquet/cases_{yr}.parquet')
    )
    SELECT c.year, c.state_code, c.dist_code, COALESCE(a.category, 'No act record') AS category,
      COUNT(*) AS cases,
      SUM(ok_dec::INT) AS decided,
      SUM((date_of_decision IS NULL)::INT) AS pending,
      SUM((date_of_decision IS NOT NULL AND NOT ok_dec)::INT) AS bad_date,
      SUM((ok_dec AND dur<=90)::INT) AS dec_90,
      SUM((ok_dec AND dur<=365)::INT) AS dec_365,
      {d730}, {d1095},
      SUM(CASE WHEN ok_dec THEN dur ELSE 0 END) AS sum_days_decided,
      SUM((TRY_CAST(split_part(female_petitioner,' ',1) AS INT)=1)::INT) AS female_petitioner,
      SUM((TRY_CAST(split_part(female_defendant,' ',1) AS INT)=1)::INT) AS female_defendant
    FROM c LEFT JOIN a USING (ddl_case_id)
    GROUP BY c.year, c.state_code, c.dist_code, COALESCE(a.category, 'No act record')"""

for i, yr in enumerate(range(2010, 2019)):
    t = time.time()
    if i == 0: con.execute("CREATE TABLE fact AS " + query(yr))
    else:      con.execute("INSERT INTO fact " + query(yr))
    print(f"year {yr} done in {time.time()-t:.0f}s", flush=True)

con.execute("COPY (SELECT * FROM fact ORDER BY year, state_code, dist_code, category) TO 'C:/ecourts/excel/fact_cases.csv' (HEADER)")
con.execute("""COPY (
  SELECT d.state_code, d.dist_code, d.district_name, s.state_name
  FROM (SELECT state_code, dist_code, arg_max(district_name, year) AS district_name
        FROM read_csv('C:/ecourts/raw/keys/cases_district_key.csv', all_varchar=true) GROUP BY 1,2) d
  LEFT JOIN (SELECT state_code, arg_max(state_name, year) AS state_name
        FROM read_csv('C:/ecourts/raw/keys/cases_state_key.csv', all_varchar=true) GROUP BY 1) s USING (state_code)
  ORDER BY 1,2) TO 'C:/ecourts/excel/dim_district.csv' (HEADER)""")

print("\n=== CHECK 1: rows and cases by year (cases should match the QC table) ===")
print(con.sql("SELECT year, COUNT(*) AS rows, SUM(cases) AS cases, SUM(bad_date) AS bad_date, SUM(pending) AS pending FROM fact GROUP BY year ORDER BY year").df().to_string(index=False))
print("\n=== CHECK 2: districts in fact missing from dim_district ===")
print(con.sql("""SELECT COUNT(*) AS missing FROM (SELECT DISTINCT state_code, dist_code FROM fact) f
  LEFT JOIN read_csv('C:/ecourts/excel/dim_district.csv', all_varchar=true) d USING (state_code, dist_code) WHERE d.district_name IS NULL""").df().to_string(index=False))
print("\n=== PREVIEW: % decided within 1 year, filing years 2016-2018 pooled, by category ===")
print(con.sql("""SELECT category, SUM(cases) AS cases, ROUND(100.0*SUM(dec_365)/SUM(cases),1) AS pct_dec_1yr
  FROM fact WHERE year BETWEEN 2016 AND 2018 GROUP BY category ORDER BY pct_dec_1yr""").df().to_string(index=False))
print("\n=== PREVIEW: states, same cohort, states with >200k cases ===")
print(con.sql("""SELECT d.state_name, SUM(f.cases) AS cases, ROUND(100.0*SUM(f.dec_365)/SUM(f.cases),1) AS pct_dec_1yr
  FROM fact f LEFT JOIN (SELECT DISTINCT state_code, state_name FROM read_csv('C:/ecourts/excel/dim_district.csv', all_varchar=true)) d USING (state_code)
  WHERE f.year BETWEEN 2016 AND 2018 GROUP BY d.state_name HAVING SUM(f.cases) > 200000 ORDER BY pct_dec_1yr""").df().to_string(index=False))
for f in ["fact_cases.csv", "dim_district.csv"]:
    p = "C:/ecourts/excel/" + f
    print(f, round(os.path.getsize(p)/1e6, 1), "MB")
