"""Whois / ASN agent, over RDAP: registrar, creation and expiry dates, nameservers
and the abuse contact the registry publishes."""
from ..fetch import get_json

RDAP = "https://rdap.org/domain/"


def run(target, timeout=25):
    data, elapsed, err = get_json(RDAP + target, timeout=timeout, headers={"Accept": "application/rdap+json"})
    if err or not data:
        return {"agent": "whois", "target": target, "registrar": "", "events": {}, "nameservers": [],
                "status": [], "elapsed": round(elapsed, 2), "errors": [err or "no data"]}
    registrar = ""
    for entity in data.get("entities", []):
        roles = entity.get("roles", [])
        if "registrar" in roles:
            for item in entity.get("vcardArray", [[], []])[1]:
                if item[0] == "fn":
                    registrar = item[3]
    events = {e.get("eventAction"): e.get("eventDate", "")[:10] for e in data.get("events", [])}
    return {
        "agent": "whois",
        "target": target,
        "source": "RDAP",
        "registrar": registrar,
        "events": events,
        "nameservers": [n.get("ldhName", "").lower() for n in data.get("nameservers", [])],
        "status": data.get("status", []),
        "elapsed": round(elapsed, 2),
        "errors": [],
    }
