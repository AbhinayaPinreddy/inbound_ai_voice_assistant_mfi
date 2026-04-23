def fetch_data(intent: str, user_text: str, session: dict) -> str:
    user_text_l = user_text.lower()
    facts = session.get("facts", {})
    loan_balance = facts.get("loan_balance", "50000")
    emi_due_date = facts.get("emi_due_date", "25th of this month")
    loan_id = facts.get("loan_id") or "not provided"

    if intent == "EMI_QUERY":
        return (
            f"Customer EMI due date: {emi_due_date}. "
            "If they ask for extension, ask for loan ID and reason first."
        )

    if intent == "LOAN_QUERY":
        return (
            f"Customer loan balance: INR {loan_balance}. "
            f"Current loan ID: {loan_id}."
        )

    if "extend" in user_text_l or "extension" in user_text_l:
        return (
            "Customer requested EMI extension. "
            "Collect loan ID, number of days requested, and brief reason."
        )

    return (
        "MFI assistant policy: keep responses short, polite, and action-oriented. "
        "Never invent repayment amounts; if missing details, ask one clarifying question."
    )