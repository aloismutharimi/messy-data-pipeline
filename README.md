# B2B Distributor — Messy Data Cleaning Pipeline

An automated, reusable Python pipeline designed to clean a highly corrupted B2B distribution sales export. This project demonstrates handling real-world data engineering challenges: whitespace in headers, mixed date formats, text typos, missing values, and mathematical inconsistencies.

## The Business Problem
The raw dataset (`b2b_invoices.csv`) contained over 6,000 rows of sales data, but it was unusable for analysis. The data was riddled with:
- Inconsistent column names (massive trailing spaces).
- Five different date formats (e.g., `2026-12-02`, `02/12/2026`, `12-02-2026`).
- Text typos in categories, segments, and customer names.
- Missing quantities, revenues, and costs.

## The Solution: `pipeline.py`
Instead of cleaning the data interactively (which is not reproducible), I built a reusable `DataCleaningPipeline` class. It uses a step-by-step method chain to clean the data and logs every decision it makes.

### Key Cleaning Decisions Documented:
1. **Column Headers:** Stripped all whitespace and converted to lowercase to prevent `KeyError` bugs.
2. **Date Parsing:** Used `pd.to_datetime(format='mixed')` to handle the chaotic mix of US and UK date formats.
3. **Text Standardization:** Created mapping dictionaries to fix typos (e.g., `esgA` -> `segA`, `copy apper` -> `copy paper`).
4. **Missing Value Imputation (The Math Rescue):** 
   - **Quantity:** Imputed by dividing `Revenue / Unit Price`.
   - **Revenue:** Imputed by multiplying `Quantity * Unit Price`.
   - **Cost:** Imputed by subtracting `Revenue - Margin`.
5. **Segment Imputation:** Filled missing segments based on the most common segment for that specific product category.
6. **Junk Row Removal:** Only dropped 6 rows where both the product name and product ID were missing.

## How to Run
1. Install requirements:
   ```bash
   python -m pip install pandas numpy
   ```
2. Run the pipeline:
    ```bash
    python pipeline.py
    ```
3. The script will output a cleaning log on the terminal and save the cleaned dataset as `b2b_invoices_cleaned.csv`.