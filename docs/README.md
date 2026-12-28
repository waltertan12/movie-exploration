# How the docs work

A smaller version of the loop-transformer harness. If it is not in the docs, it did not happen.

| file | holds | when to write |
|---|---|---|
| `HANDOFF.md` | what works, what is blocked, next action | overwrite when the state changes |
| `hypotheses.md` | each hypothesis (H-number), its test, its verdict | when an idea becomes testable, when a verdict lands |
| `plan.md` | next steps, with rules written before results | before a run |
| `decisions.md` | choices that change what a result means (D-number) | when made. Append only |
| `results/` | one write-up per finished experiment | when it is scored |
| `pages.md` | links to every HTML page, its file and its script | when a page is made or replaced |
| `research-log.md` | results and surprises, in time order | after each result. Append only |

Order: hypothesis, rule in the plan, run, log entry, verdict, handoff.
Use absolute dates. Never reuse a number. Correct an old entry with a dated note below it.
Left out on purpose, until needed: glossary, ideas, specs, prior art, job queue and hooks.
