from __future__ import annotations

import pandas as pd
import streamlit as st

from src.compute import load_and_prepare, summarize
from src.plots import (
    daily_rollup,
    fig_discount_components,
    fig_efficiency_box,
    fig_gross_cost_net,
    fig_net_by_address,
    fig_scatter_power_net,
)
from src.ui import inject_css, landing_preview, referral_cta, sidebar_referral

st.set_page_config(page_title="GoMining NFT Dashboard", layout="wide")
inject_css()

st.markdown(
    """<div class="gom-hero">
        <h2>GoMining NFT Income Dashboard</h2>
        <p>Upload your CSV. Net profit is <b>income − c1 − c2</b>. Costs already include discounts.</p>
    </div>""",
    unsafe_allow_html=True,
)

landing_preview()
referral_cta(where="before")

uploaded = st.file_uploader("Upload your GoMining NFT income CSV", type=["csv"], accept_multiple_files=False)
sidebar_referral()

def _read_df(uploaded_file):
    if uploaded_file is None:
        return None
    try:
        return pd.read_csv(uploaded_file)
    except Exception as e:
        st.error(f"Could not read CSV: {e}")
        return None

raw_df = _read_df(uploaded)

if raw_df is None:
    st.info("Upload a CSV to generate your dashboard.")
    st.stop()

df, dq = load_and_prepare(raw_df)

if dq.missing_required:
    st.error("Missing required columns:")
    st.write(list(dq.missing_required))
    st.stop()

st.sidebar.markdown("---")
st.sidebar.header("Filters")

day_min = df["day"].min()
day_max = df["day"].max()
date_range = st.sidebar.date_input("Date range", value=(day_min, day_max), min_value=day_min, max_value=day_max)

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_day, end_day = date_range
else:
    start_day, end_day = day_min, day_max

addr_opts = sorted(df["to_address"].dropna().unique().tolist())
addr_sel = st.sidebar.multiselect("Payout target (toAddress)", options=addr_opts, default=addr_opts)

pay_sel = st.sidebar.radio("Maintenance payment method", options=["All", "GMT", "BTC"], index=0)

reinv_power_only = st.sidebar.checkbox("Only reinvestment into Power NFTs executed", value=False)
reinv_token_only = st.sidebar.checkbox("Only reinvestment into token", value=False)

f = df[(df["day"] >= start_day) & (df["day"] <= end_day)]
f = f[f["to_address"].isin(addr_sel)]

if pay_sel == "GMT":
    f = f[f["maintenance_by_gmt"] == True]
elif pay_sel == "BTC":
    f = f[f["maintenance_by_gmt"] == False]

if reinv_power_only and "reinvest_power_nft_executed" in f.columns:
    f = f[f["reinvest_power_nft_executed"] == True]

if reinv_token_only and "reinvest_token" in f.columns:
    f = f[f["reinvest_token"] == True]

k = summarize(f)
if not k:
    st.warning("No rows match your filters.")
    st.stop()

r1c1, r1c2, r1c3, r1c4 = st.columns(4)
r1c1.metric("Net profit (USD)", f"${k['net_usd']:,.2f}")
r1c2.metric("Gross income (USD)", f"${k['gross_usd']:,.2f}")
r1c3.metric("Costs after discounts (USD)", f"${k['cost_usd']:,.2f}")
r1c4.metric("Net margin", f"{k['margin']*100:,.1f}%")

r2c1, r2c2, r2c3, r2c4 = st.columns(4)
r2c1.metric("Net profit (BTC)", f"{k['net_btc']:.8f}")
r2c2.metric("Days covered", f"{k['days']}")
r2c3.metric("Profitable days", f"{k['profitable_days']} / {k['days']}")
r2c4.metric("Avg discount rate", f"{k['avg_discount']*100:,.1f}%")

st.divider()

tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Efficiency", "Discounts", "Data"])

with tab1:
    daily = daily_rollup(f)
    fig1 = fig_gross_cost_net(daily)
    if fig1 is not None:
        st.plotly_chart(fig1, use_container_width=True)

    fig2 = fig_net_by_address(f)
    if fig2 is not None:
        st.plotly_chart(fig2, use_container_width=True)

with tab2:
    left, right = st.columns(2)
    with left:
        fig3 = fig_efficiency_box(f)
        if fig3 is not None:
            st.plotly_chart(fig3, use_container_width=True)
    with right:
        fig4 = fig_scatter_power_net(f)
        if fig4 is not None:
            st.plotly_chart(fig4, use_container_width=True)

with tab3:
    st.subheader("Discount analytics (explanatory)")
    st.caption(
        "c1/c2 already include discounts. This estimates savings vs a no-discount baseline "
        "(assumes discount rates are additive)."
    )
    st.metric("Estimated savings (USD, approx)", f"${k['est_savings_usd']:,.2f}")

    fig5 = fig_discount_components(f)
    if fig5 is not None:
        st.plotly_chart(fig5, use_container_width=True)

with tab4:
    st.subheader("Filtered rows")
    st.dataframe(f.sort_values("date", ascending=False), use_container_width=True, hide_index=True)

    st.subheader("Downloads")
    st.download_button(
        "Download filtered data (CSV)",
        data=f.to_csv(index=False).encode("utf-8"),
        file_name="filtered_gomining_dashboard_data.csv",
        mime="text/csv",
    )

    kpi_df = pd.DataFrame([k])
    st.download_button(
        "Download KPI summary (CSV)",
        data=kpi_df.to_csv(index=False).encode("utf-8"),
        file_name="kpi_summary.csv",
        mime="text/csv",
    )

    if k["usd_cost_recon_abs"] and k["usd_cost_recon_abs"] > 1e-6:
        st.caption("Note: USD costs used c1/c2 USD columns when present. Small recon deltas vs BTC×USD are expected.")

st.markdown("---")
referral_cta(where="after")
