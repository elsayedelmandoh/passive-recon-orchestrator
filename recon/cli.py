"""Run the passive recon slice.

    python -m recon.cli --scope scope.json --target example.com --target python.org
    python -m recon.cli --scope scope.json --sequential        # same work, one agent at a time

The scope file is the authorisation the design requires. Any target not listed in it is
refused before a single query goes out, and the refusal is printed as part of the run.
"""
import argparse
import concurrent.futures
import json
import os
import sys
import time

from . import synthesis
from .agents import dns_records, rdap, subdomains
from .scope import OutOfScopeError, Scope

AGENTS = {"dns": dns_records.run, "subdomain": subdomains.run, "whois": rdap.run}
MAX_CONCURRENT = 4  # the design's concurrency cap


def run_target(target, scope, sequential=False):
    scope.check(target)
    started = time.time()
    results, timings = {}, {}
    if sequential:
        for name, fn in AGENTS.items():
            t0 = time.time()
            results[name] = fn(target)
            timings[name] = round(time.time() - t0, 2)
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_CONCURRENT) as pool:
            futures = {name: pool.submit(fn, target) for name, fn in AGENTS.items()}
            for name, fut in futures.items():
                results[name] = fut.result()
                timings[name] = results[name].get("elapsed", 0.0)
    wall = time.time() - started
    return results, timings, wall


def main(argv=None):
    ap = argparse.ArgumentParser(description="Passive reconnaissance over the sources the design names.")
    ap.add_argument("--scope", default="scope.json", help="scope file: the targets this run may touch")
    ap.add_argument("--target", action="append", default=[], help="target domain; repeatable")
    ap.add_argument("--sequential", action="store_true", help="run the agents one at a time instead of concurrently")
    ap.add_argument("--out", default="data/profiles.json")
    ap.add_argument("--run", default="data/run.json")
    args = ap.parse_args(argv)

    scope = Scope.from_file(args.scope)
    targets = args.target or sorted(scope.domains)
    print(f"scope: {', '.join(sorted(scope.domains))} (mode {scope.mode})")
    print(f"agents: {', '.join(AGENTS)}; {'one at a time' if args.sequential else f'up to {MAX_CONCURRENT} at once'}")
    print()

    profiles, timings, blocked = [], {}, []
    started = time.time()
    for target in targets:
        print(f"target {target}")
        try:
            results, t, wall = run_target(target, scope, args.sequential)
        except OutOfScopeError as e:
            blocked.append({"target": target, "reason": str(e)})
            print(f"  refused: {e}")
            continue
        profile = synthesis.synthesise(target, results)
        profiles.append(profile)
        timings[target] = {"agents": t, "wall": round(wall, 2)}
        print(f"  dns        {profile['dns'].get('A') and len(profile['dns'].get('A', [])) or 0} A, "
              f"{len(profile['dns'].get('MX', []))} MX, {len(profile['dns'].get('NS', []))} NS, "
              f"{len(profile['dns'].get('TXT', []))} TXT")
        print(f"  subdomains {profile['subdomains']['found']} in certificate logs, "
              f"{len(profile['subdomains']['resolved'])} of {profile['subdomains']['checked']} checked resolve")
        print(f"  whois      {profile['registration']['registrar'] or 'no registrar'} "
              f"| registered {profile['registration']['events'].get('registration', '?')}")
        print(f"  took       {wall:.2f}s")
        print()

    total = time.time() - started
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump({"profiles": profiles, "timings": timings,
                   "sequential": args.sequential, "blocked": blocked}, fh, indent=2)
    with open(args.run, "w", encoding="utf-8") as fh:
        json.dump({"scope": scope.as_dict(), "targets": targets, "sequential": args.sequential,
                   "concurrency": 1 if args.sequential else MAX_CONCURRENT,
                   "total_seconds": round(total, 2), "timings": timings, "blocked": blocked}, fh, indent=2)

    os.makedirs("docs/profiles", exist_ok=True)
    for profile in profiles:
        path = os.path.join("docs/profiles", f"{profile['target'].replace('.', '-')}.md")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(synthesis.to_markdown(profile))
        print(f"wrote {path}")

    print(f"wrote {args.out} and {args.run}")
    print(f"{len(profiles)} profiles in {total:.2f}s total")
    return 0


if __name__ == "__main__":
    sys.exit(main())
