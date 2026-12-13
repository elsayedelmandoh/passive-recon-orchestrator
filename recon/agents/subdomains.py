"""Subdomain agent: names that appear in certificate transparency logs (crt.sh),
then a DNS resolution check on the ones found.

crt.sh is a public, keyless service. The resolution check uses the host's resolver
through getaddrinfo, capped so a large domain cannot turn into hundreds of lookups.
"""
import concurrent.futures
import socket
import time
import urllib.parse

from ..fetch import get_json

CRT_SH = "https://crt.sh/"


def _names_from_crtsh(target, timeout=40, attempts=3):
    """crt.sh is a free service that rate-limits, so a failed call is retried before giving up."""
    q = urllib.parse.urlencode({"q": f"%.{target}", "output": "json"})
    last_err, elapsed_total = "", 0.0
    for attempt in range(attempts):
        data, elapsed, err = get_json(f"{CRT_SH}?{q}", timeout=timeout)
        elapsed_total += elapsed
        if not err and data is not None:
            names = set()
            for row in data:
                for name in (row.get("name_value") or "").split("\n"):
                    name = name.strip().lower().lstrip("*.").rstrip(".")
                    if name.endswith(target) and name != target:
                        names.add(name)
            return sorted(names), elapsed_total, ""
        last_err = err or "no data"
        time.sleep(3 * (attempt + 1))
    return [], elapsed_total, last_err


def _resolves(name):
    try:
        socket.setdefaulttimeout(6)
        socket.getaddrinfo(name, None)
        return True
    except Exception:
        return False


def run(target, max_resolve=60, timeout=40):
    names, elapsed, err = _names_from_crtsh(target, timeout=timeout)
    sample = names[:max_resolve]
    resolved = []
    if sample:
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
            flags = list(pool.map(_resolves, sample))
        resolved = [n for n, ok in zip(sample, flags) if ok]
    return {
        "agent": "subdomain",
        "target": target,
        "source": "crt.sh certificate transparency",
        "names": names,
        "count": len(names),
        "checked": len(sample),
        "resolved": resolved,
        "resolved_count": len(resolved),
        "elapsed": round(elapsed, 2),
        "errors": [err] if err else [],
    }
