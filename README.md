# recon-on-cyber-target

The proposal and full design for a multi-agent reconnaissance system: a planner agent decomposes a target, seven specialised agents gather open-source intelligence on it, and a synthesis agent turns their output into a structured target profile. It is the graduation-project proposal for the MSc in Artificial Intelligence and Data Science at Queen's University.

The repository holds the definition. There is no code yet.

## What is in the repository

| Path | What it is |
| --- | --- |
| `docs/01-project-definition/01-problem.md` to `07-constraints.md` | The problem, goal, related work, research notes, data sources, proposed solution and the constraints the system must work under |
| `docs/01-project-definition/08-architecture.md` | The component breakdown, the data flow and the architecture decisions |
| `docs/01-project-definition/09-stack.md`, `10-structure.md`, `11-workflow.md` | The stack with versions, the repository layout, the working method |
| `docs/01-project-definition/12-timeline.md` | The 98-line timeline |
| `docs/01-project-definition/13-references.md` | The reference list |
| `docs/01-project-definition/14-proposal.md`, `14-proposal.pdf` | The proposal: team, executive summary, approach, data strategy, evaluation |

## What the design commits to

| Commitment | Value | Where it is written |
| --- | --- | --- |
| Sources queried at runtime | 8 public sources: crt.sh, Shodan, Censys, VirusTotal, whois and ipwhois, dnspython, the GitHub search API, Hunter.io | `05-dataset.md` |
| Agents | A planner, 7 specialised sub-agents, a synthesis agent | `06-solution.md` |
| Default mode | Passive only; active probing behind an explicit flag and a scope confirmation | `07-constraints.md` |
| Run time | Under 10 minutes for a full passive run on a standard domain | `07-constraints.md` |
| Concurrency | At most 4 sub-agents at once | `08-architecture.md` |
| Evaluation | 85% or better recall against manually built ground truth on 5 authorised targets | `14-proposal.md` |
| Out of scope | No exploitation, no payloads, no post-exploitation, no personal data stored beyond the target profile | `07-constraints.md` |

Every number in that table is a target the proposal sets itself. None of them has been measured, because nothing has been built.

## The system as written

![The reconnaissance system as written in the project definition](docs/figures/architecture.png)

The figure redraws `08-architecture.md`, box for box: the target and scope entering a scope validator, the planner's ReAct loop fanning out to the seven sub-agents with the tool each one owns, the synthesis agent merging and scoring what comes back, and the three output files. It is the design. No box in it runs.

## What it actually did

- Wrote the design: 1,156 lines across 15 documents, including the constraints the system has to respect (scope enforcement, passive by default, per-source rate limits, structured outputs, a reasoning trace, documented authorisation for every test target) and a timeline.
- Wrote the proposal around it: 179 lines covering the team, the executive summary, the approach, the data strategy and the evaluation plan.

It did not write the system. There is no planner, no sub-agent, no scope validator and no synthesiser in the repository, and `.gitignore` is the only file that is not documentation.

## Known limits

- The evaluation design needs 5 authorised targets with hand-built ground-truth profiles. Those targets are not listed, and the recall figure is a goal, not a result.
- Four of the eight sources (Shodan, Censys, VirusTotal, Hunter.io) need API keys, and the design says keys live in a `.env` file. No key handling is implemented, so what the free tiers allow is untested.
- The planner and the synthesiser are specified as local Llama 3.1 8B or Qwen 2.5 7B through Ollama on a CPU-only laptop. Whether that reasoning quality is enough to plan recon is untested.
- No demo video, because nothing runs.

## Author

Elsayed Elmandoh - NLP/LLM Engineer - [elsayedelmandoh.github.io](https://elsayedelmandoh.github.io/)
