"""One HTTP request that returns JSON, with a browser user agent and a timeout.

Every source used here is public and keyless: DNS over HTTPS, the certificate
transparency search at crt.sh, and RDAP for registration data.
"""
import json
import time
import urllib.error
import urllib.parse
import urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")
DOH = "https://dns.google/resolve"


def get_json(url, timeout=25, headers=None):
    """Return (data, elapsed_seconds, error). data is None when the call failed."""
    started = time.time()
    hdrs = {"User-Agent": UA, "Accept": "application/json"}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read().decode("utf-8", "replace")
        return json.loads(body), time.time() - started, ""
    except urllib.error.HTTPError as e:
        return None, time.time() - started, f"HTTP {e.code} {e.reason}"
    except Exception as e:
        return None, time.time() - started, f"{type(e).__name__}: {e}"


def dns(name, rrtype, timeout=25):
    """A DNS answer from Google's public resolver, so the run does not depend on the host's resolver."""
    q = urllib.parse.urlencode({"name": name, "type": rrtype})
    data, elapsed, err = get_json(f"{DOH}?{q}", timeout=timeout)
    if err:
        return {"type": rrtype, "answers": [], "elapsed": round(elapsed, 2), "error": err}
    answers = [a.get("data", "") for a in (data.get("Answer") or [])]
    return {"type": rrtype, "answers": answers, "elapsed": round(elapsed, 2), "error": ""}
