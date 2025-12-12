from __future__ import annotations

import pandas as pd
import plotly.express as px


def daily_rollup(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    return (
        df.groupby("day", as_index=False)
        .agg(
            gross_usd=("gross_usd", "sum"),
            cost_usd=("cost_usd", "sum"),
            net_usd=("net_usd", "sum"),
            power=("power", "sum"),
            avg_discount=("discount_total", "mean"),
        )
        .sort_values("day")
    )


def fig_gross_cost_net(daily: pd.DataFrame):
    if daily.empty:
        return None
    d = daily.melt(id_vars=["day"], value_vars=["gross_usd", "cost_usd", "net_usd"], var_name="metric", value_name="usd")
    fig = px.line(d, x="day", y="usd", color="metric", title="Daily Gross vs Costs vs Net (USD)")
    fig.update_layout(legend_title_text="", xaxis_title="", yaxis_title="USD")
    return fig


def fig_net_by_address(df: pd.DataFrame):
    if df.empty:
        return None
    g = (
        df.groupby("to_address", as_index=False)
        .agg(net_usd=("net_usd", "sum"), gross_usd=("gross_usd", "sum"), cost_usd=("cost_usd", "sum"))
        .sort_values("net_usd", ascending=False)
    )
    fig = px.bar(g, x="to_address", y="net_usd", title="Net Profit by Payout Target (USD)")
    fig.update_layout(xaxis_title="", yaxis_title="USD")
    return fig


def fig_efficiency_box(df: pd.DataFrame):
    if df.empty:
        return None
    tmp = df.copy()
    tmp["payment"] = tmp["maintenance_by_gmt"].map({True: "Pay maintenance w/ GMT", False: "Pay maintenance w/ BTC"})
    fig = px.box(tmp, x="payment", y="cost_usd_per_th", points="outliers", title="Cost per TH (USD) by Payment Method")
    fig.update_layout(xaxis_title="", yaxis_title="USD / TH")
    return fig


def fig_scatter_power_net(df: pd.DataFrame):
    if df.empty:
        return None
    tmp = df.copy()
    tmp["payment"] = tmp["maintenance_by_gmt"].map({True: "GMT", False: "BTC"})
    fig = px.scatter(
        tmp,
        x="power",
        y="net_usd",
        color="payment",
        hover_data=["day", "to_address", "gross_usd", "cost_usd", "discount_total"],
        title="Net (USD) vs Power (TH)",
    )
    fig.update_layout(xaxis_title="Power (TH)", yaxis_title="Net (USD)")
    return fig


def fig_discount_components(df: pd.DataFrame):
    if df.empty:
        return None
    cols = [
        "discount_gmt_maintenance",
        "discount_daily_maintenance",
        "discount_level",
        "discount_reward_distribution",
    ]
    cols = [c for c in cols if c in df.columns]
    if not cols:
        return None
    g = df[cols].mean().reset_index()
    g.columns = ["discount_component", "avg_rate"]
    fig = px.bar(g, x="discount_component", y="avg_rate", title="Average Discount Components (rate)")
    fig.update_layout(xaxis_title="", yaxis_title="Rate (0-1)")
    return fig
