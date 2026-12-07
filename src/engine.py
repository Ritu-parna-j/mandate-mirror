import io
import re

def normalise(value):
    return re.sub(r"\s+", " ", str(value or "")).strip().casefold()

def compare_mandate(mandate, debit):
    reasons = []
    expected_merchant = normalise(mandate.get("merchant"))
    actual_merchant = normalise(debit.get("merchant"))
    if expected_merchant != actual_merchant:
        reasons.append(f"Merchant differs: saved '{mandate.get('merchant')}' vs entered '{debit.get('merchant')}'.")
    try:
        expected = round(float(mandate.get("amount", 0)), 2)
        actual = round(float(debit.get("amount", 0)), 2)
        if expected != actual:
            reasons.append(f"Amount differs: authorised ₹{expected:.2f} vs entered debit ₹{actual:.2f}.")
    except (TypeError, ValueError):
        reasons.append("Amount could not be compared.")
    status = "REVIEW" if reasons else "MATCH"
    if not reasons:
        reasons.append("Merchant and amount match the saved consent record.")
    return {
        "status": status,
        "reasons": reasons,
        "expected_merchant": mandate.get("merchant"),
        "entered_merchant": debit.get("merchant"),
        "expected_amount": mandate.get("amount"),
        "entered_amount": debit.get("amount"),
        "transaction_reference": debit.get("reference", ""),
        "debit_date": debit.get("date", "")
    }

def extract_mandate_text(data, suffix):
    if suffix == ".pdf":
        try:
            import pypdf
            reader = pypdf.PdfReader(io.BytesIO(data))
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except ImportError:
            raise RuntimeError("Install pypdf to extract text from PDFs.")
    try:
        import easyocr
        from PIL import Image
        import numpy as np
        image = Image.open(io.BytesIO(data)).convert("RGB")
        reader = easyocr.Reader(["en"], gpu=False, verbose=False)
        return "\n".join(reader.readtext(np.array(image), detail=0))
    except ImportError:
        raise RuntimeError("Install easyocr and Pillow to extract text from images.")

def parse_mandate_text(text):
    """Starter helper: extracts common amount patterns; user must verify all fields."""
    match = re.search(r"(?:₹|INR|Rs\.?)\s*([\d,]+(?:\.\d{1,2})?)", text, re.I)
    amount = float(match.group(1).replace(",", "")) if match else None
    return {"amount": amount}
