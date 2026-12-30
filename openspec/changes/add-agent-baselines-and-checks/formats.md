# Record formats

**Ratified on 2026-12-29 for implementation and isolated testing only.** The [decision record](review/ratification-formats-2026-12-29.md) lists the exact files. This page covers the four new records that openMFA defines. openAgent's formats page lists all eight records that the three projects exchange and the rules they share. [Baseline requirements](specs/agent-baseline/spec.md) · [Check requirements](specs/agent-check/spec.md) · [Design](design.md)

## Test answer

The agent's copy key signs one [test answer](../../../contracts/test-answer-v0.schema.json) for each question. The label is `openMFA.test-answer.v0\0`.

- It names the run, the question number, and digests of the exact question and answer. The answer itself travels beside it.
- It names the challenge that opened the run. The wallet signs answers only for a challenge it has already accepted, so another service cannot collect them.
- **Keep the answer's digest as private as the answer.** Many answers are one word, so a digest is easy to guess.

## Agent baseline

openMFA signs one [baseline](../../../contracts/agent-baseline-v0.schema.json) for each complete run. The label is `openMFA.agent-baseline.v0\0`.

- The registry can read everything except `sealed`. That covers the request reference, the agent's key, the test set version and its digest, and the time.
- `sealed` holds the contents. Only openMFA opens them, so their inner format needs no ratification and is left to the build.
- There is no agent number, score or grade.

## Baseline lock

Each baseline has its own data key. The [lock](../../../contracts/baseline-lock-v0.schema.json) is that key, locked by openMFA's sealing key. The label is `openMFA.baseline-lock.v0\0`.

**It is a separate record on purpose.** Replacing the sealing key means locking every data key again. If the lock were part of the baseline, each replacement would break the baseline's signature. The registry stores the baseline once and keeps the newest lock beside it.

## Agent check result

openMFA signs a [result](../../../contracts/agent-check-result-v0.schema.json) for the service. The label is `openMFA.agent-check-result.v0\0`. The format allows three results and nothing else:

| Level | Outcome | Checked | Not checked |
| --- | --- | --- | --- |
| 1 | passed | ID, key, active status | Sign-out, setup, live behavior |
| 2 | passed | ID, key, active status, signed-out copy, owner's confirmations | Setup, live behavior |
| 2 | unknown | The same, with the confirmations overdue | Setup, live behavior |

A service verifies the signature, then the outcome, level, service, its own reference and the expiry. A refusal has no result.

A program that checks only the signature could still take an unknown for a pass. The format cannot prevent that, so the conformance tests must cover it. The schema only keeps the two apart: "unknown" appears only with overdue confirmations, and "passed" never does.

**Correction to the design:** the approved design said that the outcome would come first in the format. Canonical JSON sorts fields by name, so it cannot. The project owner approved correcting that sentence on 2026-12-29.

## Rules that the formats alone cannot enforce

- A result lasts at most 60 seconds, and no longer than the status statement, the copy key, the ID or openMFA's signing key.
- Baselines and results are signed with different keys.
- `answered_at` falls inside the run, and each question is answered once.

## Agreed choices

The project owner agreed to these choices on 2026-12-29.

| Choice | Why |
| --- | --- |
| Keep the lock separate from the baseline | The design wants both a signed baseline and a sealing key that can be replaced. One record cannot do both. The lock names the sealing key, and the baseline names the signing key. |
| Name the run's challenge in each test answer | It ties every answer to a service that the wallet has already checked |
| List the active ID as checked at level 1 | openMFA asks the registry at both levels and refuses an ID that is not active. An earlier rule listed current status as not checked. |

## Examples

The [examples](../../../tests/runtime_contracts/examples/) include one of each record and all three results, with real signatures from public test keys. Never use those keys for anything real.
