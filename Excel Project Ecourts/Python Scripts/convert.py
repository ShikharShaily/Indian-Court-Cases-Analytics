import duckdb, glob, os, time
os.makedirs("C:/ecourts/parquet", exist_ok=True)
os.makedirs("C:/ecourts/tmp", exist_ok=True)
con = duckdb.connect()
con.execute("SET temp_directory='C:/ecourts/tmp'")
con.execute("SET memory_limit='6GB'")

for f in sorted(glob.glob("C:/ecourts/raw/cases/cases_*.csv")):
    yr = os.path.basename(f)[6:10]
    out = f"C:/ecourts/parquet/cases_{yr}.parquet"
    if os.path.exists(out):
        print("skip", out); continue
    t = time.time()
    con.execute(f"""
    COPY (SELECT ddl_case_id, TRY_CAST(year AS INT) AS year, state_code, dist_code, court_no,
                 judge_position, female_defendant, female_petitioner,
                 TRY_CAST(female_adv_def AS INT) AS female_adv_def,
                 TRY_CAST(female_adv_pet AS INT) AS female_adv_pet,
                 TRY_CAST(type_name AS INT) AS type_name,
                 TRY_CAST(purpose_name AS INT) AS purpose_name,
                 TRY_CAST(disp_name AS INT) AS disp_name,
                 TRY_CAST(date_of_filing AS DATE) AS date_of_filing,
                 TRY_CAST(date_of_decision AS DATE) AS date_of_decision
          FROM read_csv('{f}', all_varchar=true, header=true))
    TO '{out}' (FORMAT parquet, COMPRESSION zstd)""")
    print(f"done {out}  {time.time()-t:.0f}s  {os.path.getsize(out)/1e6:.0f} MB", flush=True)

out = "C:/ecourts/parquet/acts_sections.parquet"
if not os.path.exists(out):
    t = time.time()
    con.execute(f"""
    COPY (SELECT ddl_case_id, TRY_CAST(act AS INT) AS act, section, TRY_CAST(criminal AS INT) AS criminal
          FROM read_csv('C:/ecourts/raw/acts/acts_sections.csv', all_varchar=true, header=true))
    TO '{out}' (FORMAT parquet, COMPRESSION zstd)""")
    print(f"done {out}  {time.time()-t:.0f}s  {os.path.getsize(out)/1e6:.0f} MB", flush=True)

print("\n=== QC BY YEAR ===")
print(con.sql("""
SELECT year, COUNT(*) AS n,
  ROUND(100.0*AVG((date_of_decision IS NULL)::INT),1) AS pct_no_decision_date,
  ROUND(100.0*AVG((disp_name IS NULL OR disp_name < 0)::INT),1) AS pct_no_disp,
  SUM((date_of_decision < date_of_filing)::INT) AS neg_duration,
  MIN(date_of_filing) AS min_filed, MAX(date_of_filing) AS max_filed,
  MAX(date_of_decision) AS max_decided, COUNT(DISTINCT state_code) AS states
FROM read_parquet('C:/ecourts/parquet/cases_*.parquet')
GROUP BY year ORDER BY year""").df().to_string(index=False))

print("\n=== ACTS ===")
print(con.execute("""SELECT COUNT(*) AS rows, COUNT(DISTINCT ddl_case_id) AS cases, COUNT(DISTINCT act) AS acts
FROM read_parquet('C:/ecourts/parquet/acts_sections.parquet')""").df().to_string(index=False))
