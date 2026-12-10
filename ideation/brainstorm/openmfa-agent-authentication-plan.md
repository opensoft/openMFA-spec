# openMFA Agent Authentication — Implementation Plan — Brainstorm

Status: brainstorm
Kind: plan
Summary: Sequence the governed changes that would implement agent authentication: certifier governance, behavioral evaluation, composition evidence, behavioral liveness, attested runtimes, the anchored certification log and the first ratified agent profile.
Topics: openmfa, openwallet, agent-authentication, implementation-plan, conformance, evaluation
Repository context: opensoft/openMFA-spec, opensoft/openMFA-code, opensoft/openWallet-spec, opensoft/openWallet-code
Captured: 2026-12-09

## Possible feats

- Land governance and the evaluation harness first, so every later claim is measured.
- Reuse the multi-method challenge and signed-policy machinery planned for the face factor.
- Publish the format specification and conformance vectors as deliverables, so outside parties can verify independently.

This plan phases [the agent authentication design](openmfa-agent-authentication.md). It is non-normative: each phase becomes an OpenSpec change and a Speckit feature in the owning repository before any code lands. Phase names and numbers are provisional.

## Starting point

| Current fact | Consequence |
| --- | --- |
| `openmfa_runtime` accepts one method, `wallet-ed25519-possession.v0`, at assurance "possession" | Agent possession can reuse the existing method. Composition and behavior need the multi-method challenge the face plan already proposes. |
| One `FactorVerifier` per service, one `VerifiedFactor` per verification | Agent methods need the same composite verifier as the face factor. Build it once. |
| Receipt `verified_methods` carries no per-method facts | Agent evidence types and ceilings need receipt v1, which is a contract change requiring owner ratification. |
| openWallet's agent profile declares composition and revokes on change | The fingerprint exists. openMFA verifies it; it does not define it. |
| openWallet's composition component set has no harness component | An upstream proposal in openWallet is needed, or the harness is carried inside an existing component until then. |
| openWallet's drift cascade is ratified but its realization surface is declared, not built | Composition evidence in openMFA depends on that realization for end-to-end revocation. |
| No evaluation suite, probe families or behavioral templates exist | Nothing statistical can be ratified until the harness exists. |

## Principles carried into every phase

- **Default deny.** With nothing configured, every agent method refuses.
- **No method alone.** Composition evidence and behavior are valid only in a challenge that also verifies possession for the same wallet reference.
- **Measured, not quoted.** Thresholds come from a signed policy produced by the harness. No default threshold ships.
- **Observed facts, not verdicts.** Receipts report methods, evidence types and policy versions. They do not assert "safe" or "genuine".
- **No score revokes.** A behavioral mismatch refuses a challenge and raises a signal. Revocation stays with openWallet's composition rule.
- **Nothing private in public artefacts.** Probe families, templates, prompts and keys stay in deployment custody. Public tests use synthetic agents.
- **Offline gates.** No repository gate reads a ledger, a model provider or a network service. Recorded fixtures only.

## Phased delivery

| Phase | Change (provisional) | Owner | Delivers | Gate to next phase |
| --- | --- | --- | --- | --- |
| 0 | `add-agent-authentication-governance` | openMFA-spec | Certifier roles and registry, certification record format, level names, assurance profile names, threat model, dependency licence review, list of legal questions | Owner sign-off on the certifier model and record format |
| 0b | `add-harness-component` | openWallet-spec | Proposal to add a harness component to the composition component set, with its binding mode | Ratified, or explicitly deferred with the interim carrier named |
| 1 | `add-agent-behavior-evaluation-harness` | openMFA-code | Probe-family interface and generators, agent policy format and signing tool, synthetic agents as fixtures, impostor and genuine sets, error-rate statistics | Harness reproduces a fixed threshold on synthetic agents; policy signing works |
| 2 | `add-multi-method-challenge` | openMFA | Method sets per assurance profile, composite verifier, receipt v1 per-method facts. **Shared with the face plan's phase 2; built once.** | Owner ratification of receipt v1; existing possession tests still pass |
| 3 | `add-agent-possession-and-instance-keys` | openMFA, openWallet | Agent holders on the existing possession method; instance key issuance, custody facts and revocation of one instance | A revoked instance is refused; a key outside harness custody is reported with a lower custody ceiling |
| 4 | `add-agent-composition-evidence` | openMFA | Per-challenge operator-declared evidence bound to the nonce; comparison with the declared hash; model and harness registry lookup; evidence type in the receipt | A mismatched hash refuses and reports a composition change; a withdrawn component refuses |
| 5 | `add-agent-behavioral-liveness` | openMFA | Template enrollment at certification, nonce-derived probe scripts, trait and policy-boundary probes, scoring against the template, drift signal | Impostor fixtures refused at the target false-match rate; a mismatch never changes grant state |
| 6 | `add-attested-agent-runtime` | openMFA | Attestation evidence verifier for confidential-VM runtimes, per-layer evidence ceilings | Wrong-nonce and wrong-measurement evidence refused |
| 7 | `add-event-log-and-anchors` | openWallet (decided 2026-12-09), with openMFA as consumer | Event log, Kaspa payload anchor, daily OpenTimestamps commitment, monthly Bitcoin checkpoint, archival-node runbook, verifier library and tool, **format specification and conformance vectors** | A party outside the team verifies recorded entries from the specification and vectors alone; a pruning drill passes |
| 8 | `add-golden-twin-reference` | openMFA | Optional twin comparison, in the custodies chosen | Twin and profile agree on fixtures; an unattested owner-hosted twin is reported as such |
| 9 | `add-kaspa-standing-outputs` | openWallet | Pilot of standing outputs for agent holders only | Revocation visible from an ordinary node; union rule tests pass |
| 10 | `ratify-agent-profile` | openMFA, openWallet | The first agent assurance profile, enabled against a real evaluation report | Owner ratification against measured error rates |

Order and parallelism:

- Phases 0, 0b and 1 run in parallel.
- Phase 2 is shared with the face plan and gates phases 4 and 5.
- Phases 3 → 4 → 5 are sequential.
- Phase 6 and phase 7 are independent of each other and can start after phase 4.
- Phase 8 follows phase 5. Phase 9 follows phase 7.
- No assurance profile enables an agent method before phase 10.

The smallest useful increment is phases 0 through 4: an agent that proves possession and declares its composition per challenge, with a receipt that says so plainly. Everything after that raises the ceiling.

## Deliverables that are not code

| Deliverable | Phase | Why it is a deliverable |
| --- | --- | --- |
| Certification record format and level definitions | 0 | Certifiers and relying parties must agree on it before anything is signed |
| Threat model | 0 | Each later gate is a test of a named threat |
| Agent policy format | 1 | The signed object every behavioral decision depends on |
| Impostor and genuine set definitions | 1 | Error rates mean nothing without them |
| Receipt v1 | 2 | A contract change with consumers |
| Format specification for log entries, payloads and proofs | 7 | Independent verification is impossible without it |
| Conformance vectors | 7 | The test that a second implementation is correct |
| Runbooks: anchoring, archival node, incidents, succession | 7 | Operations are part of the security argument |
| Evaluation report for the first profile | 10 | The evidence the ratification rests on |

## Target component layout (code leg, illustrative)

```
openmfa_runtime/
  core.py                  # phase 2: method sets, composite verification, receipt v1 facts
  composite.py             # CompositeVerifier (shared with the face factor)
  agent/                   # optional extra: openmfa-runtime[agent]
    registry.py            # model and harness registry lookups
    composition.py         # declared and attested evidence against the declared hash
    attestation.py         # phase 6: attestation evidence verification
    policy.py              # AgentPolicy load, signature and digest checks
    probes.py              # probe-family interface, nonce-derived scripts
    template.py            # behavioral template format and comparison
    liveness.py            # scoring, drift signal (never touches grant state)
    twin.py                # phase 8: optional reference comparison
    agent_factor.py        # FactorVerifier implementations for the agent methods
qualification/agent/
  evaluate.py  fixtures/ (synthetic agents only)  impostor_sets.md
```

The log, anchors and verifier tool of phase 7 belong to openWallet's code leg.

## Risks this plan accepts

- **Hosted models cannot be attested by the operator.** Contained by per-layer evidence ceilings and the behavioral check, not solved.
- **Relay.** A wrapper can forward challenges to the real agent. Contained by per-action signing inside the attested boundary and by interleaved probes, not eliminated.
- **Behavioral methods are unproven at this use.** Phase 1 may show error rates too high to ratify a profile that depends on them. The fallback is profiles that stop at composition evidence.
- **Evaluation suites are undefined.** What "safe and competent" means per scope is outside this plan and gates phase 10.
- **Cross-repository dependency.** Phases 0b, 7 and 9 are owned by openWallet. Slippage there delays the distributed parts, not the core verifier.
- **Young ledger features.** Phase 9 depends on features that are months old. Phase 7 does not.

## Open decisions

- Whether a second, independent verifier implementation is required at the phase 7 gate.
- Which confidential-computing platforms phase 6 supports first.
- Whether phase 8 is built at all before a relying party asks for it.
- The target false-match and false-reject rates for the first profile.

## Relationships

[Agent authentication design](openmfa-agent-authentication.md) defines what these phases build. [Face factor implementation plan](openmfa-face-factor-implementation-plan.md) owns the shared multi-method challenge, signed policy pattern and evaluation-harness approach. [Service records](wallet-mfa-service-records.md) and [verifier boundary](wallet-mfa-verifier-boundary.md) constrain every phase. The event log and anchors, the ledger profile, its threat model and its operations are in openWallet's notes, currently on a working branch: <https://github.com/opensoft/openWallet-spec/blob/claude/kaspa-distributed-verification/ideation/brainstorm/wallet-event-log-and-anchors.md>, <https://github.com/opensoft/openWallet-spec/blob/claude/kaspa-distributed-verification/ideation/brainstorm/wallet-kaspa-distributed-verification.md> and <https://github.com/opensoft/openWallet-spec/blob/claude/kaspa-distributed-verification/ideation/brainstorm/wallet-kaspa-operations-and-risk.md>.
