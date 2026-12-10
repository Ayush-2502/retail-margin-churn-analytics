"""End-to-end ETL, SQL validation, chart generation, and dashboard data export."""

from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parent.parent
RAW_CSV = ROOT / "data" / "raw" / "superstore.csv"
PROCESSED_DIR = ROOT / "data" / "processed"
SQL_OUT_DIR = PROCESSED_DIR / "sql_outputs"
SQL_DIR = ROOT / "sql"
FIG_DIR = ROOT / "reports" / "figures"
DASHBOARD_DIR = ROOT / "dashboard"
DB_PATH = ROOT / "data" / "retail_analytics.db"


def assign_discount_band(discount: float) -> str:
    if discount == 0:
        return "0% (Full Price)"
    if discount <= 0.20:
        return "1%-20% (Low)"
    if discount <= 0.40:
        return "21%-40% (Moderate)"
    return ">40% (Heavy)"


def prepare_star_schema(raw_csv: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    df = pd.read_csv(raw_csv, encoding="latin1")
    df["order_date_dt"] = pd.to_datetime(df["order_date"])
    df["ship_date_dt"] = pd.to_datetime(df["ship_date"])

    df["shipping_days"] = (df["ship_date_dt"] - df["order_date_dt"]).dt.days
    df["discount_band"] = df["discount"].apply(assign_discount_band)
    df["is_loss_item"] = (df["profit"] < 0).astype(int)
    df["order_year"] = df["order_date_dt"].dt.year
    df["order_quarter"] = (
        df["order_date_dt"].dt.year.astype(str) + "-Q" + df["order_date_dt"].dt.quarter.astype(str)
    )
    df["order_month"] = df["order_date_dt"].dt.strftime("%Y-%m")
    df["postal_code"] = df["postal_code"].astype(str).str.zfill(5)

    dim_customers = (
        df[["customer_id", "customer_name", "segment"]]
        .drop_duplicates(subset=["customer_id"])
        .sort_values("customer_id")
        .reset_index(drop=True)
    )

    # Deduplicate canonical product name per product_id (raw Superstore reuses 32 product_ids)
    dim_products = (
        df[["product_id", "product_name", "category", "sub_category"]]
        .drop_duplicates(subset=["product_id"], keep="first")
        .sort_values("product_id")
        .reset_index(drop=True)
    )

    fact_cols = [
        "row_id",
        "order_id",
        "order_date",
        "ship_date",
        "ship_mode",
        "customer_id",
        "product_id",
        "country",
        "city",
        "state",
        "postal_code",
        "region",
        "sales",
        "quantity",
        "discount",
        "profit",
        "shipping_days",
        "discount_band",
        "is_loss_item",
        "order_year",
        "order_quarter",
        "order_month",
    ]
    fact_order_items = df[fact_cols].copy()
    return dim_customers, dim_products, fact_order_items


def load_sqlite(
    db_path: Path,
    dim_customers: pd.DataFrame,
    dim_products: pd.DataFrame,
    fact_order_items: pd.DataFrame,
) -> sqlite3.Connection:
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    schema_sql = (SQL_DIR / "01_schema_and_views.sql").read_text(encoding="utf-8")
    conn.executescript(schema_sql)

    dim_customers.to_sql("dim_customers", conn, if_exists="append", index=False)
    dim_products.to_sql("dim_products", conn, if_exists="append", index=False)
    fact_order_items.to_sql("fact_order_items", conn, if_exists="append", index=False)
    conn.commit()
    return conn


def split_named_queries(sql_text: str) -> list[tuple[str, str]]:
    """Extract '-- Qx: Title' blocks from a SQL script."""
    pattern = re.compile(r"^--\s*(Q\d+):\s*(.+)$", re.MULTILINE)
    matches = list(pattern.finditer(sql_text))
    results = []
    for idx, match in enumerate(matches):
        qid = match.group(1)
        title = match.group(2).strip()
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(sql_text)
        stmt = sql_text[start:end].strip().rstrip(";")
        results.append((f"{qid}_{re.sub(r'[^a-z0-9]+', '_', title.lower()).strip('_')[:45]}", stmt))
    return results


def run_sql_pack(conn: sqlite3.Connection) -> dict[str, pd.DataFrame]:
    SQL_OUT_DIR.mkdir(parents=True, exist_ok=True)
    outputs: dict[str, pd.DataFrame] = {}
    for sql_file in sorted(SQL_DIR.glob("0[2-4]_*.sql")):
        text = sql_file.read_text(encoding="utf-8")
        for name, query in split_named_queries(text):
            df_res = pd.read_sql_query(query, conn)
            out_csv = SQL_OUT_DIR / f"{name}.csv"
            df_res.to_csv(out_csv, index=False)
            outputs[name] = df_res
            print(f"[{sql_file.name}] {name}: {len(df_res)} rows")
    return outputs


def generate_figures(conn: sqlite3.Connection, outputs: dict[str, pd.DataFrame]) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams["font.family"] = "DejaVu Sans"

    # 1. YoY Revenue & Margin Trend
    q2_key = next(k for k in outputs if k.startswith("Q2_"))
    df_yoy = outputs[q2_key].copy()

    fig, ax1 = plt.subplots(figsize=(9.5, 4.8), dpi=300)
    bars = ax1.bar(
        df_yoy["order_year"].astype(str),
        df_yoy["revenue"] / 1000.0,
        color="#1E3A8A",
        width=0.52,
        alpha=0.9,
        label="Revenue ($K)",
    )
    ax1.set_ylabel("Total Revenue ($ Thousands)", fontsize=10.5, fontweight="bold", color="#1E3A8A")
    ax1.set_ylim(0, max(df_yoy["revenue"] / 1000.0) * 1.25)
    ax1.grid(axis="x", visible=False)

    for bar, rev in zip(bars, df_yoy["revenue"]):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() * 0.5,
            f"${rev/1000:,.1f}K",
            ha="center",
            va="center",
            fontsize=9.5,
            fontweight="bold",
            color="#FFFFFF",
        )

    ax2 = ax1.twinx()
    ax2.plot(
        df_yoy["order_year"].astype(str),
        df_yoy["margin_pct"],
        color="#059669",
        marker="o",
        linewidth=2.6,
        markersize=8,
        label="Profit Margin (%)",
    )
    ax2.set_ylabel("Profit Margin (%)", fontsize=10.5, fontweight="bold", color="#059669")
    ax2.set_ylim(7.5, 16.5)
    ax2.grid(visible=False)

    for x_i, margin in enumerate(df_yoy["margin_pct"]):
        ax2.annotate(
            f"{margin:.2f}%",
            (x_i, margin),
            textcoords="offset points",
            xytext=(0, 10),
            ha="center",
            fontsize=9.5,
            fontweight="bold",
            color="#065F46",
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#A7F3D0", alpha=0.92),
        )

    ax1.set_title("Annual Revenue Growth vs. Profit Margin Stability (2014–2017)", fontsize=12.5, fontweight="bold", pad=14)
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", frameon=True)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "01_yoy_revenue_and_margin_trend.png", dpi=300)
    plt.close(fig)

    # 2. Discount Band Margin Leakage
    q5_key = next(k for k in outputs if k.startswith("Q5_"))
    df_disc = outputs[q5_key].copy()

    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(11.5, 4.8), dpi=300)
    colors_p = ["#059669" if p >= 0 else "#DC2626" for p in df_disc["total_profit"]]
    bars_l = ax_l.bar(df_disc["discount_band"], df_disc["total_profit"] / 1000.0, color=colors_p, width=0.55)
    ax_l.axhline(0, color="#334155", linewidth=1)
    ax_l.set_title("Net Profit by Discount Band ($K)", fontsize=11.5, fontweight="bold")
    ax_l.set_ylabel("Net Profit ($ Thousands)", fontsize=10)
    ax_l.tick_params(axis="x", rotation=15)
    ax_l.set_ylim(min(df_disc["total_profit"] / 1000.0) * 1.25, max(df_disc["total_profit"] / 1000.0) * 1.18)
    for bar, val in zip(bars_l, df_disc["total_profit"]):
        offset = 10 if val >= 0 else -18
        ax_l.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + offset,
            f"${val/1000:,.1f}K",
            ha="center",
            va="bottom" if val >= 0 else "top",
            fontsize=9,
            fontweight="bold",
        )

    bars_r = ax_r.bar(df_disc["discount_band"], df_disc["loss_rate_pct"], color=["#64748B", "#3B82F6", "#F59E0B", "#DC2626"], width=0.55)
    ax_r.set_title("Loss-Making Line Item Rate (%) by Discount Band", fontsize=11.5, fontweight="bold")
    ax_r.set_ylabel("Loss-Making Line Items (%)", fontsize=10)
    ax_r.set_ylim(0, 112)
    ax_r.tick_params(axis="x", rotation=15)
    for bar, rate in zip(bars_r, df_disc["loss_rate_pct"]):
        ax_r.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 2.2,
            f"{rate:.1f}%",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
        )

    fig.suptitle("Discount Elasticity Diagnostic: Heavy Discounts (>20%) Drive Severe Margin Leakage", fontsize=13, fontweight="bold", y=1.02)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "02_discount_band_margin_leakage.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # 3. Sub-Category Profit Drivers
    q6_key = next(k for k in outputs if k.startswith("Q6_"))
    df_sub = outputs[q6_key].sort_values("net_profit", ascending=True).copy()

    fig, ax = plt.subplots(figsize=(10.5, 6.2), dpi=300)
    sub_colors = ["#DC2626" if p < 0 else "#1E3A8A" for p in df_sub["net_profit"]]
    bars_s = ax.barh(df_sub["sub_category"], df_sub["net_profit"] / 1000.0, color=sub_colors)
    ax.axvline(0, color="#334155", linewidth=1)
    ax.set_title("Net Profit by Product Sub-Category ($K) — Profit Leaders vs. Margin Drains", fontsize=12.5, fontweight="bold", pad=12)
    ax.set_xlabel("Net Profit ($ Thousands)", fontsize=10.5)
    ax.set_xlim(min(df_sub["net_profit"] / 1000.0) * 2.25, max(df_sub["net_profit"] / 1000.0) * 1.18)

    for bar, val, disc in zip(bars_s, df_sub["net_profit"], df_sub["avg_discount_pct"]):
        if val < 0:
            ax.text(
                val / 1000.0 - 1.2,
                bar.get_y() + bar.get_height() / 2,
                f"-${abs(val)/1000:,.1f}K (avg disc {disc:.0f}%)",
                va="center",
                ha="right",
                fontsize=8.5,
                color="#991B1B",
                fontweight="bold",
            )
        else:
            ax.text(
                val / 1000.0 + 1.0,
                bar.get_y() + bar.get_height() / 2,
                f"${val/1000:,.1f}K",
                va="center",
                ha="left",
                fontsize=8.5,
                color="#0F172A",
            )

    plt.tight_layout()
    fig.savefig(FIG_DIR / "03_subcategory_profit_drivers.png", dpi=300)
    plt.close(fig)

    # 4. Cohort Retention Heatmap + RFM Value Share
    q9_key = next(k for k in outputs if k.startswith("Q9_"))
    q11_key = next(k for k in outputs if k.startswith("Q11_"))
    df_coh = outputs[q9_key].pivot(index="cohort_year", columns="year_offset", values="retention_rate_pct")
    df_coh.columns = [f"Year +{int(c)}" for c in df_coh.columns]
    df_rfm = outputs[q11_key].sort_values("share_of_revenue_pct", ascending=True)

    fig, (ax_h, ax_rfm) = plt.subplots(1, 2, figsize=(12.2, 4.9), dpi=300, gridspec_kw={"width_ratios": [1.0, 1.15]})
    sns.heatmap(
        df_coh,
        annot=True,
        fmt=".1f",
        cmap="Blues",
        cbar_kws={"label": "Retention %"},
        linewidths=0.6,
        ax=ax_h,
        vmin=0,
        vmax=100,
    )
    ax_h.set_title("Annual Acquisition Cohort Retention (%)", fontsize=11.5, fontweight="bold")
    ax_h.set_ylabel("Acquisition Cohort Year", fontsize=10)
    ax_h.set_xlabel("Years Since First Purchase", fontsize=10)

    y_pos = np.arange(len(df_rfm))
    h = 0.36
    ax_rfm.barh(y_pos + h / 2, df_rfm["share_of_revenue_pct"], height=h, color="#1E3A8A", label="Share of Revenue (%)")
    ax_rfm.barh(y_pos - h / 2, df_rfm["share_of_customers_pct"], height=h, color="#94A3B8", label="Share of Customers (%)")
    ax_rfm.set_yticks(y_pos)
    ax_rfm.set_yticklabels(df_rfm["rfm_segment"], fontsize=9.5)
    ax_rfm.set_xlabel("Percentage Share (%)", fontsize=10)
    ax_rfm.set_xlim(0, max(df_rfm["share_of_revenue_pct"].max(), df_rfm["share_of_customers_pct"].max()) * 1.25)
    ax_rfm.set_title("RFM Segments: Customer Share vs. Revenue Share", fontsize=11.5, fontweight="bold")
    ax_rfm.legend(loc="lower right", frameon=True)
    for idx_y, rev_s in enumerate(df_rfm["share_of_revenue_pct"]):
        ax_rfm.text(rev_s + 0.8, idx_y + h / 2, f"{rev_s:.1f}%", va="center", fontsize=8.5, fontweight="bold", color="#1E3A8A")

    fig.suptitle("Customer Retention & RFM Value Concentration (793 Unique Customers)", fontsize=13, fontweight="bold", y=1.02)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "04_cohort_retention_and_rfm.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def export_dashboard_payload(fact_df: pd.DataFrame, dim_cust: pd.DataFrame, dim_prod: pd.DataFrame, outputs: dict[str, pd.DataFrame]) -> dict:
    merged = fact_df.merge(dim_cust[["customer_id", "segment"]], on="customer_id", how="left")
    merged = merged.merge(dim_prod[["product_id", "category", "sub_category"]], on="product_id", how="left")

    # Pre-aggregate compact granular cube (Year x Region x Segment x Category x Sub-Category x DiscountBand)
    # so interactive HTML dashboard filters compute exact KPIs instantly offline!
    cube = (
        merged.groupby(["order_year", "region", "segment", "category", "sub_category", "discount_band"], as_index=False)
        .agg(
            line_items=("row_id", "count"),
            unique_orders=("order_id", "nunique"),
            units=("quantity", "sum"),
            sales=("sales", "sum"),
            profit=("profit", "sum"),
            loss_items=("is_loss_item", "sum"),
            gross_loss=("profit", lambda s: float(s[s < 0].sum())),
            avg_ship_days=("shipping_days", "mean"),
        )
    )
    cube["sales"] = cube["sales"].round(2)
    cube["profit"] = cube["profit"].round(2)
    cube["gross_loss"] = cube["gross_loss"].round(2)
    cube["avg_ship_days"] = cube["avg_ship_days"].round(2)

    q9_key = next(k for k in outputs if k.startswith("Q9_"))
    q11_key = next(k for k in outputs if k.startswith("Q11_"))

    payload = {
        "cube": cube.to_dict(orient="records"),
        "cohorts": outputs[q9_key].to_dict(orient="records"),
        "rfm": outputs[q11_key].to_dict(orient="records"),
        "meta": {
            "rows": int(len(fact_df)),
            "orders": int(fact_df["order_id"].nunique()),
            "customers": int(fact_df["customer_id"].nunique()),
            "date_min": str(fact_df["order_date"].min()),
            "date_max": str(fact_df["order_date"].max()),
        },
    }
    DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)
    (DASHBOARD_DIR / "dashboard_data.json").write_text(json.dumps(payload), encoding="utf-8")
    return payload


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    dim_cust, dim_prod, fact = prepare_star_schema(RAW_CSV)

    dim_cust.to_csv(PROCESSED_DIR / "dim_customers.csv", index=False)
    dim_prod.to_csv(PROCESSED_DIR / "dim_products.csv", index=False)
    fact.to_csv(PROCESSED_DIR / "fact_order_items.csv", index=False)

    conn = load_sqlite(DB_PATH, dim_cust, dim_prod, fact)
    outputs = run_sql_pack(conn)
    generate_figures(conn, outputs)
    export_dashboard_payload(fact, dim_cust, dim_prod, outputs)
    conn.close()

    print("\n=== VERIFIED SUMMARY OUTPUTS ===")
    for k, df_out in outputs.items():
        print(f"\n--- {k} ---")
        print(df_out.to_string(index=False))


if __name__ == "__main__":
    main()
