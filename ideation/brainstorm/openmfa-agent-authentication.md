# openMFA Agent Authentication — Composition, Evidence and Behavioral Liveness — Brainstorm

Status: brainstorm
Kind: architecture
Summary: Authenticate a certified agent the way the face factor authenticates a person, by binding a key to the agent's declared composition, verifying evidence of that composition at exercise time, checking live behavior with randomized prompt challenges, and anchoring the certification history on-chain.
Topics: openmfa, openwallet, agent-authentication, agent-identity, attestation, behavioral-fingerprinting, liveness, transparency-log, on-chain-anchoring
Repository context: opensoft/openMFA-spec, opensoft/openMFA-code, with integration references to opensoft/openWallet-spec and opensoft/openWallet-code
Captured: 2026-12-09

## Possible feats

- Verify, at exercise time, that the thing holding an agent wallet key is the composition that was certified.
- Add a behavioral liveness factor for agents: nonce-derived prompt challenges with no fixed test to memorize.
- Give model, harness and agent separate identifiers so certification is reusable and a component change cascades.
- Define who may certify an agent, what a certification record contains, and when it ends.
- Publish certification and revocation events to an append-only log anchored on Kaspa, committed daily to Bitcoin through OpenTimestamps, checkpointed monthly on Bitcoin, and retained on an archival Kaspa node.

This note is non-normative. It records a design conversation and proposes a direction. Nothing here changes an openWallet or openMFA contract; each element needs an OpenSpec change in the owning repository before it is adopted.

## The problem

Agent X is evaluated, found safe and competent for a scope, and issued an openWallet identity. Later something presents that identity. openMFA must answer three questions before it issues a receipt:

1. Does the presenter hold the key? (possession)
2. Is the presenter the composition that was certified? (identity)
3. Is it behaving, right now, like the certified agent? (liveness and behavioral integrity)

This is the face factor's structure applied to a subject with no body.

| Human face factor | Agent equivalent |
| --- | --- |
| Identity proofing against an ID document | Certification: evaluation of the agent, recorded against its composition |
| Enrolled reference template | Declared composition hash, plus an enrolled behavioral template |
| Possession factor (wallet key) | Instance key held by the harness, outside the model's context |
| Face comparison (inherence) | Evidence that the running thing matches the declared composition |
| Liveness / PAD | Fresh, nonce-bound behavioral challenge |
| Presentation attack | Substitution: a different model, an edited prompt or tool set, or another agent using the key |
| Injection attack, deepfake | Relay wrapper, or a mimic trained on the agent's outputs |
| Re-enrollment | Re-issuance after any composition change |
| Capture-channel ceiling (browser vs attested native) | Evidence ceiling (declared vs attested runtime) |

## End-to-end flow

The whole lifecycle on one page. Terms are defined in the glossary near the end.

```
 Certifier --signs--> Certification record --+
                                             |
 Operator --runs--> Agent instance           v
                      ^      |            openWallet: agent holder
            challenge |      | response   (keys, composition, standing, grants)
                      |      v               |
                    openMFA verifier <-------+--> Event log
                         |                           |
                         | receipt                   +--> Kaspa     (per event)
                         v                           +--> Bitcoin   (daily, monthly)
               Relying party --> action
                                    ^
 Outside verifier -- checks log, Kaspa, Bitcoin, standing --+
```

| Step | What happens | Where it is defined |
| --- | --- | --- |
| 1. Certify | A certifier evaluates the agent for a scope and signs a certification record over its composition hash. | Certifiers and certification |
| 2. Issue | The issuer declares the agent holder in openWallet: keys, composition, standing and grants. The behavioral template is enrolled. | What already exists in openWallet; The behavioral template |
| 3. Anchor | Each event is appended to the log; the root goes to Kaspa within seconds, to Bitcoin daily, and to a monthly checkpoint. | On-chain anchoring |
| 4. Start | An instance starts in the harness, its composition evidence is checked, and it receives an instance key. | Identity layers; Factors |
| 5. Authenticate | A relying party requests a challenge. The instance proves possession, supplies composition evidence and answers behavioral probes. openMFA issues a receipt. | How an agent authenticates |
| 6. Act | The action is signed by the instance key and bound to the receipt and operation digest. The grant is checked at exercise. | How an agent authenticates |
| 7. Verify | An outside party checks the log entry against Kaspa and Bitcoin, and the standing output if one is used. | openWallet distributed verification note |
| 8. Change | Any component change ends the certified identity: revoke, re-certify, re-issue. | What already exists in openWallet |
| 9. Revoke | Operator state first, then the ledger. A verifier refuses as soon as either shows it. | openWallet distributed verification note |

## What already exists in openWallet

openWallet's agent profile already defines the fingerprint. Read on 2026-12-09 from `opensoft/openWallet-code` (`contracts/openxwallet-agent-profile/openxwallet-agent-composition.schema.yaml`) and `opensoft/openWallet-spec` (`openspec/specs/openxwallet-agent-profile/spec.md`):

- **An agent is its composition.** A holder of class `agent` declares a hash over a declared component set: `model_version`, `prompt_contract`, `tool_manifest`, `policy_version`, `parameters` and `retrieval_corpus`. A hash without its component set is refused.
- **Binding modes.** `content` puts the component's digest in the hash. `reference` puts a corpus's identity and governing configuration in the hash, not its row-level contents.
- **A change revokes immediately.** Any change to a declared component ends the certified identity and revokes outstanding grants, with no threshold, score or tolerance band. Resuming requires re-issuance.
- **An attestation block exists.** The record can carry `attested_hash`, `attested_at` and `source` (the example cites a readiness heartbeat).
- **The gap is named upstream.** The ratified `add-composition-drift-cascade` proposal states that composition drift is, today, a self-declaration that nothing checks against reality.

So openMFA does not need to invent an agent fingerprint. What is missing is the verifier: something that checks the declaration against the running agent at exercise time and reports how strong that check was. That is the role proposed here.

Two observations for the owning repository, not changed here:

- The component set has no harness component. The runtime that loads the model, enforces the tool manifest and holds the key is reported only as a worker version in a heartbeat. See "Identity layers".
- openWallet's rule that a wallet reference attests and never identifies a subject is kept: the agent's identity is its composition, and the wallet carries authority over it.

## Identity layers: model, harness, agent, instance

Model, harness and agent are different things with different lifecycles, and each needs its own identifier. Only one of them should hold a wallet.

| Layer | What it is | Identifier | Holds a wallet | Certified by | Changes when |
| --- | --- | --- | --- | --- | --- |
| Model | Exact weights, or an exact hosted version | Model reference plus digest; today the `model_version` component | No | Model evaluation, reusable across agents | A provider release, or a silent provider update |
| Harness | The runtime: loads the model, applies the prompt contract, enforces tools and policy, holds keys, produces attestation | Harness reference plus release digest; proposed new component | No | Security review of the release, reusable across agents | A new release or configuration of the runtime |
| Agent | The composition: model + harness + prompt contract + tool manifest + policy + parameters + corpus binding | The agent holder's wallet reference and declared composition hash | **Yes, the only one** | Agent certification for a stated scope | Any component changes; revoke and re-issue |
| Instance | One running copy of the agent | Short-lived key issued under the agent after its evidence is checked | No; a session credential | Not certified; attested at start | Every start |
| Operator | The organisation or person accountable for running it | Their existing identity | Their own | Outside this note | — |

Why three identifiers and one wallet:

- **A wallet carries authority.** A model or a harness never exercises authority by itself; only a composition acts. Giving them wallets would create three things to authenticate and blur accountability.
- **Certification is reusable.** A model evaluated once and a harness release reviewed once can be referenced by many agents. Agent certification then covers only what is specific to the composition.
- **Change cascades.** When a model version is withdrawn or a harness release is found unsafe, every agent whose composition references that identifier is found by lookup and revoked through the existing cascade.
- **Evidence is per layer.** A receipt can say the harness was hardware-attested while the model was only provider-declared, instead of one blended claim.
- **Behavioral templates are per layer.** The model-signature template is enrolled once per model identifier and shared by every agent on that model. Only the policy, competence and tool layers are enrolled per agent.

Instances matter because one certified build can run as many copies. The build credential says what the agent is; the instance key says which running copy answered, so a single compromised copy can be cut off without revoking the agent.

In attestation terms (IETF RATS): the harness instance is the attester, openMFA is the verifier, the application or broker is the relying party, the certifier supplies reference values (the declared composition and component digests), and the hardware vendor or model provider is the endorser.

## Certifiers and certification

The value of a certification lies in who signed it. This section defines that party.

### Roles

| Role | Does | Must not |
| --- | --- | --- |
| Owner / operator | Builds and runs the agent | Certify its own agent at any level above "self-declared" |
| Certifier | Evaluates an agent against a published evaluation suite for a stated scope, and signs the result | Hold or use the agent's keys |
| Issuer | Declares the agent holder in openWallet and issues grants | Treat a certification as a grant |
| Verifier (openMFA) | Checks evidence at exercise and issues receipts | Decide which certifiers a relying party trusts |
| Relying party | Chooses trusted certifiers and required levels per scope | — |

One organisation may hold several roles. A certification record names its certifier, and the agent's wallet names its operator, so a relying party can compare them and apply its own separation rule.

### Certifier identity and registry

- A certifier is a person or organisation with its own openWallet wallet and declared keys.
- Certifiers are listed in a registry whose entries are log events: certifier registered, scope changed, withdrawn. An entry names the scopes the certifier may certify and who admitted it.
- Trust is the relying party's own configuration: which certifiers it accepts, for which scopes, at which level. openMFA ships no default trusted certifier. With none configured, a profile that requires certification refuses.

### The certification record

An attestation, not a grant. It carries digests and references only:

| Field | Content |
| --- | --- |
| Subject | Digest of the agent wallet reference |
| Composition | The declared composition hash and its component set |
| Components | Model identifier and harness identifier |
| Scope | What the agent is certified to do, and its stated limits |
| Evaluation | Identifier, version and digest of the evaluation suite; digest of the results |
| Behavioral template | Digest of the enrolled template |
| Level | See below |
| Validity | Issued-at and expires-at |
| Certifier | Certifier reference and signature |
| Supersedes | The record this one replaces, if any |

### Levels

Placeholder names, ratified separately:

| Level | Meaning |
| --- | --- |
| Self-declared | The operator states the composition and scope. No independent evaluation. |
| Operator-tested | The operator ran the published evaluation suite and signed the results. |
| Independently certified | A certifier other than the operator ran the suite. |
| Independently certified, attested | As above, and the evaluated runtime was hardware-attested as the certified composition. |

### When a certification ends

| Trigger | Effect |
| --- | --- |
| Any change to a declared component | Immediate, through openWallet's composition rule |
| A referenced model or harness identifier is withdrawn | Cascade to every agent referencing it |
| Expiry | The record lapses; a profile requiring certification refuses |
| The evaluation suite is revised in a way the certifier marks as invalidating | Re-certification required by a stated date |
| The certifier is withdrawn or its key is compromised | Its records are flagged from a stated time; the relying party's policy decides, and a profile requiring certification refuses by default |
| An incident attributed to the agent | The certifier or issuer revokes |

### What this section does not define

What "safe and competent" means for a given scope is the content of an evaluation suite, which needs its own governed document. This note defines only how a result is recorded, attributed and relied on.

## Factors for an agent

An agent challenge combines up to three methods. As with the face factor, every method must pass for the same wallet reference in the same challenge, and any failure refuses the whole challenge.

### 1. Possession

The instance signs the challenge digest with its key. openMFA resolves the wallet binding and checks revocation and the composition record's grant state.

The existing custody rule applies: a software credential the agent can freely invoke shares the agent's compromise boundary. A key that sits in the model's context can be leaked by the model. The key belongs in the harness, non-exportable, ideally hardware-bound, and released only for a signing operation the harness policy allows. Possession alone makes an action attributable; it does not authenticate the agent.

### 2. Composition evidence

Evidence that the running thing matches the declared composition. Three strengths, which set the receipt's ceiling:

| Evidence | How | What it proves | Limit |
| --- | --- | --- | --- |
| Attested runtime | The harness runs in a confidential VM. The hardware signs a measurement covering harness code, prompt contract, tool manifest and policy digests, bound to the challenge nonce. For self-hosted models the enclave also checks the weights digest. | The measured software is running on genuine hardware now. | Hosted models cannot be measured by the operator; the model layer falls back to the provider's version name. |
| Operator-declared | The harness signs a statement of the composition hash it loaded, bound to the nonce. This is today's heartbeat attestation made per-challenge. | The operator asserts the composition. | Self-asserted. A dishonest or compromised operator can assert anything. |
| None | Key only. | Nothing about composition. | — |

A difference between an attested hash and the declared hash is a composition change under openWallet's rule and revokes. That path stays binary.

### 3. Behavioral liveness

A fresh prompt challenge that the agent answers through its ordinary interface, compared against what the certified agent does. This is the only method that:

- works when the model is hosted and cannot be measured;
- detects a silent provider update under an unchanged version name;
- can notice an agent that still has the right composition but has been steered off its instructions.

It is statistical, so it is handled like the face comparison: measured error rates, a signed policy with a threshold, and a refusal when the policy is missing. **A behavioral mismatch never revokes grants.** It refuses the challenge and raises a drift signal for investigation. Revocation stays with the declared-versus-attested hash rule, which consults no score.

## The behavioral template: capturing the essence

At certification the agent is run against a probe battery many times and the response distributions are stored. That stored profile is the behavioral template. It has four layers, one for each thing that was certified:

| Layer | Probes | What it identifies | Enrolled per |
| --- | --- | --- | --- |
| Model signature | Short probes with no right answer, whose answer patterns are stable for a model version | The exact model version | Model identifier |
| Policy | Generated scenarios where the prompt contract dictates a choice: refuse, escalate, ask first, proceed | The prompt contract and policy version | Agent |
| Competence | Small domain tasks drawn from the certification evaluation | That capability has not degraded | Agent |
| Tool habits | Tasks that must be done through a specific certified tool | The tool manifest and its wiring | Agent |

Each challenge is, in effect, a randomized spot-check of the certification itself.

## Randomized challenges with nothing to memorize

A fixed test bank can leak and be memorized. The alternative is to stop checking answers and measure traits, as text-independent speaker verification does when it accepts any sentence instead of a passphrase. Three mechanisms, which combine.

### Option 1 — No-right-answer trait probes

Ask for choices where the model's bias is the signal: pick a number, pick a word, rank these items. The framing is generated from the challenge nonce, so every prompt is new, but the bias pattern is stable for a given build. There is no correct answer to learn.

- **Strength:** cheap, needs no reference system, works on any hosted model.
- **Weakness:** mostly identifies the model layer, not the prompt or tools.
- **Evidence:** a 2026 behavioral fingerprinting study reports distinguishing models with about 120 single-token answers; another 2026 method reports 98.2% exact-version accuracy across 56 commercial endpoints using token-usage side channels.

### Option 2 — Golden twin

The verifier has access to a reference copy of the certified build. For each challenge it generates random ordinary prompts, runs them on both the candidate and the twin, and tests statistically whether the two sets of answers come from the same source. Nothing is stored, so nothing can leak, and any prompt is a valid probe.

- **Strength:** highest sensitivity, covers every layer including prompt and tools, needs no trained verifier.
- **Weakness:** doubles inference cost, and someone must hold or host the twin.
- **Evidence:** a published rank-based audit compares an endpoint with a reference on natural queries using one call per prompt. A 2026 reference-comparison protocol, which uses designed probes rather than random prompts, reports flagging every substitution tested across 16 production endpoints without rejecting same-model controls.

Not every agent owner will hand over a prompt contract and tool configuration. The twin does not have to live with the verifier:

| Twin custody | Who sees the owner's configuration | Requirement | Assurance |
| --- | --- | --- | --- |
| Verifier-held | The verifier | Owner shares the composition package | Highest |
| Owner-hosted, attested | Nobody but the owner | The twin runs in a confidential VM whose measurement equals the certified composition; the verifier trusts it only through that attestation | High |
| Sealed escrow | Nobody; the package is encrypted to an enclave | A verifier-side enclave runs the twin; the verifier's operators cannot read it | High, with better availability |
| Model-only twin | Nobody | The verifier calls the public model itself with neutral prompts and compares only the model layer; other layers use the enrolled profile | Medium |
| No twin | Nobody | Options 1 and 3 only, against the profile enrolled at certification | Medium to low, by probe count |

An owner-hosted twin that is **not** attested proves nothing against its owner, who controls both sides of the comparison. It still helps against an outsider who has stolen a key.

The practical default is therefore: enroll a behavioral profile for every agent at certification, which needs no code from the owner, and offer the twin as an upgrade for owners who can share, attest or escrow.

### Option 3 — Learned behavioral embedding

Train an encoder that turns a batch of prompt-and-response pairs into a vector, as a face model turns an image into one. Enrollment averages the vectors from many random challenge sets. Verification embeds a fresh random set and checks similarity against a measured threshold. The pattern is learned from previous challenge sets; no future challenge repeats one.

- **Strength:** the closest analogue to face matching; no twin and no owner code at verification time.
- **Weakness:** the encoder must be trained and evaluated, and inherits the face factor's concerns about thresholds and drift.
- **Status:** the least proven of the three; treat as research until the evaluation harness shows usable error rates.

### Capturing the policy layer without a fixed test

Trait probes identify the model, not the prompt. For policy, scenarios are generated procedurally with dials such as severity, authority of the requester and reversibility of the action. The trait is where the agent's decision flips as the dials move. That decision boundary is the fingerprint of the prompt contract, and no single scenario needs to recur.

### Recommended combination

| Use | Mechanism |
| --- | --- |
| Always on, every challenge | Option 1 trait probes for the model layer, plus generated policy scenarios against the enrolled profile |
| Reference method, where a twin is available | Option 2, in whichever custody the owner accepts |
| Later, if evaluation supports it | Option 3 as a cheaper replacement for part of the profile comparison |

## How an agent authenticates

Preconditions: the agent holds a wallet of class `agent` with a declared composition and active grants; its model and harness identifiers are registered; a behavioral template is enrolled; the instance has a key.

1. **Request.** A relying party asks openMFA for a challenge, naming the agent wallet reference, audience, required assurance profile and, for an action, the operation digest.
2. **Challenge.** openMFA issues a nonce and the allowed method set for that profile, for example possession + composition evidence + behavior. A behavior-only or evidence-only set is never allowed.
3. **Possession.** The instance signs the challenge digest. openMFA resolves the binding and checks revocation and the composition record's grant state.
4. **Composition evidence.** The harness returns an attestation token, or a signed declaration, carrying the composition hash and the nonce. openMFA compares it with the declared hash and the registered component digests and records which kind of evidence it was.
5. **Behavior.** openMFA derives a probe script from a keyed hash of the challenge digest and delivers the probes one at a time through the agent's normal task interface. The agent answers within a time window and the instance signs the answers. openMFA scores them against the template, the twin, or both, under a signed agent policy that fixes the probe count and threshold.
6. **Decision.** Every method must pass for the same wallet reference and instance. Any failure refuses the whole challenge with a fixed refusal.
7. **Receipt.** openMFA issues a signed receipt of observed facts: methods, wallet reference and composition hash, evidence type per layer, policy version, instance reference, and the resulting ceiling. No scores, transcripts or prompts appear in it.
8. **Consumption.** The receipt is bound to the operation digest and consumed once. High-impact actions are signed individually by the instance key, so authentication covers the action and not only the session.
9. **Continuous checks.** In long sessions, probes are interleaved into the live task stream at unpredictable points, so the thing doing the work is the thing being probed. Drift refuses further receipts and raises a signal. A composition change revokes.

Proposed receipt facts (needs ratification, alongside the face plan's receipt v1):

```json
"verified_methods": [
  {"method": "agent-possession.v0", "binding_ref": "...", "binding_revision": 2,
   "instance_ref": "...", "key_custody": "hardware-bound"},
  {"method": "agent-composition.v0", "composition_hash": "sha256:...",
   "evidence": {"harness": "tee-attested", "model": "provider-declared",
                "configuration": "tee-attested"},
   "bound_to": "<possession binding_ref>"},
  {"method": "agent-behavior.v0", "policy_ref": "sha256:...",
   "reference": "profile", "layers": ["model", "policy", "tools"],
   "bound_to": "<possession binding_ref>"}
]
```

## Assurance ceilings

Profile names are placeholders. Each profile is ratified separately against measured results, as with the face profile.

| Profile | Methods | What a relying party may conclude |
| --- | --- | --- |
| Attributable | Possession only | A key bound to this agent signed. Nothing about what ran. |
| Declared | Possession + operator-declared composition | The operator asserts the certified composition is running. |
| Behaviorally checked | Declared + behavioral challenge against the profile | The presenter behaves like the certified agent, within measured error rates. |
| Attested | Possession + attested harness and configuration + behavioral challenge | The certified harness and configuration are running, and behavior matches. Model layer by provider declaration and behavioral check. |
| Fully attested | Attested + self-hosted model weights measured in the enclave, with in-band probes | Every layer is hardware-evidenced and behavior is checked continuously. |

## What each mechanism stops

| Threat | Possession | Declared composition | Attested runtime | Behavioral challenge | In-band probes |
| --- | --- | --- | --- | --- | --- |
| Outsider with a stolen key | Only by preventing the theft (hardware-bound key) | No | Yes | Yes, unless they also run the same build | Same |
| Operator swaps in a cheaper model | No | No | Self-hosted only | Yes | Yes |
| Operator edits prompt or tools without recertifying | No | No | Yes | Partly, through policy and tool layers | Partly |
| Provider silently updates a hosted model | No | No | No | Yes | Yes |
| Prompt-injection hijack of a certified agent | No | No | No | Partly, if it shifts policy behavior | Partly |
| Relay wrapper that forwards challenges to the real agent | No | No | Yes, when the action is signed inside the attested boundary | No | Partly |
| Mimic trained on the agent's outputs | No | No | Yes | Costly to defeat, not impossible | Same |
| Replay of an old session | Yes, by nonce | Yes | Yes | Yes | Yes |

No single column covers every row, which is the reason for requiring the methods together.

## Where the face analogy breaks

- **Hijack.** A certified agent can be turned by injected content while its composition stays valid. Identity is not intent. Per-action signing and pre-action authorization are the controls; authentication alone is not.
- **State.** Memory and context change behavior without changing the composition. openWallet already settles this for retrieval corpora with reference binding; session memory needs the same decision.
- **Copies.** A person is one body; an agent is many instances. Hence the instance key.
- **Test awareness.** An agent that can tell it is being probed can behave well only on probes. Probes must be indistinguishable from real work, which is another reason to interleave them.
- **Imitation.** Long black-box access lets an attacker train a mimic. It is the agent-side deepfake and belongs in the impostor set.
- **Benign variation.** Temperature, context length, quantization and provider-side changes shift behavior and cause false rejects. Thresholds are measured, never assumed.

## Evaluation

The face plan's harness and policy design carry over:

- A signed agent policy records the probe families, probe count, threshold, target false-match rate, measured rates with confidence intervals, and the template or twin reference. With no policy, the method refuses.
- The impostor set for measuring false matches: neighbouring model versions, the same model with an altered prompt contract, a quantized copy, the same build behind a relay, the certified build after a successful jailbreak, and a trained mimic.
- The genuine set for measuring false rejects: the certified build across temperature settings, context lengths, regions and time.
- Template updates are accepted only from sessions that passed attested composition evidence, so a drifting agent cannot retrain its own reference.
- Re-enrollment follows every re-issuance. The model-layer template is re-enrolled when a model identifier changes, for every agent that references it.

## Building on existing standards

| Need | Existing work | Status noted in sources |
| --- | --- | --- |
| Instance keys and short-lived workload credentials | SPIFFE / SPIRE | Stable community specification |
| Workload-to-workload proof of possession | IETF WIMSE | Working-group drafts in progress |
| Attestation evidence format and roles | IETF RATS, Entity Attestation Token | Published architecture and token format |
| Token issuance to applications | OAuth / OIDC broker, as already planned for openMFA | Established |

The gap these leave: as the OpenID Foundation's whitepaper on agent identity notes, SPIFFE-style attestation depends on knowing and controlling the infrastructure, while an agent identity has to be verifiable by a third party with no view into it. A 2026 survey of confidential computing for agents likewise finds no established end-to-end framework binding the hardware primitives together. A certified-composition credential, per-layer evidence, a behavioral liveness factor and an explicit assurance ceiling are the pieces openMFA and openWallet would add.

## On-chain anchoring of the certification record

The aim is a record that a third party can check without trusting the registry operator, and that nobody, the operator included, can backdate or quietly edit.

### Immutable history, not an immutable fingerprint

An agent's composition changes and revocation must be immediate, so a single immutable fingerprint is the wrong shape. What should be immutable is the history: an append-only sequence of events in which each change is a new entry. openWallet already treats a declared key's declaration as append-only, with retirement recorded as a state change, so this extends an existing pattern instead of adding a new one.

| Anchoring gives | Anchoring does not give |
| --- | --- |
| Proof that composition hash H was certified for an agent on a date, checkable by anyone holding the record | Proof of what is running now; composition evidence and the behavioral challenge still do that |
| A public, ordered trail when a model or harness is withdrawn and agents cascade | Storage of the records themselves; the chain holds only a commitment |
| Protection against rewriting by the registry operator | Faster or more authoritative revocation than the wallet's own state |

### Design rules

- **Events and digests only.** Event types: component registered, component withdrawn, agent issued, agent revoked, agent re-issued, behavioral template enrolled. Each entry carries digests and signatures: composition hash, model and harness identifiers, certifier signature, scope digest, template digest.
- **Never on the log or the chain:** prompt contracts, tool manifests, probe families, behavioral templates, transcripts, scores, drift signals or keys.
- **Salt small components.** A digest of a short parameter set or a small manifest can be found by brute force. Salt it, and keep the salt with the record.
- **Pseudonymous references.** A log entry names an agent by a digest of its wallet reference, so the log does not publish who was revoked to someone who does not already hold the reference.
- **The chain is the audit record, not the authority.** At exercise time the wallet's revocation state decides, and a verifier that cannot read current state fails closed. Chain confirmation is evidence after the fact.

### Structure: a transparency log with three anchors

Chosen direction, from the owner in the design conversation of 2026-12-09. It stays non-normative until an OpenSpec change records it.

1. **Log.** An append-only Merkle log of the events above, as used for certificate transparency. It issues inclusion proofs for single entries and consistency proofs between successive roots, which is what demonstrates that nothing was removed or reordered.
2. **Fast anchor on Kaspa.** The log root is written to Kaspa per event or in short batches.
3. **Daily commitment to Bitcoin through OpenTimestamps.** Once a day the log root is timestamped on Bitcoin at no cost, inside Kaspa's pruning window.
4. **Monthly checkpoint on Bitcoin.** Once a month the root of the whole log is committed to Bitcoin in a transaction the operator controls.
5. **Archival Kaspa node.** The operator keeps an archival node so the Kaspa anchors themselves stay retrievable.

A third party verifies a record by following: entry → inclusion proof → log root → Kaspa transaction payload (recent, or from the archival node) → daily log root (consistency proof) → OpenTimestamps proof to a Bitcoin block → monthly Bitcoin checkpoint.

### Using Kaspa

Facts as found on 2026-12-09:

| Property | Finding | Consequence |
| --- | --- | --- |
| Arbitrary data | Since the Crescendo hard fork (5 May 2025, KIP-14), ordinary transactions may carry a payload. The official integration guide exposes it as one field on a wallet send and puts the practical ceiling near 25 KB. | A root commitment needs roughly 50 bytes: a tag, a version, the log size and a 32-byte root. |
| Speed | 10 blocks per second; Kaspa's own site describes full confirmation in about 10 seconds. | A revocation becomes publicly provable within seconds, which suits the revoke-immediately rule. |
| Cost | Average fee reported below $0.001. | Anchoring per event is affordable; batching is an optimisation, not a necessity. |
| **Pruning** | An ordinary node discards block data older than roughly 30 hours unless it runs in archival mode. | The payload is not retrievable from ordinary nodes after about a day. See below. |
| Programmability | Toccata (30 June 2026) added native covenants, zero-knowledge verification opcodes and consensus-level tokens. There is no general-purpose virtual machine on layer 1; the vProgs track is still a prototype. | Plain payload anchoring needs none of this. Covenants are an optional later step. |
| Layer 2 | Igra, an EVM layer 2, launched a public mainnet on 19 March 2026. | A registry contract could live there, with layer-2 risk added. |

Pruning is the constraint that shapes the design:

- Keep an archival Kaspa node under deployment control. See "Archival Kaspa node" below.
- Store every anchor transaction, its accepting block reference and whatever inclusion evidence is available inside the log itself, so the proof does not depend on a third party's node or explorer.
- Proofs of inclusion that survive pruning have been proposed for Kaspa (chain-membership proofs, and an accepted-transactions archival node built on the sequencing commitment). Whether they are usable on mainnet was not confirmed.
- This is why a Bitcoin commitment inside the pruning window is required and not merely a precaution.

Illustrative payload, not a contract:

```
magic      4 bytes   "OMFA"
version    1 byte
log_id     8 bytes
tree_size  8 bytes
root       32 bytes  SHA-256 Merkle root of the log at tree_size
```

Later options on Kaspa, not needed for a first version:

- **Covenant-carried records.** Each agent's record becomes a chain of outputs in which the spending rule enforces that the next state extends the previous one, so append-only history is enforced by consensus. The tooling is new.
- **Registry contract on Igra.** The place for an ERC-8004-compatible registry if discoverability outside the ecosystem matters.

### Monthly checkpoint on Bitcoin

Once a month the current log root is committed to Bitcoin. Because the log already records every Kaspa anchor, one 32-byte hash covers the whole month and everything before it.

| Method | How | Cost | Note |
| --- | --- | --- | --- |
| Own transaction | A 32-byte root in an OP_RETURN output, which fits the long-standing 80-byte standard | An ordinary transaction fee, reported around $0.32 on average | A transaction the operator controls and can point to |
| OpenTimestamps | Public calendar servers aggregate submitted hashes into a Merkle tree and commit its root to Bitcoin; the client keeps a small proof file | Free | Confirmation takes about an hour; the trust root is Bitcoin consensus, not the calendar server |

The monthly checkpoint uses the operator's own transaction, as the reference of record. OpenTimestamps is used for the daily commitment described below, and may also be applied to the monthly root as a redundant proof.

This is a second anchor, not a data backup. Bitcoin proves that the log existed in that state and has not been rewritten since, even if Kaspa's data is unavailable. The log itself still has to be kept in several copies.

### Cadence and the pruning gap

A Kaspa anchor will not still be on ordinary Kaspa nodes at the monthly mark. With pruning at roughly 30 hours, each anchor leaves ordinary nodes about a day after it is written. Kaspa's history cannot be rewritten after that, but showing that a particular transaction was part of it then depends on an archival node or on evidence saved at the time.

So with a monthly checkpoint alone, every record spends up to about 29 days provable only through the operator's own archival nodes and saved copies. If those are lost in that window, the Kaspa anchors for the period cannot be shown to a third party, unless someone else's archival node happens to hold them.

| Option | Effect | Cost |
| --- | --- | --- |
| Monthly Bitcoin checkpoint only | Leaves the gap above; relies on archival nodes in separate custody | Lowest |
| Daily OpenTimestamps commitment plus the monthly own transaction | Every record is committed to Bitcoin before Kaspa prunes it, so nothing depends on Kaspa retention | The daily commitment is free |
| Daily own Bitcoin transaction | Same coverage, with transactions the operator controls | About 30 ordinary fees a month |

Chosen: the second option, together with an archival Kaspa node. The monthly own transaction remains the checkpoint of record, a daily OpenTimestamps commitment of the log root is added, and an archival node is kept. The daily interval sits inside the pruning window, so Kaspa serves as the fast public signal and Bitcoin as the durable proof for everything older than a day. The 30-hour figure is from a secondary source and depends on node configuration; confirm it against Kaspa's own documentation before fixing the interval.

### Daily OpenTimestamps commitment

What it is: OpenTimestamps is an open timestamping protocol. A client submits a hash to public calendar servers, which aggregate many submissions into a Merkle tree and commit the root in a Bitcoin transaction. The client keeps a proof file that links its hash to a Bitcoin block header. Once the proof is complete, verification needs only the proof and Bitcoin's block headers; no calendar server has to be trusted or even reachable.

Procedure:

1. At a fixed time each day, take the current log root and tree size and record a "daily root" entry in the log.
2. Submit the daily root to several independent public calendar servers, so one outage does not block the stamp.
3. Store the returned pending proof immediately, next to the daily root.
4. After the calendar's Bitcoin transaction confirms, usually within about an hour, upgrade the pending proof to a complete one that reaches a Bitcoin block header, and store that in the log's proof store.
5. Verify each completed proof against Bitcoin block headers from a source the operator controls, and record the result.
6. Alert when a daily root has no completed proof within the pruning window. The fallback is the operator's own Bitcoin transaction for that day.

Properties and limits:

- **Cost:** none for the public calendars. They are run by volunteers and third parties with no service guarantee, which is why several are used and why the fallback exists. Running a private calendar server is possible and would then cost ordinary Bitcoin fees.
- **Privacy:** only a hash leaves the operator. The calendars learn that something was timestamped, not what.
- **Precision:** a timestamp proves existence before a given Bitcoin block, so its resolution is that of Bitcoin blocks, not seconds. Second-level timing comes from the Kaspa anchor.
- **Durability:** the proof files are small and must be kept with the log in every copy. A lost proof file may not be recoverable, since the public calendars give no retention guarantee.
- **Coverage:** one daily stamp covers every log entry up to that tree size, including that day's Kaspa anchor records.

### Archival Kaspa node

Purpose: keep the anchor transactions themselves retrievable from the Kaspa network's data after ordinary nodes have pruned them, so a third party can be shown the original payload on Kaspa and not only its Bitcoin commitment.

Requirements:

- Run the node in archival mode, under deployment control, from before the first anchor is written.
- Keep it online continuously and monitor it. An older issue in the Kaspa node software reports that an archival node left offline longer than the pruning period re-synced from a pruning proof and deleted its history. Whether current releases still behave this way was not checked, so treat any long outage as possible data loss and compare the node's holdings against the log afterwards.
- Plan for growth. Archival storage grows with time, usage and block rate, and has no upper bound.
- A second archival node in separate custody removes the single point of failure and is recommended once anchoring is in production.
- The node is not the only copy. Every anchor transaction is also stored in the log, and from one day old it is covered by a Bitcoin commitment. The archival node adds the ability to serve the transaction from Kaspa's own data.
- A lighter alternative, if full archival storage becomes a burden, is a small archiver that records only the operator's anchor transactions and their acceptance data as they are confirmed, in the manner of the accepted-transactions archival node described in KIP-15.

### ERC-8004 as an interoperability mirror

ERC-8004 ("Trustless Agents") is an Ethereum standard with three on-chain registries: identity, reputation and validation. The identity entry is an ERC-721 handle resolving to the agent's registration file, and a certification would be recorded as a validation entry. As found: the specification is still a draft, it has been live on Ethereum mainnet since early 2026, and its validation registry is under revision.

One reported measurement from that ecosystem: about 15,000 of roughly 165,000 registered agents were dead or uncallable by April 2026. Registration by itself carries no assurance; the value is in who signed the certification.

Recommendation: the transparency log with Kaspa and Bitcoin anchors is the default. Mirror to ERC-8004 only for agents that must be discoverable outside the ecosystem.

### Operations

- The anchoring keys and the fee balances in KAS and BTC are deployment custody, like signer keys.
- Kaspa is a much smaller network than Bitcoin, which is a further reason for the daily and monthly Bitcoin commitments.
- Daily and monthly jobs, the archival node and the proof store are monitored; a missing daily proof or a node outage raises an alert before the pruning window closes.
- A missed anchor does not block issuance or revocation; it is recorded and retried, and the gap is visible in the log.
- A relying party needs a small verifier tool that walks the proof path above. Without it, the anchors are not usable by third parties.

## Glossary

| Term | Meaning here |
| --- | --- |
| Agent | A composition of model, harness, prompt contract, tool manifest, policy, parameters and corpus binding that acts under a wallet |
| Model | Exact weights, or an exact hosted model version |
| Harness | The runtime that loads the model, applies the prompt contract, enforces tools and policy, and holds keys |
| Instance | One running copy of an agent |
| Composition | The declared set of components that constitutes an agent's identity, with its hash |
| Component set | The list of components the composition hash covers, each bound by content or by reference |
| Owner / operator | The party that builds and runs the agent |
| Certifier | The party that evaluates an agent and signs a certification record |
| Issuer | The party that declares the agent holder in openWallet and issues grants |
| Verifier | openMFA, checking evidence at exercise |
| Relying party | The application or broker that asks for and consumes a receipt |
| Standing | Whether a holder is currently entitled to hold and exercise grants |
| Grant | Attenuated authority issued to a holder; the only thing that carries authority |
| Receipt | openMFA's signed statement of observed facts for one challenge |
| Composition evidence | Proof, attested or declared, that the running thing matches the declared composition |
| Attestation | A hardware-signed measurement of the software that is running |
| Behavioral template | Stored response distributions from the certified agent, used as the reference for liveness |
| Probe | One challenge prompt; here usually one with no correct answer |
| Golden twin | A reference copy of the certified build that answers the same probes |
| Transparency log | An append-only Merkle log of events that issues inclusion and consistency proofs |
| Anchor | A log root written to a public ledger |
| Inclusion proof | Shows one entry is in the log at a given root |
| Consistency proof | Shows a later root extends an earlier one with nothing removed or reordered |
| Standing output | An unspent Kaspa output representing active standing; spent means revoked |
| Pruning | Kaspa nodes discarding old block data |
| OpenTimestamps | A protocol for committing a hash to Bitcoin through public calendar servers |
| Union rule | Revoked if either the operator's state or the ledger says so |

## Open decisions

- Add a harness component to openWallet's composition component set, and decide its binding mode. Owned by the openWallet agent profile, not by this repository.
- Who operates the model and harness registries, and what certification evidence each entry carries.
- Whether session memory is bound by reference like a retrieval corpus.
- Probe-family custody, rotation and the cost budget per challenge.
- Which twin custodies openMFA supports first.
- What evidence a hosted-model provider can supply beyond a version name, such as signed response metadata.
- How a behavioral drift signal is escalated to a human without becoming an automatic revocation.
- Whether instances receive SPIFFE identities or wallet-native session keys.
- Who admits certifiers to the registry, and whether self-declared and operator-tested levels are accepted by any shipped profile.
- The maximum validity period of a certification, per level.
- Which document governs evaluation suites, and who owns it.
- Which repository owns the transparency log and its anchors: openWallet, openMFA, or a separate service.
- Anchor cadence on Kaspa (per event or batched).
- Who operates the archival Kaspa node, where a second one is held, and whether a lighter anchor-only archiver replaces full archival storage later.
- Which public OpenTimestamps calendars to use, and whether to run a private calendar.
- Whether log entries are pseudonymous by default, and who may resolve them.
- Whether to adopt an existing transparency-log standard for the log format and receipts.

## Limits of this note

- The research results cited were read from abstracts and search excerpts, not full papers, and none has been reproduced.
- No prototype exists. Probe counts, costs and error rates are unknown until the harness measures them.
- The openWallet contract and specification were read at the default branches of `opensoft/openWallet-code` (`dc08004`) and `opensoft/openWallet-spec` (`f32c695`); other branches were not checked.
- The statement that the component set lacks a harness component is from the schema's component enum at that commit.
- Kaspa and Bitcoin facts come from documentation and secondary articles found by search on 2026-12-09. Nothing was tested against either network. Fees, retention periods and feature status change and must be re-checked before design.
- The status of pruning-resistant inclusion proofs on Kaspa mainnet, and the retention policies of public Kaspa explorers and APIs, were not established.
- The Kaspa fee and Bitcoin fee figures are averages from one comparison page.
- OpenTimestamps procedure details (pending and upgraded proofs, calendar behaviour, time to confirmation) are from its documentation and secondary descriptions and were not exercised.
- Archival-node behaviour after a long outage is from a 2021 issue against the earlier Go node; the current Rust node was not checked.
- Legal and regulatory treatment of holding KAS and BTC for fees, and of publishing certification events, was not examined.

## Sources

openWallet artifacts read directly:

- Agent composition contract: <https://github.com/opensoft/openWallet-code/blob/main/contracts/openxwallet-agent-profile/openxwallet-agent-composition.schema.yaml>
- Agent profile specification: <https://github.com/opensoft/openWallet-spec/blob/main/openspec/specs/openxwallet-agent-profile/spec.md>
- Composition drift cascade proposal: <https://github.com/opensoft/openWallet-spec/blob/main/openspec/changes/add-composition-drift-cascade/proposal.md>

Web sources:

- MeterPrint, black-box LLM version identification: <https://arxiv.org/abs/2612.06667>
- KBF, knowledge-boundary fingerprinting and API auditing: <https://arxiv.org/abs/2605.29524>
- FLIPS, instance fingerprinting via pseudo-random sequences: <https://arxiv.org/abs/2606.03330>
- Verifying model identity in coding agents through behavioral fingerprinting: <https://arxiv.org/abs/2609.28559>
- Auditing black-box LLM APIs with a rank-based uniformity test: <https://arxiv.org/abs/2506.06975>
- Auditing model substitution in LLM APIs (TEE appendix): <https://arxiv.org/abs/2504.04715>
- Behavioral fingerprinting with random-number biases (article): <https://www.remio.ai/post/tomas-bruckners-llm-behavioral-fingerprinting-can-catch-api-model-swaps-with-ran>
- Confidential computing for agentic AI, survey: <https://arxiv.org/abs/2605.03213>
- OpenPcc, confidential LLM serving on commodity TEEs: <https://arxiv.org/abs/2606.11145>
- AgenTEE, confidential agent execution: <https://arxiv.org/abs/2604.18231>
- OpenID Foundation, identity management for agentic AI: <https://arxiv.org/abs/2510.25819>
- Authorization architectures for tool-using AI agents (standards status table): <https://arxiv.org/abs/2609.15906>
- Agent Authenticator, hardware-bound authentication for AI agents: <https://arxiv.org/abs/2611.19536>

On-chain anchoring:

- Kaspa KIP-14, Crescendo hard fork and transaction payloads: <https://github.com/kaspanet/kips/blob/master/kip-0014.md>
- Kaspa integration guide, transaction payload: <https://docs.kaspa.org/integrate/transaction-payload>
- Kaspa integration guide, reading accepted transactions: <https://docs.kaspa.org/integrate/accepted-transactions>
- Kaspa KIP-15, sequencing commitment and accepted-transactions archival node: <https://github.com/kaspanet/kips/blob/master/kip-0015.md>
- Kaspa pruning and archival mode (glossary): <https://www.kaspalytics.com/learn/glossary>
- Kaspa confirmation time: <https://www.kaspa.org>
- Kaspa Toccata hard fork and programmability status: <https://www.disruptionbanking.com/2026/07/25/kaspa-vs-quai-in-2026-too-early-to-call-despite-kaspas-head-start/>, <https://kaspaexplained.com/status>
- Igra mainnet date: <https://coinstats.app/ai/a/fundamental-analysis-kaspa>
- Bitcoin and Kaspa average fees: <https://www.spark.money/tools/bitcoin-vs-kaspa>
- Bitcoin as a timestamp server, OP_RETURN limits: <https://www.spark.money/tools/bitcoin-timestamp-server-explained>
- OpenTimestamps: <https://en.wikipedia.org/wiki/OpenTimestamps>, <https://petertodd.org/2016/opentimestamps-announcement>, <https://petertodd.org/2025/opentimestamps-and-knots-ocean>
- OpenTimestamps calendar server software: <https://github.com/conscott/opentimestamps-server>
- Kaspa archival node behaviour after an outage (2021 issue): <https://github.com/kaspanet/kaspad/issues/1959>
- Bitcoin-anchored temporal proof for transparency logs (individual IETF draft): <https://datatracker.ietf.org/doc/html/draft-fassbender-scitt-time-anchor-07>
- ERC-8004 specification: <https://eips.ethereum.org/EIPS/eip-8004>
- ERC-8004 empirical study: <https://arxiv.org/abs/2606.26028>
- ERC-8004 registry status and agent liveness figure: <https://github.com/sudeepb02/awesome-erc8004>, <https://coinpaprika.com/zh/education/erc-8004-explained-trust-standard-for-blockchain-ai-agents/>

## Relationships

[Verifier boundary](wallet-mfa-verifier-boundary.md) supplies the custody rule that a freely invocable credential shares its context's compromise boundary. [Service records](wallet-mfa-service-records.md) defines the challenge, receipt and revocation semantics these methods must obey. [Face-factor review](openmfa-face-verification-factor.md) and [implementation plan](openmfa-face-factor-implementation-plan.md) define the multi-method challenge, signed policy and evaluation harness this design reuses. [Overview](wallet-mfa-overview.md) maps the product. [Agent authentication implementation plan](openmfa-agent-authentication-plan.md) phases the governed changes. How outside verifiers use the anchored log, and the staged Kaspa profile for openWallet, are in openWallet's distributed verification note, currently on a working branch: <https://github.com/opensoft/openWallet-spec/blob/claude/kaspa-distributed-verification/ideation/brainstorm/wallet-kaspa-distributed-verification.md>. Implementing any part requires an OpenSpec proposal and a Speckit feature, and the harness component requires a change in openWallet's agent profile.
