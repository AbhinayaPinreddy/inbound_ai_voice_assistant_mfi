def detect_intent(text: str):
    text = text.lower()

    if "emi" in text or "installment" in text:
        return "EMI_QUERY"
    elif "loan" in text or "balance" in text or "outstanding" in text:
        return "LOAN_QUERY"
    elif "extend" in text or "extension" in text or "postpone" in text:
        return "EMI_EXTENSION"
    else:
        return "GENERAL"