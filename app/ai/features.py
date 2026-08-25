def build_features(tx: dict):
    currency_map = {"usd": 1, "inr": 2, "eur": 3}

    return [
        tx.get("amount", 0),
        currency_map.get(tx.get("currency", "usd").lower(), 0)
    ]