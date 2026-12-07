import streamlit as st
import pandas as pd
from datetime import date, datetime
from pathlib import Path
import json

from src.engine import compare_mandate, extract_mandate_text, parse_mandate_text
from src.storage import load_records, save_record, load_transactions, save_transaction

st.set_page_config(page_title="MANDATE MIRROR", page_icon="🛡️", layout="wide")

st.markdown("""
<style>
.main {background: #f7f7fc;}
.hero {padding: 1.4rem 1.6rem; border-radius: 18px; color: white;
background: linear-gradient(115deg,#21134b,#5931a8 65%,#8b45bd); margin-bottom: 1rem;}
.hero h1 {margin:0; font-size:2.2rem;}
.hero p {margin:.4rem 0 0 0; opacity:.9;}
.metric-card {background:white; padding:1rem; border-radius:14px; border:1px solid #e8e5f0;}
.small-note {color:#6b6575;font-size:.85rem;}
</style>
<div class="hero">
<h1>🛡️ MANDATE MIRROR</h1>
<p>AI-assisted UPI AutoPay consent verification & recurring payment protection</p>
</div>
""", unsafe_allow_html=True)

st.warning("Prototype only: uses records entered or uploaded by the user and simulated transactions. It does not connect to UPI, banks, NPCI, or block payments. Alerts are prompts for human verification, not fraud determinations.")

records = load_records()
transactions = load_transactions()

page = st.sidebar.radio("Workspace", ["Overview", "Add mandate", "Check a debit", "History & reports", "About"])

if page == "Overview":
    c1,c2,c3 = st.columns(3)
    c1.metric("Saved mandates", len(records))
    c2.metric("Debits checked", len(transactions))
    flagged = sum(1 for t in transactions if t.get("status") != "MATCH")
    c3.metric("Needs review", flagged)
    st.subheader("How it works")
    st.markdown("""
    1. **Record consent:** enter the conditions shown in a mandate confirmation.
    2. **Check a debit:** enter a debit notification or transaction details.
    3. **Compare:** the rules engine checks merchant, amount and frequency-related details.
    4. **Review:** inspect the explanation and verify discrepancies with your payment provider.
    """)
    st.subheader("Recent activity")
    if transactions:
        st.dataframe(pd.DataFrame(transactions).tail(10), use_container_width=True, hide_index=True)
    else:
        st.info("No checks yet. Add a sample mandate and test the demo.")
    if st.button("Load sample demo data"):
        sample = {
            "mandate_id":"MM-DEMO-001","merchant":"Example Streaming","amount":199.0,
            "frequency":"Monthly","valid_until":"2027-12-31","reference":"DEMO-REF-001",
            "created_at":datetime.now().isoformat()
        }
        save_record(sample)
        st.success("Sample mandate added. Open Check a debit to test ₹499 against the authorised ₹199.")
        st.rerun()

elif page == "Add mandate":
    st.subheader("Create a digital consent record")
    st.caption("Enter details exactly as shown in the mandate confirmation. This prototype does not verify the document with a bank.")
    uploaded = st.file_uploader("Optional: upload mandate confirmation (image or PDF)", type=["png","jpg","jpeg","pdf"])
    extracted = ""
    if uploaded:
        data = uploaded.getvalue()
        suffix = Path(uploaded.name).suffix.lower()
        try:
            extracted = extract_mandate_text(data, suffix)
            st.text_area("Extracted text — review and correct before saving", extracted, height=150, key="extracted_text")
        except Exception as e:
            st.info(f"Automatic extraction unavailable: {e}. Enter the details manually.")
    with st.form("mandate_form"):
        mandate_id = st.text_input("Your label / mandate ID", value=f"MM-{datetime.now():%Y%m%d-%H%M}")
        merchant = st.text_input("Merchant / biller")
        amount = st.number_input("Authorised amount (₹)", min_value=0.0, step=1.0)
        frequency = st.selectbox("Frequency", ["Monthly","Weekly","Daily","Quarterly","Yearly","As presented in mandate"])
        valid_until = st.date_input("Valid until", value=date(2027,12,31))
        reference = st.text_input("Mandate reference (optional)")
        submitted = st.form_submit_button("Save consent record", type="primary")
    if submitted:
        if not merchant.strip() or amount <= 0:
            st.error("Enter a merchant and an authorised amount greater than zero.")
        else:
            save_record({"mandate_id":mandate_id.strip(),"merchant":merchant.strip(),"amount":float(amount),
                         "frequency":frequency,"valid_until":valid_until.isoformat(),"reference":reference.strip(),
                         "created_at":datetime.now().isoformat()})
            st.success("Consent record saved.")
            st.rerun()

elif page == "Check a debit":
    st.subheader("Compare a debit with recorded consent")
    if not records:
        st.info("Add a mandate first, or load sample demo data from Overview.")
    else:
        labels = [f"{r['mandate_id']} — {r['merchant']} (₹{r['amount']:.2f} / {r['frequency']})" for r in records]
        idx = st.selectbox("Select the original consent record", range(len(records)), format_func=lambda i: labels[i])
        m = records[idx]
        with st.form("debit_form"):
            st.write("**Original consent**")
            st.write(f"{m['merchant']} · ₹{m['amount']:.2f} · {m['frequency']}")
            debit_merchant = st.text_input("Merchant shown in debit notification", value=m["merchant"])
            debit_amount = st.number_input("Debited amount (₹)", min_value=0.0, value=float(m["amount"]), step=1.0)
            debit_reference = st.text_input("Transaction / notification reference (optional)")
            debit_date = st.date_input("Debit date", value=date.today())
            submitted = st.form_submit_button("Compare debit", type="primary")
        if submitted:
            result = compare_mandate(m, {"merchant":debit_merchant,"amount":debit_amount,
                                          "reference":debit_reference,"date":debit_date.isoformat()})
            result.update({"mandate_id":m["mandate_id"],"checked_at":datetime.now().isoformat()})
            save_transaction(result)
            if result["status"] == "MATCH":
                st.success("No discrepancy found in the fields checked.")
            else:
                st.warning("Potential discrepancy — verify before taking action.")
            st.markdown("### Comparison result")
            st.metric("Review status", result["status"])
            for reason in result["reasons"]:
                st.write("•", reason)
            st.caption("A match only means the entered fields match this saved record. It does not guarantee that a payment is authorised or safe.")

elif page == "History & reports":
    st.subheader("Saved consent records")
    if records:
        st.dataframe(pd.DataFrame(records), use_container_width=True, hide_index=True)
    else:
        st.info("No mandates saved.")
    st.subheader("Debit comparison history")
    if transactions:
        df = pd.DataFrame(transactions)
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.download_button("Download comparison history (CSV)", df.to_csv(index=False), "mandate_mirror_history.csv", "text/csv")
    else:
        st.info("No debit comparisons yet.")

else:
    st.subheader("About this prototype")
    st.markdown("""
    **MANDATE MIRROR** is a student prototype for user-controlled comparison of recurring payment consent records against later debit information.

    **Current scope**
    - Manual entry of consent conditions.
    - Optional local OCR extraction from uploaded confirmation files.
    - Rule-based merchant and amount comparison.
    - Local JSON storage and CSV export.

    **Not implemented**
    - Live UPI or bank connectivity.
    - Automatic transaction monitoring.
    - Payment cancellation, blocking, refunds or dispute filing.
    - Verified fraud detection.

    **Privacy:** Uploaded documents are processed in the running app where possible; this prototype does not upload them to a bank. Do not use real banking credentials, UPI PINs, OTPs, full account numbers or sensitive personal documents in a public demo.
    """)
