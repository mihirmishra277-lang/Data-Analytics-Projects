# E-Commerce Customer Retention & RFM Segmentation

## Business Problem
An online retailer wants to understand customer purchasing behavior, identify high-value segments, and reduce churn by targeting at-risk buyers with personalized retention campaigns.

## Tech Stack
- **SQL (SQLite):** CTEs, window functions (`NTILE`), date arithmetic, Pareto quintile analysis
- **Python:** `pandas`, `numpy`, `matplotlib`, `seaborn`

## Project Structure
- `generate_data.py` — Generates 12 months of synthetic e-commerce transactions and loads them into `data/ecommerce.db`
- `sql_analysis.sql` — Production-style SQL queries for monthly KPIs, RFM scoring, and Pareto 80/20 checks
- `analysis.py` — Computes RFM segments, monthly cohort retention matrix, Pareto curve, and exports charts to `outputs/`

## How to Run
```bash
python generate_data.py
python analysis.py
```

## Key Resume Bullet Points
- Built an end-to-end **RFM segmentation & cohort retention pipeline** in SQL and Python across 1,200+ customers, identifying that the top 20% of customers drive ~50%+ of total revenue.
- Designed a **monthly cohort retention heatmap** to pinpoint post-purchase drop-off windows and recommended targeted win-back campaigns for **At Risk** and **Hibernating** segments.

