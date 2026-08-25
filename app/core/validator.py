import time
from app.models.transaction import Transaction

class TransactionValidator:

    @staticmethod
    def validate(raw: dict) -> Transaction:
        if "id" not in raw:
            raise ValueError("Missing transaction id")

        if float(raw.get("amount", 0)) <= 0:
            raise ValueError("Invalid amount")

        return Transaction(
            id=str(raw["id"]),
            amount=float(raw["amount"]),
            currency=raw.get("currency", "USD").upper(),
            timestamp=float(raw.get("timestamp", time.time()))
        )