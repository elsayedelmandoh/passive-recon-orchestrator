# passive-recon-orchestrator

The orchestration slice of a multi-agent reconnaissance system: a scope validator, passive DNS, certificate-transparency and RDAP agents, and a synthesis step that cross-checks them. Every target is checked against `scope.json` first, and anything outside it is refused before a single query goes out.

Stack: Python 3.10, standard library only (`urllib`, `json`, `concurrent.futures`), DNS over HTTPS, certificate transparency logs at crt.sh, RDAP.

The wider project is a four-person MSc project in Artificial Intelligence and Data Science at Queen's University: Elsayed Elmandoh (NLP and agentic AI), Mohamed Kamal (AI and offensive security), Senior Data Scientist - [LinkedIn](https://www.linkedin.com/in/mohamed-kamal-has/), Mostafa Elofy (AI and threat intelligence), AI Engineer, and Mohamed Zidan (AI and adversarial AI), Teaching Assistant at Air Defense College, MSc AI and Data Science at Queen's University - [LinkedIn](https://www.linkedin.com/in/mohamed-zidan-adc/). What is built in this repository is Elsayed's slice: the orchestration, the scope validator and three passive agents. It is not the team's system, and nothing here publishes their work.

## What runs now

```bash
python -m recon.cli --scope scope.json --target example.com --target python.org
```

- **Scope validator.** Every target is checked against `scope.json` before a single query goes out. A target outside it is refused and logged, not queried.
- **Three passive agents**, one source each: DNS records (A, AAAA, MX, NS, TXT) through DNS over HTTPS; subdomains from certificate transparency logs at crt.sh, then a resolution check on what it finds; registration data (registrar, dates, nameservers, status) through RDAP.
- **Synthesis.** The agents' typed output is merged into one profile, and the sources are cross-checked against each other: which nameservers DNS and RDAP both report, which subdomains actually resolve.
- **Output.** `data/profiles.json`, a markdown profile per target in `docs/profiles/`, and `data/run.json` with the timings.

The agents run concurrently under the design's cap of four at a time.

## The result

One passive run over two public targets, 2.39 seconds in total:

| Target | DNS answers | Names in certificate logs | Of those checked, resolving | Registrar | Registered |
| --- | --- | --- | --- | --- | --- |
| example.com | 9 | 10 | 2 of 10 | Internet Assigned Numbers Authority (reserved) | 1995-08-14 |
| python.org | 26 | 76 | 49 of 60 | Gandi SAS | 1995-03-27 |

Both targets' nameservers match across DNS and RDAP, which is the cross-check the synthesis step exists to do. The run also refuses `not-in-scope.example` before any query, which is the scope guard doing its job.

The full output, with every record and every timing, is in [docs/results.md](docs/results.md), written by `scripts/report.py` from the run's own JSON.

## The figure

![What the passive sources returned, and what each agent cost in time](docs/figures/recon.png)

Left: DNS answers, names found in certificate logs, and how many of those resolve, per target. Right: the seconds each agent took. Drawn from `data/profiles.json` and `data/run.json`.

## The demo

`docs/demo/recon-demo.mp4` is an 8.2-second silent capture of the run, rendered from the run's own output, with the transcript beside it in `docs/demo/recon-demo-transcript.txt`.

## Layout

| Path | What it is |
| --- | --- |
| `recon/scope.py` | The scope validator and its `OutOfScopeError` |
| `recon/agents/dns_records.py` | DNS agent, over DNS over HTTPS |
| `recon/agents/subdomains.py` | Subdomain agent: crt.sh, then a resolution check |
| `recon/agents/rdap.py` | Registration agent, over RDAP |
| `recon/synthesis.py` | Merge, cross-check, render the profile |
| `recon/cli.py` | Runs the agents against the scope, writes the profiles and the run log |
| `scripts/report.py` | Builds `docs/results.md` and the figure from the run's JSON |
| `scripts/make_demo_video.py` | Renders the run's output as the demo video |
| `scope.json` | The targets this run is authorised for, and the mode |
| `docs/01-project-definition/` | The original design, unchanged |

## Known limits

- **No planner model.** The design specifies a ReAct loop over a local Llama 3.1 8B or Qwen 2.5 7B planner. This build has a fixed three-agent pipeline and calls no model, so nothing here tests whether a small local model can plan recon.
- **Three of the eight sources.** Shodan, Censys, VirusTotal, the GitHub search API and Hunter.io are not implemented; four of those need API keys the design stores in `.env`.
- **No recall figure.** The proposal's 85% recall target needs hand-built ground truth on five authorised targets. There is no ground truth here, so the run reports counts and cross-source agreement, not recall.
- **Two public targets, not engagement targets.** example.com is IANA's reserved documentation domain and python.org is the Python Software Foundation's site. Both were queried passively only: DNS, certificate transparency and RDAP, no probing.
- **crt.sh rate-limits.** The subdomain agent retries, and a run where it gives up records the error rather than a zero.
- **The resolution check is capped** at 60 names per target, so a large domain is sampled, not fully resolved.

## Author

Elsayed Elmandoh - NLP/LLM Engineer - [elsayedelmandoh.github.io](https://elsayedelmandoh.github.io/)
