from app.models.enums import ErrorType

class AIErrorClassifier:
    async def classify(self, error=None, response=None):
        if isinstance(error, TimeoutError):
            return ErrorType.TRANSIENT, "Network timeout"

        if response:
            if response["status"] == 400:
                return ErrorType.PERMANENT, "Business rule violation"
            elif response["status"] >= 500:
                return ErrorType.TRANSIENT, "Server issue"

        return ErrorType.PERMANENT, "Unknown error"