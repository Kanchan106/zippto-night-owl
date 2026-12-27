# Zippto Night Owl - Night Delivery Experiment Analysis

An end-to-end data analytics project evaluating the business impact of a free-delivery experiment during night hours for a food delivery platform.

**Live Dashboard:** https://zippto-night-owl-4vwztq8mpaweardkekjkwr.streamlit.app/

**GitHub Repository:** https://github.com/Kanchan106/zippto-night-owl

---

## 1. Project Overview

Food delivery operations during night hours can have different operational costs and profitability patterns compared with daytime operations.

This project analyzes night-delivery performance and evaluates whether offering free delivery improves customer engagement while maintaining contribution profitability.

The analysis compares two experiment groups:

- **Control:** Customers in the control group.
- **Free Delivery:** Customers assigned to the free-delivery treatment group.

The objective is to understand whether increased night-order activity translates into sustainable business performance.

## 2. Business Questions

1. How do day and night delivery operations compare?
2. Which cities have the highest and lowest night contribution?
3. How does night-order activity vary over time?
4. Does free delivery increase night-order frequency?
5. Does the free-delivery experiment improve or reduce contribution profitability?
6. Is the observed conversion difference statistically significant?

## 3. Tools and Technologies

- Python
- SQL
- DuckDB
- Pandas
- Streamlit
- Plotly
- Git and GitHub

## 4. Key Findings

### Overall Post-Launch Performance

| Metric | Result |
|---|---:|
| Delivered Orders | 173,726 |
| GMV | INR 97,003,805.44 |
| Total Contribution | INR 12,984,588.50 |

### Experiment Analysis

- Night orders per assigned user increased by approximately **14.85%** in the free-delivery group.
- Night conversion was approximately 21.18% in the control group and 21.53% in the free-delivery group.
- The conversion difference was not statistically significant (p-value = 0.377).
- Contribution per night order deteriorated from approximately INR -11.17 in the control group to INR -35.74 in the free-delivery group.

**Business Interpretation:** Free delivery increased night-order frequency, but the additional activity came with substantially worse contribution profitability. The results do not establish a statistically significant conversion improvement.

## 5. City-Level Insights

Night contribution per order was negative across all four analyzed cities, while daytime contribution per order was positive.

This highlights the need to evaluate night operations separately rather than relying only on overall business performance.

## 6. Interactive Dashboard

The Streamlit dashboard provides:

- Key business performance indicators.
- City-wise Day vs Night contribution comparisons.
- Weekly order trends.
- Experiment group comparisons.
- Interactive filters for city, hour band, week, and experiment group.

**Explore the live dashboard:**

https://zippto-night-owl-4vwztq8mpaweardkekjkwr.streamlit.app/

## 7. Project Structure

```text
zippto-night-owl/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── notebooks/
│
├── reports/
│
├── dashboard/
│   ├── app.py
│   ├── prepare_dashboard_data.py
│   ├── dashboard_data.csv
│   └── experiment_summary.csv
│
├── run_sql.py
├── requirements.txt
├── .gitignore
└── README.md
```

## 8. Run Locally

### Step 1: Clone the repository

```bash
git clone https://github.com/Kanchan106/zippto-night-owl
cd zippto-night-owl
```

### Step 2: Create a virtual environment

```bash
python -m venv .venv
```

### Step 3: Activate the virtual environment

For Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Run the dashboard

```bash
streamlit run dashboard/app.py
```

The dashboard will open in your browser.

## 9. Data Preparation

**SQL Analysis Requirements:** The SQL analysis script (`run_sql.py`) requires the original raw and processed datasets in the expected `data/raw/` and `data/processed/` directories. These source datasets are not included in the GitHub repository.

The script `dashboard/prepare_dashboard_data.py` prepares aggregated datasets for the dashboard.

It performs the following operations:

1. Loads processed order and experiment datasets.
2. Joins the datasets using customer identifiers.
3. Calculates weekly and city-wise performance metrics.
4. Aggregates the results.
5. Generates the dashboard CSV files.

**Note:** To regenerate the dashboard datasets, the original processed source datasets must be available in the expected `data/processed/` directory.

Run the preparation script using:

```bash
python dashboard/prepare_dashboard_data.py
```

The existing aggregated CSV files in the `dashboard/` directory can be used to run the dashboard without regenerating them.

## 10. Methodology

The project uses Python and SQL for data inspection, cleaning, validation, aggregation, and experiment analysis.

The experiment analysis compares customer-level metrics across the control and free-delivery groups. Statistical testing is used to evaluate whether the observed conversion difference is significant.

Dashboard datasets are aggregated to avoid exposing individual customer and order identifiers.

## 11. Limitations

- The findings apply to the analyzed dataset and experiment period.
- Increased order frequency does not automatically indicate improved profitability.
- Statistical significance and business impact must be evaluated separately.
- Further investigation is required to identify operational drivers of negative night contribution.

## 12. Conclusion

The analysis demonstrates that free delivery can increase night-order activity without necessarily improving business profitability.

A sustainable night-delivery strategy should consider contribution margin, city-level performance, and operational costs alongside customer engagement.

---

**Project:** Zippto Night Owl

**Category:** Data Analytics | SQL | Python | Business Intelligence