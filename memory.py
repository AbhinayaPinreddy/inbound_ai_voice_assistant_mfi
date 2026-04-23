sessions = {}

def get_session(call_id: str):
    if call_id not in sessions:
        sessions[call_id] = {
            "history": [],
            "facts": {
                "loan_id": None,
                "loan_balance": "50000",
                "emi_due_date": "25th of this month",
            },
            "last_user_text": "",
            "response_cache": {},
        }
    return sessions[call_id]