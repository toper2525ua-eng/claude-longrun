---
type: protocol
name: correction-protocol
scope: meta
read_at: whenever the owner corrects the agent (proactive — not via the Skill tool)
---

# Correction protocol — turning "no, not like that" into something durable

This is a **proactive** protocol. The agent recognizes a correction from the shape of the
owner's message and runs this itself.

## Why this is not a Skill

A correction is a **reaction to the agent's own behaviour**, not an external trigger. The
owner says "no, wrong" and the agent has to recognize that as a learning signal. You cannot
model that reliably through Skill description-matching, because corrections range from
"rename this" to "forget what I said about X". So it is a protocol the agent holds
permanently, not a tool it decides to call.

## Triggers — how to tell it is a correction

Signals in the owner's message:

- "not like that / wrong / the other way around"
- "not there, here"
- "redo it"
- "no, I meant..."
- a reversal ("use X instead of Y")
- "don't put / don't write / remove that"

If unsure, ask **"one-off, or a rule going forward?"** before recording it as persistent.
That single question is worth asking — over-generalizing a one-off correction produces a
rule that fights you three weeks later.

## Steps

### 1. Identify what was corrected

Categories:

- **destination** — where things go ("not in Tools, in Patterns")
- **classification** — how to decide a type ("that's not a note, it's a task")
- **format** — how to write ("bullets here, not numbers")
- **naming** — what to call things ("kebab-case, always")
- **decision** — which option to pick ("when torn between replace and append — always append")
- **content** — what to include or leave out

### 2. Record it in `logs/corrections.json`

```json
{
  "id": "corr-042",
  "date": "YYYY-MM-DDTHH:MM:SSZ",
  "category": "destination|classification|format|naming|decision|content",
  "context": "what I was doing when I was corrected",
  "what_I_did": "how I did it first (wrong)",
  "correction": "how it should have been done",
  "scope": "one-off | persistent",
  "applied_to_skill": "<skill-name> | null",
  "rule": "one sentence, generalized"
}
```

The `rule` field is the one that earns its keep. `context` and `what_I_did` are for the
human reading back; `rule` is what the agent actually applies at the next session start.
Write it as an instruction, not a story.

### 3. Cap the size

Keep the last ~50 entries. Move older ones to `logs/corrections-archive-<period>.json`.
The point of the file is to be *read every session* — an unbounded log stops being read.

### 4. If the correction is persistent, update the skill

When `scope: persistent` and the same thing keeps recurring, write the generalized rule
directly into the relevant `.claude/skills/<name>/SKILL.md` (the `applied_to_skill` field
tells you which). This is what makes the learning survive the JSON file being archived.

Example: the owner corrects "don't file articles into the inbox as `processed: true`" three
times → add an explicit rule to that skill's "Edge cases" section.

### 5. Read at session start

At the beginning of the next session (see [`session-protocol`](session-protocol.md)) the
agent reads the last 20 corrections and accounts for them. This is the closing half of the
loop — recording without re-reading is just journaling.

## Edge cases

- **A correction contradicts an earlier one.** Record both, cross-referenced, with
  `supersedes: <id>` on the new one. Do not silently delete the old one — the contradiction
  is often the interesting part.
- **The owner says "no need to record this"** — do not write to the JSON, but hold it for
  the rest of the session.
- **Very situation-specific** — `scope: one-off`, and do not touch any skill.
