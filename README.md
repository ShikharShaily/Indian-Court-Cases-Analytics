# Indian Lower-Court Case Pendency and Disposal Analyzer

An AI-assisted judicial data analytics project analysing **80.9 million lower-court case records across India (2010–2018)** to investigate case pendency, disposal timelines, legal case categories and regional differences in judicial performance.

Built using **Python, DuckDB, Google Gemini AI, Microsoft Excel, Power Query and DAX**, the project transforms large-scale judicial records into structured analytical datasets and an interactive Excel dashboard.

---

## Project Overview

India's lower courts handle a substantial volume of litigation, with disposal timelines varying considerably across case types and geographical regions.

This project analyses historical eCourts data to identify patterns in case disposal, understand which categories contribute disproportionately to pending cases, and examine differences in judicial disposal performance across districts and states.

A key component of the project is the use of **Google Gemini AI for automated legal act classification**, converting unstructured act names into meaningful analytical categories.

## Technology Stack

| Technology | Application |
|---|---|
| Python | Data processing and pipeline automation |
| DuckDB | Large-scale data processing and aggregation |
| Parquet | Efficient analytical data storage |
| Google Gemini AI | AI-assisted legal act classification |
| Microsoft Excel | Analytical modelling and dashboard development |
| Power Query | Data transformation |
| Power Pivot | Data modelling |
| DAX | Measures and analytical calculations |

---

## Data Processing & Analytical Pipeline

The project processes approximately 80.9 million case records through a multi-stage analytical pipeline.

### 1. Data Processing – DuckDB & Python
- Processed raw judicial CSV datasets using DuckDB.
- Converted large datasets into Parquet format for efficient analytical processing.
- Extracted the 700 most frequently occurring legal act names.
- Built an aggregated fact table containing 80,130 rows and a district lookup table.

### 2. AI-Assisted Legal Act Classification – Google Gemini AI
- Used Google Gemini AI to classify the 700 highest-volume legal act names into meaningful legal categories.
- These act names represented approximately 73 million case records.
- Implemented rule-based corrections for birth and death registration acts and arbitration classifications.
- Validated model-generated classifications using a manually reviewed sample of 50 act names.

**Classification validation:** 42 out of 50 original AI classifications were correct, representing 84% accuracy before subsequent rule-based corrections.

### 3. Data Modelling & Aggregation
- Built structured analytical fact and district lookup tables.
- Calculated approximate median disposal times.
- Aggregated calendar-year disposal statistics.
- Prepared datasets for Excel Data Model integration.

### 4. Excel Dashboard Development
- Developed an analytical data model using Power Pivot.
- Created DAX measures for case pendency and disposal analysis.
- Built pivot tables and interactive slicers.
- Designed an executive-style dashboard for exploring judicial performance and case distribution.

---

## Key Findings

The following findings focus on labelled case types and cases filed between 2016 and 2018 unless otherwise specified.

### 1. Case Disposal Efficiency

Cheque bounce cases demonstrated particularly long disposal timelines.

- Only 26% were decided within one year, compared with 52% across all labelled case types.
- They represented 7% of cases but accounted for 11% of pending cases.
- Median disposal time for cases filed in 2016 was 816 days.

### 2. Disposal Time Across Case Categories

| Case Category | Median Disposal Time (Days) |
|---|---:|
| Cheque Bounce | 816 |
| Civil Suits | 706 |
| Women & Child Protection | 657 |
| Motor Vehicle Cases | 93 |

### 3. Regional Judicial Performance

Comparing state-level one-year disposal rates against expected rates based on national disposal rates for each case category revealed significant differences.

| State | Observed Disposal | Case-Mix Expected |
|---|---:|---:|
| Orissa | 31% | 52% |
| Bihar | 36% | 50% |

This comparison helps distinguish differences in disposal outcomes from differences in the composition of cases.

### 4. Civil Litigation & Pending Cases

- Civil suits represented 15% of cases.
- They accounted for 22% of pending cases.
- Only 32% were decided within one year.

### 5. Geographic Concentration of Long-Running Cases

- The 10% of districts with the highest number of long-running cases accounted for 35% of such cases.
- These districts represented 31% of total filings.

### 6. Cheque Bounce Cases in Delhi

Delhi accounted for the largest state-level share of pending cheque bounce cases at 26%, indicating a substantial concentration without representing the entirety of the national backlog.

---

## Data Quality & Validation

Data quality checks were an important part of the analytical process.

One significant issue was identified in Bihar, where certain districts, including Gaya, Bhojpur, Muzaffarpur and Vaishali, had decision dates recorded for fewer than 7% of cases.

This contrasts with a median of 82% among large districts and indicates a likely recording gap.

Excluding the five districts with decision-date coverage below 20% increases Bihar's one-year disposal figure from 36% to 38%.

### AI Classification Validation

A manually reviewed sample of 50 act names produced the following results:

- 42 correctly classified.
- 8 initially misclassified.
- Six errors involved birth/death registration acts, for which the model had no suitable category.
- One error involved arbitration.
- Rule-based corrections were subsequently implemented for both classification issues.

The 84% accuracy figure therefore represents the original AI classification before these corrections.

---

## Limitations & Considerations

- The dataset covers cases filed between 2010 and 2018, not current court statistics.
- Decision dates are limited to 31 March 2020.
- Pending cases are defined as cases without a decision date in the dataset.
- Median disposal times are approximate, calculated using DuckDB's `approx_quantile`.
- Calendar-year disposal statistics include cases filed from 2010 and stop at 2018 because later decisions are incomplete.
- eCourts coverage varies by state and year. Older filing years may over-represent cases still open when courts were digitised. Therefore, increasing one-year disposal rates should not automatically be interpreted as improving judicial efficiency.
- Cases with invalid decision dates remain in the denominator but are not counted as decided.
- Headline findings exclude cases without an act record or with unlabelled or unclear acts.
- The Excel Insights sheet contains static values and does not respond to dashboard slicers.
- The state case-mix comparison was calculated separately from `fact_cases.csv` and is not a measure within the Excel workbook.

---

## Data Source

**Development Data Lab – eCourts Dataset**

Website: https://devdatalab.org/

The analysis uses de-identified judicial records and aggregated outputs. No personally identifiable case information is presented.

For current Indian judicial pendency statistics, refer to the National Judicial Data Grid:

https://njdg.ecourts.gov.in/

---

## Project Objective

The objective is to demonstrate how large-scale data processing, AI-assisted classification and business intelligence tools can be combined to extract meaningful insights from complex public-sector datasets.

The project showcases practical applications of:

- Large-scale data processing.
- AI-assisted data classification.
- Data cleaning and validation.
- Analytical data modelling.
- SQL and Python-based workflows.
- Statistical and comparative analysis.
- Business intelligence and dashboard development.
