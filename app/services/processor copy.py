import time
import asyncio

from app.core.validator import TransactionValidator
from app.core.deduplicator import Deduplicator
from app.core.metrics import Metrics
from app.core.retry import RetryHandler

from app.services.external_service import ExternalService

from app.ai.anomaly import AIAnomalyDetector
from app.ai.classifier import AIErrorClassifier

from app.models.enums import Status, ErrorType
from app.models.transaction import ProcessResult


class TransactionProcessor:

    def __init__(self, concurrency_limit=10):
        self.validator = TransactionValidator()
        self.dedup = Deduplicator()
        self.metrics = Metrics()
        self.service = ExternalService()
        self.retry = RetryHandler()

        # AI components
        self.ai_anomaly = AIAnomalyDetector()
        self.ai_classifier = AIErrorClassifier()

        # concurrency control
        self.semaphore = asyncio.Semaphore(concurrency_limit)

    async def process_one(self, raw_tx: dict) -> ProcessResult:
        start = time.time()

        try:
            # ✅ validate
            tx = self.validator.validate(raw_tx)

            # ✅ deduplication
            if self.dedup.is_duplicate(tx.id):
                result = ProcessResult(
                    transaction_id=tx.id,
                    status=Status.FAILED,
                    error_type=ErrorType.PERMANENT,
                    error_message="Duplicate transaction"
                )
                result.latency_ms = (time.time() - start) * 1000
                self.metrics.record(result)
                return result

            # 🤖 AI anomaly detection
            if self.ai_anomaly.is_anomalous(tx):
                result = ProcessResult(
                    transaction_id=tx.id,
                    status=Status.FAILED,
                    error_type=ErrorType.PERMANENT,
                    error_message="Anomalous transaction detected"
                )
                result.latency_ms = (time.time() - start) * 1000
                self.metrics.record(result)
                return result

            # 🔒 concurrency limit
            async with self.semaphore:
                response = await self.retry.execute(self.service.call, tx)

            # 🤖 AI-based classification
            if response["status"] == 200:
                result = ProcessResult(
                    transaction_id=tx.id,
                    status=Status.SUCCESS
                )
            else:
                error_type, msg = await self.ai_classifier.classify(response=response)

                result = ProcessResult(
                    transaction_id=tx.id,
                    status=Status.FAILED,
                    error_type=error_type,
                    error_message=msg
                )

        except Exception as e:
            # 🤖 AI classification for exceptions
            error_type, msg = await self.ai_classifier.classify(error=e)

            result = ProcessResult(
                transaction_id=tx.id if 'tx' in locals() else "unknown",
                status=Status.FAILED,
                error_type=error_type,
                error_message=msg
            )

        # ⏱ latency
        result.latency_ms = (time.time() - start) * 1000

        # 📊 metrics
        self.metrics.record(result)

        return result