---
Status: ratified
Ratified: 2026-12-29 by the project owner for implementation and isolated testing only; see review/ratification-2026-12-29.md for the approved revision and limits.
code_surface: A private test-set runner, sealed and signed agent baselines, and signed check results for a configured agent registry.
target_release: unallocated; no product version or release tag is reserved here.
---

# Agent baselines and checks

**Ratified on 2026-12-29 for implementation and isolated testing.** [Decision and scope](review/ratification-2026-12-29.md). This change enables no registry, tests no real agent and approves no deployment. [Design](design.md) · [Baseline requirements](specs/agent-baseline/spec.md) · [Check requirements](specs/agent-check/spec.md) · [Tasks](tasks.md)

## Why

openAgent will give agents an ID that other services can check. Its [ratified proposal](https://github.com/opensoft/openAgent-spec/blob/74f303d31c1ee3f560592baf210a704d3ec05adb/openspec/changes/add-agent-id-registry/proposal.md) needs two things that openMFA does not have:

- **Tests before the first ID.** The answers become the agent's baseline, like the photo on an ID card.
- **A signed answer to a service's question.** Is this ID genuine, does the agent hold its key, is the ID active, and is this the copy its owner signed out?

openMFA's ratified first version confirms that someone holds a wallet key, and its [receipt](../add-challenge-receipt-core/specs/mfa-challenge-receipt/spec.md) deliberately says nothing more. Until this change exists, openAgent cannot issue a single ID.

## What Changes

- Add a **starter test set**: small, versioned and private. It asks free choices with no right answer, and made-up situations where the agent's own rules decide the response.
- Run the test set when a configured registry asks. A run ends as **complete** or **incomplete**. There is no score, pass mark or grade.
- Turn a complete run into a **baseline** that only openMFA can open and anyone holding openMFA's public key can recognize as unchanged. The registry stores it. openMFA keeps no lasting copy.
- Run a **check** for a named service, using the ratified key check unchanged. Level 1 confirms the ID and key and that the ID is active. Level 2 also confirms that this is the signed-out copy. Ask the registry for the agent's status after the key check, so that a suspension made during the check still counts.
- Sign a new, short-lived **check result** that lists what was checked, what was not, and which facts openMFA saw for itself.

## Capabilities

### New Capabilities

- `agent-baseline` covers the test set, test runs and sealed baselines.
- `agent-check` covers checks requested by a registry and their signed results.

### Modified Capabilities

None. The ratified challenge and receipt keep their exact fields, bytes and meaning. A possession receipt still proves possession only.

## Impact

| Project | What it needs to do | Who decides |
| --- | --- | --- |
| openMFA | Everything above | This proposal |
| openAgent | Publish its agent ID format and a signed status statement, and pass on the service's own reference with each check. Its [approved design](https://github.com/opensoft/openAgent-spec/blob/74f303d31c1ee3f560592baf210a704d3ec05adb/openspec/changes/add-agent-id-registry/alignment.md) covers the statement and the reference. The formats are still to be published. | openAgent's owners |
| openWallet | Let one agent hold a main key and short-lived copy keys, and make the agent's wallet refuse to sign for a service it did not contact | openWallet's owners |

Work can start with synthetic agents and a stand-in registry before the other two are ready. New signed formats stay drafts until the owner ratifies them, as with the first receipt.
