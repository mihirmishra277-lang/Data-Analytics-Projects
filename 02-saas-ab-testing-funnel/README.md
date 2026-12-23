# SaaS A/B Testing & Funnel Conversion Analysis

## Business Problem
A SaaS product team redesigned its signup and checkout flow (`treatment`) to reduce drop-off. Before rolling it out to 100% of users, we evaluate whether the new flow produces a statistically significant lift in purchase conversion.

## Tech Stack
- **Python:** `pandas`, `numpy`, `scipy.stats`, `matplotlib`, `seaborn`
- **Statistics:** Sample Ratio Mismatch (Chi-Square), Two-Proportion Z-Test, 95% Confidence Intervals

## How to Run
```bash
python generate_ab_data.py
python ab_analysis.py
```

## Key Resume Bullet Points
- Designed and analyzed an **A/B test across 20,000 users**, validating randomization via a **Sample Ratio Mismatch (SRM) Chi-Square test** and measuring conversion lift with a **two-proportion Z-test**.
- Built a **4-stage product funnel analysis** segmented by device (Mobile vs. Desktop), quantifying drop-off bottlenecks and recommending a full rollout based on statistically significant conversion gains.

