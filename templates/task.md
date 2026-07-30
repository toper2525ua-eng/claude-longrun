---
type: task
project: {{slug}}
created: {{YYYY-MM-DD}}
status: intake     # intake | running | review | done
agents: []         # worker slugs, e.g. [be-invoice-export, fe-invoice-export]
blocks: []         # task slugs waiting on this one
blocked-by: []     # task slugs this one needs; empty + status != done = READY
---

# TASK — {{short name}}

> The coordination file for one task. **Worker reports are written HERE**, each into its own
> anchor — not into the control chat. The chat stays light; the audit trail stays complete.

## Brief (intake)

- **Goal:** _one sentence — what changes_
- **Done when:** _a checkable criterion (test green / field in state / owner sees X)_
- **Scope:** _what we touch_
- **Non-scope:** _what we explicitly do not_
- **Forks (questions to the owner + answers):**
  - _?_ → _answer_
- **Route:** _myself / worker(s) + which playbook / by hand, no agents_

## Expect-trouble (high-risk tasks only: money / migrations / security)

| Step (≤5) | Success signal — what I will SEE | Most likely SILENT failure → counter-move | Tripwire: stop and flag if… |
|---|---|---|---|
|  |  |  |  |

## Decomposition

| # | Piece | Executor | Playbook | Files (must NOT overlap between workers) |
|---|---|---|---|---|
| 1 |  |  |  |  |

## Agent reports

<!-- report:agent-1 — worker writes here: what it did · self-check against the playbook · actual test count · git inventory of files touched · open questions for the owner -->

## Verification

- **L1 (self-check + tests):** _from the reports above — X/X_
- **L2 (control review):** _diff reviewed against scope; findings_
- **L3 (skeptic — money / migrations / security only):** _refutation verdict, or "n/a"_

## GO report

- **Verified:** _each item = WHAT + HOW checked (command, test, log line)_
- **Assumed:** _each item = WHAT + WHY safe + what would disprove it_
- **Tripwires:** _none fired / X fired → resolution_

## Summary

- **Shipped:** _sha · CI · health_
- **Spend:** _from the session digest, approximate_
- **Session log:** _link_
