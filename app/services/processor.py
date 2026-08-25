import time
import asyncio

from app.core.validator import TransactionValidator
from app.core.deduplicator import Deduplicator
from app.core.metrics import Metrics
from app.core.retry import RetryHandler

from app.services.external_service import ExternalService

# 🔥 NEW ML-based AI
from app.ai.model import AnomalyModel
from app.ai.features import build_features

from app.models.enums import Status, ErrorType
from app.models.transaction import ProcessResult
import os

class TransactionProcessor:

    def __init__(self, concurrency_limit=10):
        self.validator = TransactionValidator()
        self.dedup = Deduplicator()
        self.metrics = Metrics()
        self.service = ExternalService()
        self.retry = RetryHandler()

        # 🤖 ML model
        self.ai_model = AnomalyModel()
        #self.ai_model.load("model.pkl")
        #import os

        BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")

        self.ai_model.load(MODEL_PATH)

        # threshold tuning (important)
        self.anomaly_threshold = -0.2

        self.semaphore = asyncio.Semaphore(concurrency_limit)

    async def process_one(self, raw_tx: dict) -> ProcessResult:
        start = time.time()

        try:
            # ✅ validation
            tx = self.validator.validate(raw_tx)

            # ✅ deduplication
            if self.dedup.is_duplicate(tx.id):
                return self._build_result(
                    tx.id, Status.FAILED,
                    ErrorType.PERMANENT,
                    "Duplicate transaction",
                    start
                )

            # 🤖 FEATURE ENGINEERING
            features = build_features(tx.__dict__)

            # 🤖 AI PREDICTION
            ai_output = self.ai_model.predict([features])[0]
            ai_score = ai_output["score"]
            is_anomaly = ai_output["is_anomaly"]

            print(f"[AI] tx={tx.id} score={ai_score:.4f} anomaly={is_anomaly}")

            # 🚨 AI DECISION
            if is_anomaly and ai_score < self.anomaly_threshold:
                return self._build_result(
                    tx.id,
                    Status.FAILED,
                    ErrorType.PERMANENT,
                    f"AI anomaly detected (score={ai_score:.3f})",
                    start
                )

            # 🔒 concurrency control
            async with self.semaphore:
                response = await self.retry.execute(self.service.call, tx)

            # ✅ success
            if response["status"] == 200:
                result = ProcessResult(
                    transaction_id=tx.id,
                    status=Status.SUCCESS
                )

            # ❌ failure classification
            else:
                result = ProcessResult(
                    transaction_id=tx.id,
                    status=Status.FAILED,
                    error_type=ErrorType.PERMANENT,
                    error_message=response.get("message", "Business error")
                )

        except TimeoutError as e:
            result = ProcessResult(
                transaction_id=tx.id if 'tx' in locals() else "unknown",
                status=Status.FAILED,
                error_type=ErrorType.TRANSIENT,
                error_message=str(e)
            )

        except Exception as e:
            result = ProcessResult(
                transaction_id=tx.id if 'tx' in locals() else "unknown",
                status=Status.FAILED,
                error_type=ErrorType.PERMANENT,
                error_message=str(e)
            )

        # ⏱ latency
        result.latency_ms = (time.time() - start) * 1000

        # 📊 metrics
        self.metrics.record(result)

        return result

    # 🔧 helper method (clean code)
    def _build_result(self, tx_id, status, error_type, msg, start):
        result = ProcessResult(
            transaction_id=tx_id,
            status=status,
            error_type=error_type,
            error_message=msg
        )
        result.latency_ms = (time.time() - start) * 1000
        self.metrics.record(result)
        return result