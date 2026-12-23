# Indian Lower-Court Case Pendency and Disposal Analyzer

An Excel dashboard over 80.9M case records filed in India's lower courts, 2010–2018, from the Development Data Lab (devdatalab.org) eCourts data.

## Pipeline
1. **DuckDB**: raw CSV to Parquet (`convert.py`); top 700 act names extracted (`top_acts.py`).
2. **AI labelling**: the 700 highest-volume act names (about 73M cases) mapped to categories with Gemini (`label_acts.py`), then rule-based fixes for births/deaths registration and arbitration (`patch_labels.py`).
3. **Aggregation**: 80,130-row fact table and district lookup (`build_tables.py`, `fix_keys.py`); medians and calendar-year disposals (`extra.py`).
4. **Excel**: Data Model, DAX measures, pivots, slicers, dashboard.

## Findings (filed 2016–2018, labelled case types)
- Cheque bounce is slowest: 26% decided within one year vs 52% overall; 7% of cases, 11% of pending.
- Median time to disposal (2016 filings): cheque bounce 816 days, civil suits 706, women and child protection 657, against 93 for motor vehicle cases.
- Orissa (31%) and Bihar (36%) lag well below what their case mix predicts (52% and 50%, using national rates by category).
- Civil suits are 15% of cases but 22% of pending; 32% decided within one year.

- Delhi has the largest cheque bounce share of pending cases (26%), so it is heavy but does not dominate.
- Long-running cases are spread out: the 10% of districts with the most hold 35% of them and 31% of filings.

Some Bihar districts (Gaya, Bhojpur, Muzaffarpur, Vaishali) have decision dates for under 7% of cases, against a median of 82% among large districts. This is very likely a recording gap. Excluding the five districts below 20%, Bihar's one-year figure is 38%, not 36%.

The case-mix comparison was calculated from `fact_cases.csv` and is not a measure in the workbook.

## Label accuracy
42 of 50 (84%) in a hand-check of the model's original labels (`acts_validation_sample.csv`). Six misses were births/deaths registration acts, for which the model had no category, and one was arbitration. Both were fixed by rule afterwards, so 84% describes the model before those fixes.

## Limitations
- Medians are approximate (DuckDB `approx_quantile`).
- Calendar-year disposals include only cases filed from 2010, and stop at 2018 because later decisions are incomplete.
- For current figures use the NJDG portal (njdg.ecourts.gov.in); this dataset ends with 2018 filings.
- The Insights sheet holds static values and does not follow slicers.
- Decision dates are cut off at 31 March 2020. "Pending" means no decision date in the data.
- eCourts coverage varies by state and year. Older filing years may over-represent cases still open when courts were digitised, so do not read the rise in one-year disposal as courts getting faster.
- Cases with invalid decision dates stay in the denominator and do not count as decided.
- The headline figures exclude cases with no act record or an unlabelled or unclear act.
- Data is de-identified and only aggregates are used.
