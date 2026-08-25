from collections import defaultdict

class Metrics:
    def __init__(self):
        self.counters = defaultdict(int)
        self.latencies = []

    def record(self, result):
        self.counters[result.status.value] += 1
        if result.error_type:
            self.counters[result.error_type.value] += 1
        self.latencies.append(result.latency_ms)

    def summary(self):
        return {
            "success": self.counters["success"],
            "failed": self.counters["failed"],
            "transient": self.counters["transient"],
            "permanent": self.counters["permanent"],
            "avg_latency_ms": sum(self.latencies)/len(self.latencies) if self.latencies else 0
        }