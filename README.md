# GoMining NFT Income Dashboard (Modern Template + Landing Preview + Referral CTA)

## What problem does this solve?
GoMining exports a lot of columns, and it’s easy to misread profitability.
This dashboard answers the questions people actually care about:
- Am I profitable? By how much? (net = income − c1 − c2)
- How much am I paying in fees? Is it trending up/down?
- Does paying maintenance with GMT vs BTC change my effective costs?
- Which payout target / address is doing better?
- What’s my efficiency per TH?

## Accounting rules (IMPORTANT)
- `income` = gross reward (before costs)
- `c1` + `c2` = electricity + maintenance costs already after discounts
- net profit = `income - c1 - c2`
- discount columns are used only to estimate savings / explain GMT vs BTC (not subtracted again)

## Referral CTA (embedded)
- Referral code: `UWEMDDE`
- Referral link: `https://gomining.com/?ref=UWEMDDE`

## Run locally
```bash
python -m venv .venv
# Windows: .\.venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud
Push to GitHub and deploy with main file path `app.py`.
