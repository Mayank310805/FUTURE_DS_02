# FUTURE_DS_02 - Customer Retention & Churn Analysis

Future Interns Data Science & Analytics Task 2.

## Project Overview

This project analyzes customer retention and churn for a subscription-based business using Python. The script generates a realistic simulated customer dataset and studies churn patterns, retention risks, churn reasons, customer lifetime value, and cohort retention.

## Business Objective

Identify why customers churn, which customer groups are most at risk, and what actions can improve retention and customer lifetime value.

## Key Questions

- What is the overall churn rate?
- Which subscription plan has the highest churn?
- What are the most common churn reasons?
- Which customer segment has the highest lifetime value?
- How does retention behave across customer cohorts?

## Tools And Libraries

- Python
- pandas
- NumPy
- matplotlib

## Folder Structure

```text
FUTURE_DS_02/
  data/
    customer_churn_data.csv
  outputs/
    churn_by_plan.png
    churn_reasons.png
    churn_retention_report.md
    clv_by_plan.png
    cohort_retention.png
  requirements.txt
  churn_retention_analysis.py
  README.md
```

## How To Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the analysis:

```bash
python churn_retention_analysis.py
```

## Deliverables

- Generated customer dataset: `data/customer_churn_data.csv`
- Retention analysis report: `outputs/churn_retention_report.md`
- Churn by plan chart: `outputs/churn_by_plan.png`
- Churn reason chart: `outputs/churn_reasons.png`
- Customer lifetime value chart: `outputs/clv_by_plan.png`
- Cohort retention matrix: `outputs/cohort_retention.png`

## Summary Of Insights

- Basic customers have the highest churn rate.
- Low usage is the leading churn reason.
- Premium customers produce the strongest customer lifetime value.
- Low engagement and early-tenure customers need proactive retention support.

## Recommendations

- Build a 30-day onboarding journey focused on activation.
- Target Basic-plan customers with retention campaigns.
- Monitor customers with low engagement and multiple support tickets.
- Use lifetime value by plan to guide upgrade and customer success strategies.
