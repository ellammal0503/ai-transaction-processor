from dataclasses import dataclass
from typing import Optional
from app.models.enums import Status, ErrorType

@dataclass
class Transaction:
    id: str
    amount: float
    currency: str
    timestamp: float

@dataclass
class ProcessResult:
    transaction_id: str
    status: Status
    error_type: Optional[ErrorType] = None
    error_message: Optional[str] = None
    latency_ms: float = 0.0