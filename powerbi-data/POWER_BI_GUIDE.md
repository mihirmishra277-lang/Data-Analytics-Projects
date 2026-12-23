# Power BI Dashboard Setup Guide

All Power BI-ready CSV files are in `powerbi-data/`. In **Power BI Desktop**, click **Get Data -> Text/CSV** and load the files below.

## 1. E-Commerce RFM & Retention (`01_ecommerce_transactions.csv`, `01_rfm_segment_summary.csv`)
- **Suggested Visuals:**
  - KPI Cards: `Total Revenue = SUM(total_amount)`, `Total Orders = DISTINCTCOUNT(order_id)`, `Active Customers = DISTINCTCOUNT(customer_id)`
  - Line Chart: Monthly Revenue (`order_date` by Month vs. `Total Revenue`)
  - Bar Chart: Revenue by `segment` (from `01_rfm_segment_summary.csv`)
  - Map / Bar Chart: Revenue by `country` and `category`

## 2. SaaS A/B Testing & Funnel (`02_saas_ab_test_events.csv`)
- **DAX Measures:**
  - `Conversion Rate = DIVIDE(SUM('02_saas_ab_test_events'[purchased]), COUNTROWS('02_saas_ab_test_events'))`
- **Suggested Visuals:**
  - Funnel Chart: `landing` -> `signup` -> `add_payment` -> `purchased`
  - Clustered Bar Chart: `Conversion Rate` by `device` and `group` (`control` vs `treatment`)

## 3. Sales & Supply Chain (`03_supply_chain_orders.csv`)
- **DAX Measures:**
  - `Profit Margin = DIVIDE(SUM('03_supply_chain_orders'[profit]), SUM('03_supply_chain_orders'[sales]))`
  - `On-Time Delivery % = 1 - AVERAGE('03_supply_chain_orders'[late_delivery])`
- **Suggested Visuals:**
  - KPI Cards: Total Sales, Total Profit, Profit Margin, On-Time Delivery %
  - Line Chart: Monthly Sales & Profit
  - Bar Chart: On-Time Delivery % by `ship_mode` and `region`

## 4. HR Employee Attrition (`04_hr_employees.csv`)
- **DAX Measures:**
  - `Attrition Rate = DIVIDE(COUNTROWS(FILTER('04_hr_employees', '04_hr_employees'[attrition] = "Yes")), COUNTROWS('04_hr_employees'))`
- **Suggested Visuals:**
  - KPI Card: Total Employees, `Attrition Rate`
  - Bar Chart: `Attrition Rate` by `department` and `overtime`
  - Matrix: `job_satisfaction` vs `overtime` colored by `Attrition Rate`

