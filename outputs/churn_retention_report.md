# Customer Retention & Churn Analysis

## Executive Summary

This report analyzes simulated subscription customer data to identify churn patterns, customer lifetime trends, and retention improvement opportunities.

## Key KPIs

- Overall churn rate: 33.6%
- Average customer lifetime: 12.3 months
- Average customer lifetime value: $582
- Highest churn plan: Basic
- Highest customer lifetime value plan: Premium

## Main Insights

- Basic customers churn at the highest rate, indicating pricing, onboarding, or value perception issues in the entry segment.
- The leading churn reason is `Low usage`, which should be treated as the first retention improvement area.
- Premium customers produce the strongest lifetime value, so upgrades and premium adoption can improve revenue durability.
- Low engagement and early-tenure customers are the riskiest group and need intervention during onboarding.

## Recommendations

- Create a 30-day onboarding journey focused on activation, tutorials, and first-value milestones.
- Offer targeted retention campaigns to Basic-plan customers before renewal or cancellation.
- Monitor customers with low engagement and multiple support tickets as high-risk accounts.
- Use plan-level customer lifetime value to prioritize upgrade campaigns and account success resources.

## Output Files

- `data/customer_churn_data.csv`
- `outputs/churn_by_plan.png`
- `outputs/churn_reasons.png`
- `outputs/clv_by_plan.png`
- `outputs/cohort_retention.png`
