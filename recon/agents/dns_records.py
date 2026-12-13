"""DNS agent: A, AAAA, MX, NS and TXT records through DNS over HTTPS."""
from ..fetch import dns

RECORD_TYPES = ("A", "AAAA", "MX", "NS", "TXT")


def run(target, timeout=25):
    records, errors, elapsed = {}, [], 0.0
    for rrtype in RECORD_TYPES:
        res = dns(target, rrtype, timeout=timeout)
        elapsed += res["elapsed"]
        if res["error"]:
            errors.append(f"{rrtype}: {res['error']}")
        records[rrtype] = res["answers"]
    return {
        "agent": "dns",
        "target": target,
        "records": records,
        "count": sum(len(v) for v in records.values()),
        "elapsed": round(elapsed, 2),
        "errors": errors,
    }
