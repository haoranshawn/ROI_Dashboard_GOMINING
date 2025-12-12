from __future__ import annotations

from pathlib import Path
import streamlit as st

REF_CODE = "UWEMDDE"
REF_LINK = "https://gomining.com/?ref=UWEMDDE"


def inject_css():
    st.markdown(
        """<style>
        .gom-card {
            border: 1px solid rgba(120,120,120,0.25);
            border-radius: 16px;
            padding: 16px 16px;
            background: rgba(255,255,255,0.04);
        }
        .gom-hero {
            border: 1px solid rgba(120,120,120,0.25);
            border-radius: 18px;
            padding: 18px 18px;
            background: linear-gradient(135deg, rgba(255,255,255,0.05), rgba(255,255,255,0.02));
            margin-bottom: 14px;
        }
        .gom-hero h2 {
            margin: 0 0 6px 0;
            font-size: 22px;
            line-height: 1.2;
        }
        .gom-hero p {
            margin: 0;
            opacity: 0.85;
        }
        .gom-small {
            font-size: 13px;
            opacity: 0.85;
        }
        </style>""",
        unsafe_allow_html=True,
    )


def landing_preview():
    st.markdown("### What this dashboard solves")
    st.markdown(
        """- GoMining exports lots of columns and it’s easy to misread profitability.
- This dashboard turns the export into answers: **profit**, **fees**, **trends**, **GMT vs BTC**, **efficiency per TH**.
- Accounting is strict: **net = income − c1 − c2** (costs already include discounts)."""
    )

    st.markdown("### Sneak peek")
    assets = Path(__file__).resolve().parent.parent / "assets"
    cols = st.columns(3)
    imgs = ["preview_overview.png", "preview_trends.png", "preview_gmt.png"]
    caps = [
        "KPIs that matter: gross, costs, net, margin.",
        "Trends: see when performance shifts.",
        "GMT vs BTC: compare effective costs per TH.",
    ]
    for c, img, cap in zip(cols, imgs, caps):
        with c:
            p = assets / img
            if p.exists():
                st.image(str(p), use_container_width=True)
            st.caption(cap)


def referral_cta(where: str = "before"):
    title = "Before you start" if where == "before" else "After you're done"
    body = (
        "If you don't have a GoMining account yet, use my referral code when you sign up."
        if where == "before"
        else "If this dashboard helped you, use my referral code before you buy your first miner."
    )

    st.markdown(
        f"""<div class="gom-card">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:12px; flex-wrap:wrap;">
                <div style="min-width:260px; flex:1;">
                    <div style="font-weight:700; font-size:16px; margin-bottom:6px;">{title}</div>
                    <div class="gom-small">{body}</div>
                </div>
            </div>
        </div>""",
        unsafe_allow_html=True,
    )

    st.code(REF_CODE, language="text")

    if hasattr(st, "link_button"):
        st.link_button("Open GoMining with referral link", REF_LINK, use_container_width=True)
    else:
        st.markdown(f"[Open GoMining with referral link]({REF_LINK})")

    st.caption(f"Referral link: {REF_LINK}")


def sidebar_referral():
    st.sidebar.markdown("### Referral")
    st.sidebar.code(REF_CODE, language="text")
    if hasattr(st, "link_button"):
        st.sidebar.link_button("GoMining signup link", REF_LINK, use_container_width=True)
    else:
        st.sidebar.markdown(f"[GoMining signup link]({REF_LINK})")
