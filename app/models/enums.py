from enum import Enum

class Status(str, Enum):
    SUCCESS = "success"
    FAILED = "failed"

class ErrorType(str, Enum):
    TRANSIENT = "transient"
    PERMANENT = "permanent"