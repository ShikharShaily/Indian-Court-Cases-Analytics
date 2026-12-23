import duckdb
con = duckdb.connect()
con.execute("SET temp_directory='C:/ecourts/tmp'")
con.execute("SET memory_limit='6GB'")
con.execute("CREATE TABLE lab AS SELECT act_id, category FROM read_csv('C:/ecourts/agg/acts_labeled.csv')")
A = "read_parquet('C:/ecourts/parquet/acts_sections.parquet')"

def src(yr):
    return f"""(SELECT c.state_code, l.category, c.date_of_filing AS f, c.date_of_decision AS d,
        COALESCE(c.date_of_decision BETWEEN c.date_of_filing AND DATE '2020-03-31', false) AS ok
      FROM read_parquet('C:/ecourts/parquet/cases_{yr}.parquet') c
      LEFT JOIN (SELECT ddl_case_id, act FROM {A} WHERE right(ddl_case_id,4)='{yr}') s USING (ddl_case_id)
      LEFT JOIN lab l ON s.act = l.act_id)"""

# Median days for 2016 filings. Undecided cases count as longer than any decided one.
# Anything above 1185 days means the median had not been reached by the cutoff.
con.execute(f"""COPY (
  SELECT state_code, category, COUNT(*) AS cases,
         approx_quantile(CASE WHEN ok THEN date_diff('day', f, d) ELSE 99999 END, 0.5) AS median_days
  FROM {src(2016)} WHERE category IS NOT NULL
  GROUP BY GROUPING SETS ((category), (state_code, category))
) TO 'C:/ecourts/excel/median_2016.csv' (HEADER)""")
print("median done", flush=True)

# Decisions by calendar year (only cases filed 2010 onwards are in the data)
con.execute("CREATE TABLE disp (state_code VARCHAR, decision_year INT, decided BIGINT)")
for yr in range(2010, 2019):
    con.execute(f"INSERT INTO disp SELECT state_code, year(d), COUNT(*) FROM {src(yr)} WHERE ok GROUP BY 1,2")
    print(yr, "done", flush=True)
con.execute("""COPY (SELECT state_code, decision_year, SUM(decided) AS decided FROM disp GROUP BY 1,2 ORDER BY 1,2)
  TO 'C:/ecourts/excel/disposals_by_year.csv' (HEADER)""")
