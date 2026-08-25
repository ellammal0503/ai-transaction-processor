class Deduplicator:
    def __init__(self):
        self._seen = set()

    def is_duplicate(self, tx_id: str) -> bool:
        if tx_id in self._seen:
            return True
        self._seen.add(tx_id)
        return False