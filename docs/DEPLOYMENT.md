# Deployment

## Streamlit Community Cloud
1. Sign in at https://share.streamlit.io/ using GitHub.
2. Choose this repository and branch `main`.
3. Set the main file path to `app.py`.
4. Deploy. No secrets are required.
5. Confirm the app can reach `releaseeuaestat.fcsc.gov.ae`; if the source is temporarily unavailable, the app will show an error and official explorer link.

## Local
`pip install -r requirements.txt` then `streamlit run app.py`.

## Operational checks
- Verify latest period against the official explorer.
- Verify unit and dimensions before interpreting series.
- Do not report an API outage as zero trade.
