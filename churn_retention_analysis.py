from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"


def ensure_dirs() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    OUTPUT_DIR.mkdir(exist_ok=True)


def create_customer_data(customers: int = 1800, seed: int = 84) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    signup_dates = pd.to_datetime(
        rng.choice(pd.date_range("2024-01-01", "2025-12-31", freq="D"), size=customers)
    )
    plans = rng.choice(["Basic", "Standard", "Premium"], size=customers, p=[0.42, 0.38, 0.20])
    regions = rng.choice(["North", "South", "East", "West"], size=customers, p=[0.26, 0.24, 0.22, 0.28])
    support_tickets = rng.poisson(lam=1.3, size=customers)
    monthly_charges = np.select(
        [plans == "Basic", plans == "Standard", plans == "Premium"],
        [
            rng.normal(24, 4, customers),
            rng.normal(49, 7, customers),
            rng.normal(89, 12, customers),
        ],
    )
    active_months = np.clip(rng.gamma(shape=2.4, scale=5.0, size=customers).astype(int) + 1, 1, 30)
    engagement_score = np.clip(rng.normal(68, 17, customers), 5, 100)

    churn_logit = (
        -1.0
        + (plans == "Basic") * 0.55
        + (support_tickets >= 3) * 0.75
        + (engagement_score < 45) * 1.15
        + (active_months <= 3) * 0.65
        - (plans == "Premium") * 0.45
        - (engagement_score > 80) * 0.55
    )
    churn_probability = 1 / (1 + np.exp(-churn_logit))
    churned = rng.binomial(1, churn_probability)
    churn_reasons = rng.choice(
        ["Price", "Poor onboarding", "Low usage", "Missing features", "Support experience"],
        size=customers,
        p=[0.24, 0.21, 0.29, 0.16, 0.10],
    )
    churn_reasons = np.where(churned == 1, churn_reasons, "Active")

    df = pd.DataFrame(
        {
            "customer_id": [f"CUST-{i:05d}" for i in range(1, customers + 1)],
            "signup_date": signup_dates,
            "plan": plans,
            "region": regions,
            "monthly_charge": monthly_charges.round(2),
            "active_months": active_months,
            "support_tickets": support_tickets,
            "engagement_score": engagement_score.round(1),
            "churned": churned,
            "churn_reason": churn_reasons,
        }
    )
    df["signup_month"] = df["signup_date"].dt.to_period("M").dt.to_timestamp()
    df["customer_lifetime_value"] = (df["monthly_charge"] * df["active_months"]).round(2)
    return df.sort_values("signup_date")


def analyze_churn(df: pd.DataFrame) -> dict[str, pd.DataFrame | pd.Series | float]:
    churn_by_plan = df.groupby("plan")["churned"].mean().sort_values(ascending=False)
    churn_by_region = df.groupby("region")["churned"].mean().sort_values(ascending=False)
    churn_reason = df[df["churned"] == 1]["churn_reason"].value_counts(normalize=True)
    lifetime_by_plan = df.groupby("plan")["customer_lifetime_value"].mean().sort_values(ascending=False)
    cohort = df.pivot_table(
        index="signup_month",
        columns="active_months",
        values="customer_id",
        aggfunc="count",
        fill_value=0,
    )
    cohort_retention = cohort.gt(0).cumsum(axis=1)
    cohort_retention = cohort_retention.div(cohort_retention.iloc[:, 0], axis=0).fillna(0)

    return {
        "overall_churn": float(df["churned"].mean()),
        "avg_lifetime_months": float(df["active_months"].mean()),
        "avg_clv": float(df["customer_lifetime_value"].mean()),
        "churn_by_plan": churn_by_plan,
        "churn_by_region": churn_by_region,
        "churn_reason": churn_reason,
        "lifetime_by_plan": lifetime_by_plan,
        "cohort_retention": cohort_retention.iloc[:, :12],
    }


def save_bar(series: pd.Series, title: str, ylabel: str, filename: str, percent: bool = False) -> None:
    fig, ax = plt.subplots(figsize=(9, 5))
    series.plot(kind="bar", ax=ax, color="#826a2c")
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    ax.set_xlabel("")
    ax.tick_params(axis="x", rotation=25)
    ax.grid(axis="y", alpha=0.25)
    if percent:
        ax.set_ylim(0, max(series.max() * 1.25, 0.1))
        ax.yaxis.set_major_formatter(PercentFormatter(1.0))
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / filename, dpi=160)
    plt.close(fig)


def create_charts(results: dict[str, pd.DataFrame | pd.Series | float]) -> None:
    save_bar(results["churn_by_plan"], "Churn Rate by Plan", "Churn Rate", "churn_by_plan.png", True)
    save_bar(results["churn_reason"], "Primary Churn Reasons", "Share of Churned Customers", "churn_reasons.png", True)
    save_bar(results["lifetime_by_plan"], "Average Customer Lifetime Value by Plan", "Average CLV", "clv_by_plan.png")

    cohort = results["cohort_retention"]
    fig, ax = plt.subplots(figsize=(11, 6))
    image = ax.imshow(cohort.values, aspect="auto", cmap="YlGnBu", vmin=0, vmax=1)
    ax.set_title("Cohort Retention Matrix")
    ax.set_xlabel("Active Month Number")
    ax.set_ylabel("Signup Month")
    ax.set_xticks(range(len(cohort.columns)))
    ax.set_xticklabels(cohort.columns)
    ax.set_yticks(range(len(cohort.index)))
    ax.set_yticklabels([idx.strftime("%Y-%m") for idx in cohort.index])
    fig.colorbar(image, ax=ax, label="Retention")
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "cohort_retention.png", dpi=160)
    plt.close(fig)


def write_report(results: dict[str, pd.DataFrame | pd.Series | float]) -> None:
    plan = results["churn_by_plan"].index[0]
    reason = results["churn_reason"].index[0]
    best_ltv_plan = results["lifetime_by_plan"].index[0]

    report = f"""# Customer Retention & Churn Analysis

## Executive Summary

This report analyzes simulated subscription customer data to identify churn patterns, customer lifetime trends, and retention improvement opportunities.

## Key KPIs

- Overall churn rate: {results["overall_churn"]:.1%}
- Average customer lifetime: {results["avg_lifetime_months"]:.1f} months
- Average customer lifetime value: ${results["avg_clv"]:,.0f}
- Highest churn plan: {plan}
- Highest customer lifetime value plan: {best_ltv_plan}

## Main Insights

- {plan} customers churn at the highest rate, indicating pricing, onboarding, or value perception issues in the entry segment.
- The leading churn reason is `{reason}`, which should be treated as the first retention improvement area.
- {best_ltv_plan} customers produce the strongest lifetime value, so upgrades and premium adoption can improve revenue durability.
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
"""
    (OUTPUT_DIR / "churn_retention_report.md").write_text(report, encoding="utf-8")


def main() -> None:
    ensure_dirs()
    df = create_customer_data()
    df.to_csv(DATA_DIR / "customer_churn_data.csv", index=False)
    results = analyze_churn(df)
    create_charts(results)
    write_report(results)
    print("Task 2 complete: churn dataset, charts, and report created.")


if __name__ == "__main__":
    main()
