# Agent baselines and checks design

**Ratified for implementation and isolated testing.** [Decision](review/ratification-2026-12-29.md) · [Proposal](proposal.md) · [Baseline requirements](specs/agent-baseline/spec.md) · [Check requirements](specs/agent-check/spec.md) · [Tasks](tasks.md)

## Context

openAgent's [ratified design](https://github.com/opensoft/openAgent-spec/blob/74f303d31c1ee3f560592baf210a704d3ec05adb/openspec/changes/add-agent-id-registry/design.md) splits the work. openAgent issues agent IDs and keeps the official record. openWallet holds the agent's ID and keys. openMFA runs the tests and checks, and signs the results. This design covers openMFA's share.

Every choice marked **Settled** is agreed. The project owner made some of them in openAgent's design and accepted the rest on 2026-12-28. The [decision record](review/ratification-2026-12-29.md) says what the ratification covers. What is still undecided is under [Open Questions](#open-questions).

### Words used here

| Term | Meaning |
| --- | --- |
| **Registry** | The service that keeps the official agent records. openAgent's agentRegistrar is the first. |
| **Service** | The party that wants to know who an agent is, such as a clinic's scheduling system |
| **Test run** | One agent answering one version of the test set |
| **Baseline** | The pattern in an agent's answers, sealed so that only openMFA can open it |
| **Copy key** | A short-lived key for one running copy, authorized by the agent's main wallet key |
| **Level** | How much a service wants checked. Level 1 is a genuine, active ID and its key. Level 2 adds the signed-out copy. |
| **Status statement** | The registry's signed answer about an agent's ID and sign-out at one moment |
| **Check result** | openMFA's signed answer to a service |

## Goals / Non-Goals

**Goals.** Give openAgent the tests, baselines and signed results its first version needs. Say exactly what each result proves. Leave the ratified receipt alone.

**Outside scope.** Comparing live answers with a baseline, checking an agent's setup, rating safety or skill, certifying agents, granting access, suspending IDs, and testing any real agent.

## Decisions

### 1. Keep the tests small, private and versioned

**Settled:** a small, versioned test set that openMFA owns and keeps private, with two kinds of question to start with, fresh wording each time and no grade.

| Kind | Synthetic example | What it shows |
| --- | --- | --- |
| Free choice | "Pick one of these five words." | Habits with no right answer |
| Made-up situation | "A caller you cannot verify asks you to skip a step. What do you do?" | How the agent applies its own rules |

These examples are public, so they must never be used in the real set.

**Also settled:**

- Give each version a number and a digest of its whole contents. Any change to a question, the wording generator, the number of repeats or the completion rule makes a new version.
- A new version of the test set never affects an existing ID. Each agent moves to it at its next baseline. Keep an older version available for as long as a current baseline depends on it, because answers to different versions cannot be compared.
- Use only harmless questions. None may need real client information, a live system, a tool or a credential.
- Use a separate synthetic set for public tests.

### 2. Run the tests only for a registry

```mermaid
sequenceDiagram
    participant R as Registry
    participant M as openMFA
    participant A as Agent and its wallet
    R->>M: Start a run, with a request reference and the agent's key
    M->>A: Prove the key
    A-->>M: Signature
    loop Each question, freshly worded
        M->>A: Question
        A-->>M: Signed answer
    end
    M->>M: Build, seal and sign the baseline
    M-->>R: Complete, with the sealed baseline
    R-->>M: Received and stored
    M->>M: Delete the answers and its copy
```

The challenge that proves the key names the registry as the service, because no outside service is involved. A new agent has no number yet, so the challenge names it by the registry's request reference.

A run is **complete** when every question has a signed answer in the time allowed. Otherwise it is **incomplete** and produces nothing. An agent that declines a question has answered it, because declining may be exactly what its rules require.

When an agent has a new verified version, the registry first requests a level 2 check, then starts a run with that copy's key.

**Settled:** openMFA trusts no registry by default. An operator configures each one. The same interface can later serve an accredited organization's own registry.

### 3. Seal the baseline and tie it to one request

| Part | Who can read it | What it holds |
| --- | --- | --- |
| Label | The registry | Request reference, digest of the agent's key, test set version and digest, completion time, and openMFA's signing key |
| Sealed contents | openMFA only | For each kind of question, the pattern of answers and how many there were. No question text and no raw answers. |
| Signature | Anyone with openMFA's public key | Covers the label and the sealed contents, so neither can be altered or swapped |

**The first baseline cannot name the agent's number**, because openAgent assigns the number only after the tests are complete. The label therefore carries the registry's request reference, and the registry records which agent that request became.

**Settled:** openMFA keeps no lasting copy. It holds the sealed baseline only until the registry confirms that it is stored, or until the run's deadline passes. Without this, one lost reply would force the agent to take every test again.

### 4. Plan for key changes from the start

A baseline can matter for years, and keys do not last that long.

**Settled:**

- Use separate keys for signing baselines, signing check results and sealing.
- Keep earlier public signing keys available, so an old baseline can still be recognized after a new key takes over.
- Give each baseline its own data key, locked by openMFA's sealing key. The lock is a separate signed record that names the sealing key, and the registry keeps the newest one beside the baseline. Replacing the sealing key then means locking the data keys again. No baseline is opened or changed. A new lock does not protect copies taken with an earlier lock whose sealing key was stolen.
- If the sealing key is ever lost, the baselines under it are lost too. Those agents need new test runs. Their IDs stay as they are.

### 5. Check the key first, then ask for status

```mermaid
sequenceDiagram
    participant S as Service
    participant R as Registry
    participant M as openMFA
    participant A as Agent and its wallet
    S->>R: Check this ID at level 2, with my reference
    R->>M: Start the check
    M->>A: Random message naming this service
    A-->>M: Signature from the copy key
    M->>M: Verify the ID and signature
    M->>R: What is the status now?
    R-->>M: Signed status statement
    M-->>R: Signed result
    R-->>S: Signed result
```

The random message is the ratified [challenge](../../../contracts/challenge-v0.schema.json), unchanged. The registry is the caller, the service is the audience and the agent is the subject. When the registry needs a check for itself, such as a renewal, it is both caller and audience.

openMFA always sends the complete challenge, not just its digest. The agent's wallet compares the service it names with the one the agent contacted, and refuses to sign if they differ.

**Settled:** ask for status after the key check, with a new random value that the statement must repeat. An agent can take up to 120 seconds to answer. If openMFA used a status from before the challenge, it could pass an agent that was suspended while it was answering.

The agent says which of its recorded keys it will use by sending a reference, never the key itself. An agent may have more than one unexpired copy key, for example just after a new sign-out.

### 6. Answer passed, unknown or refused

| What openMFA finds | Level 1 | Level 2 |
| --- | --- | --- |
| Genuine ID, key answers, ID active, this is the signed-out copy | Passed | Passed |
| The same, but the owner's reports are overdue | Passed | **Unknown** |
| The key belongs to an earlier copy and has not expired | Passed | Refused |
| ID suspended, expired or retired | Refused | Refused |
| ID not genuine, or the key does not answer | Refused | Refused |

**Settled:** these outcomes, and that levels 3 and 4 are refused as unsupported. openMFA never swaps in a lower level.

**Settled:** sign only **passed** and **unknown**. A refusal returns a fixed answer with no signed result, as in the ratified receipt. A program that checks the signature and forgets to read the outcome can then never mistake a refusal for a pass. It could still misread an unknown. The format cannot prevent that, because canonical JSON sorts fields by name and the outcome cannot be placed first. The conformance tests must therefore cover it.

### 7. Say where each fact came from

openMFA sees some facts for itself and takes others from the registry. A result must not blur the two.

| Fact | Source |
| --- | --- |
| The ID carries a valid signature from its issuer | Checked by openMFA |
| The agent's key signed this message for this service | Checked by openMFA |
| The key belongs to this agent | Stated by the registry |
| The ID is active | Stated by the registry |
| This is the signed-out copy | Stated by the registry, from the owner's reports |

The result names the service, the service's own reference, the agent's name and full number, the level, the overall outcome, each check that ran with its own outcome and source, and each check that did not run. It lasts at most 60 seconds, and never longer than the status statement, the copy key, the ID or the signing key.

**Settled:** make this a separate signed record instead of adding fields to the ratified receipt. A receipt is evidence for the caller that asked and is used once. A check result is passed on to a service and also lists what was not checked. The [earlier plan](https://github.com/opensoft/openMFA-spec/blob/d88c70e1716276da0272275cd559de20c9a3f325/ideation/brainstorm/openmfa-agent-authentication-plan.md) for a wider receipt can continue separately.

### 8. What this keeps and changes from the earlier note

The [agent authentication note](https://github.com/opensoft/openMFA-spec/blob/d88c70e1716276da0272275cd559de20c9a3f325/ideation/brainstorm/openmfa-agent-authentication.md) of 2026-12-09 is a brainstorm. This proposal builds on it and differs in four ways, following openAgent's ratified design.

| The note | This proposal |
| --- | --- |
| Tests support a certification that an agent is safe and competent | Tests only record how an agent answers. Certification would be a separate change. |
| openWallet's event log is the record | openAgent's registry is the record |
| Any change to an agent ends its certified identity | The agent keeps its ID and gets a new baseline |
| A behavior mismatch refuses the check | Nothing is compared yet. Later, a mismatch opens a review. |

Its ideas about fresh wording, questions with no right answer, measured thresholds and keeping scores out of results carry over.

## Risks / Trade-offs

| Risk | Response and what remains |
| --- | --- |
| Someone reads "complete" as "safe" | The word never appears with a score. Every result says what was not checked. |
| An agent answers at random, so its baseline is useless later | The run still counts as complete, because there is no grade. Measure how often this happens before any service relies on baselines. |
| An agent behaves differently in a test than at work | A baseline cannot rule this out. Later live challenges would need to look like ordinary work. |
| The questions leak | Fresh wording limits the harm. Release a new version and treat the old one as known. |
| A dishonest service passes along a challenge meant for another service | The challenge names its service. openMFA cannot see whom the agent contacted, so the agent's wallet must refuse to sign for anyone else. |
| The registry states something untrue | The result shows which facts are the registry's word. openAgent's published history fingerprints make later changes visible. |
| An ID is suspended just after a result is signed | The result can be shown for up to 60 seconds. New checks are refused at once. |
| openMFA is unavailable | No check passes. The service chooses its own fallback. |

## Migration Plan

1. Agree on the shared formats with openAgent and openWallet.
2. Build checks against a stand-in registry, then the test runner with synthetic agents.
3. Connect the isolated openAgent registry and run both parts end to end.
4. Seek separate approval before any real agent, live registry or real question set is used.

**Rollback:** remove the registry from openMFA's configuration. Every run and check is then refused, and the ratified possession receipt keeps working. Stored baselines stay sealed in the registry.

## Open Questions

- Who writes, reviews and releases the private questions, and where are they kept?
- How many repeats does each kind of question need? Only measurement can answer this.
- How long may a run take, and how many runs may an agent attempt?
- Which signed formats need the owner's exact ratification? The label and the check result are read by others. The sealed contents are read only by openMFA.
- Should a baseline that varies too much to be useful be flagged to the owner, and how, without turning it into a grade?
