"""The synthesis step: merge the agents' typed output into one profile, and cross-check
the sources against each other rather than just concatenating them."""
import datetime


def synthesise(target, results):
    dns_res = results.get("dns", {})
    sub = results.get("subdomain", {})
    who = results.get("whois", {})

    ns_dns = {n.lower().rstrip(".") for n in dns_res.get("records", {}).get("NS", [])}
    ns_whois = {n.lower().rstrip(".") for n in who.get("nameservers", [])}
    addresses = sorted(set(dns_res.get("records", {}).get("A", [])) |
                       set(dns_res.get("records", {}).get("AAAA", [])))
    mx = [m.split()[-1].rstrip(".") for m in dns_res.get("records", {}).get("MX", []) if m]

    return {
        "target": target,
        "generated_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "mode": "passive",
        "dns": dns_res.get("records", {}),
        "addresses": addresses,
        "mail_hosts": sorted(set(mx)),
        "registration": {
            "registrar": who.get("registrar", ""),
            "events": who.get("events", {}),
            "status": who.get("status", []),
        },
        "subdomains": {
            "found": sub.get("count", 0),
            "checked": sub.get("checked", 0),
            "resolved": sub.get("resolved", []),
            "source": sub.get("source", ""),
        },
        "correlation": {
            "nameservers_in_both_sources": sorted(ns_dns & ns_whois),
            "nameservers_only_in_dns": sorted(ns_dns - ns_whois),
            "nameservers_only_in_whois": sorted(ns_whois - ns_dns),
        },
        "errors": [e for r in results.values() for e in r.get("errors", [])],
    }


def to_markdown(profile):
    reg = profile["registration"]
    corr = profile["correlation"]
    lines = [f"# Target profile: {profile['target']}", "",
             f"Passive only, generated {profile['generated_at']}.", ""]
    lines.append("| Finding | Value |")
    lines.append("| --- | --- |")
    lines.append(f"| Addresses | {', '.join(profile['addresses']) or 'none'} |")
    lines.append(f"| Mail hosts | {', '.join(profile['mail_hosts']) or 'none'} |")
    lines.append(f"| Registrar | {reg['registrar'] or 'not published'} |")
    lines.append(f"| Registered | {reg['events'].get('registration', 'not published')} |")
    lines.append(f"| Expires | {reg['events'].get('expiration', 'not published')} |")
    lines.append(f"| Subdomains in certificate logs | {profile['subdomains']['found']} |")
    lines.append(f"| Of those, resolving in DNS | {len(profile['subdomains']['resolved'])} "
                 f"of {profile['subdomains']['checked']} checked |")
    lines.append("")
    lines.append("## Nameservers, cross-checked")
    lines.append(f"- In both DNS and RDAP: {', '.join(corr['nameservers_in_both_sources']) or 'none'}")
    if corr["nameservers_only_in_dns"]:
        lines.append(f"- Only in DNS: {', '.join(corr['nameservers_only_in_dns'])}")
    if corr["nameservers_only_in_whois"]:
        lines.append(f"- Only in RDAP: {', '.join(corr['nameservers_only_in_whois'])}")
    lines.append("")
    if profile["subdomains"]["resolved"]:
        lines.append("## Subdomains that resolve")
        for name in profile["subdomains"]["resolved"]:
            lines.append(f"- {name}")
        lines.append("")
    if profile["errors"]:
        lines.append("## Source errors")
        for e in profile["errors"]:
            lines.append(f"- {e}")
        lines.append("")
    return "\n".join(lines)
