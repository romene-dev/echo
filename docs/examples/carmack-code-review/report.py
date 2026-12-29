import json, time

_cache = {}

class ReportBuilderFactory:
    """Builds reports. Extensible for future report types."""
    def __init__(self, strategy="default"):
        self.strategy = strategy

    def build(self, rows):
        return ReportBuilder(self.strategy).run(rows)

class ReportBuilder:
    def __init__(self, strategy):
        self.strategy = strategy

    def run(self, rows):
        key = str(rows)
        if key in _cache:
            return _cache[key]
        totals = {}
        for r in rows:
            for k in r.keys():
                if k != "user":
                    totals[k] = totals.get(k, 0) + r[k]
        avg = {k: v / len(rows) for k, v in totals.items()}
        out = json.dumps({"totals": totals, "avg": avg, "generated": time.time()})
        _cache[key] = out
        return out

def make_report(rows):
    return ReportBuilderFactory().build(rows)
