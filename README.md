# MANDATE MIRROR
### AI-assisted UPI AutoPay Consent Verification & Recurring Payment Protection

MANDATE MIRROR is a student-built prototype that stores a user's manually entered recurring-payment consent conditions and compares them with later debit information. It highlights potential discrepancies in merchant name and amount and explains why a record needs review.

> **Important:** This is a demonstration prototype. It does not connect to UPI, NPCI, banks or payment apps; it cannot monitor, block, cancel, reverse or dispute payments. A `MATCH` means only that the fields entered in the demo match the saved record. A `REVIEW` is not a fraud finding.

## Features
- Create a digital record of mandate consent.
- Optional OCR text extraction from uploaded mandate confirmation images (EasyOCR) or text-based PDFs (pypdf).
- Compare merchant and amount fields against a later debit notification.
- Explain discrepancies in plain language.
- Local JSON storage and CSV history export.
- Sample data for a quick demonstration.

## Run locally

Python 3.10 or newer is recommended.

```bash
git clone https://github.com/YOUR-USERNAME/mandate-mirror.git
cd mandate-mirror

python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1

pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`.

## Demo flow
1. Open **Overview** and click **Load sample demo data**.
2. Open **Check a debit**.
3. Select the Example Streaming mandate.
4. Enter `499` as the debit amount (the saved consent is ₹199).
5. Click **Compare debit** and inspect the discrepancy explanation.
6. Open **History & reports** to view and export the result.

## Project structure

```text
mandate-mirror/
├── app.py
├── src/
│   ├── __init__.py
│   ├── engine.py
│   └── storage.py
├── data/                 # Created automatically; local demo records
├── requirements.txt
├── README.md
└── .gitignore
```

## Architecture

```text
User-entered mandate / sample confirmation
                 |
        Optional OCR extraction
                 |
       User reviews extracted fields
                 |
         Local Consent Record
                 |
   Later debit details entered by user
                 |
       Rule-based comparison engine
                 |
      MATCH / REVIEW + explanation
                 |
          Local history dashboard
```

## Privacy and security notes
- Do not enter UPI PINs, OTPs, passwords, full bank account numbers or other authentication secrets.
- Use synthetic/sample records for demos.
- Uploaded documents are not stored by this app, but OCR dependencies process files in the app runtime. Deploy only in an environment you control.
- Local JSON files are not encrypted. Do not use real financial data in this prototype.
- Before any real deployment, implement authentication, encryption at rest and in transit, access controls, audit logging, secure retention/deletion, threat modelling and independent security review.

## Current limitations and future work
Current prototype:
- Manual consent entry and manual debit entry.
- Merchant and amount comparison only.
- OCR extraction is optional and requires human review.
- Local JSON storage; no bank or UPI integration.

Possible future work:
- Better extraction and confidence scoring for multiple mandate formats.
- Frequency, validity, reference and duplicate-pattern checks.
- Multilingual notifications and accessibility.
- Privacy-preserving integrations through authorised providers, subject to their APIs, consent and compliance requirements.
- Usability testing with synthetic scenarios and documented evaluation metrics.

## Suggested evaluation
Test with synthetic cases: exact match, amount mismatch, merchant mismatch, missing merchant, malformed amount and duplicate notification. Report precision/recall only after building a labelled test set; do not claim fraud-detection accuracy without validation.

## License
For educational/demo use. Add an appropriate open-source license before inviting external contributions.
