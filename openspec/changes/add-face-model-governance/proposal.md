---
Status: draft proposal; not approved, not commissioned, not ratified
code_surface: Spec-leg only. A draft face model manifest schema, governance documents and spec-leg tests. No runtime code and no model weights.
target_release: unallocated; no product version or release tag is reserved here.
---

# add-face-model-governance

## Why

openMFA is evaluating an optional face inherence factor. The design packet records the case:

- [Review](../../../ideation/brainstorm/openmfa-face-verification-factor.md)
- [Implementation plan](../../../ideation/brainstorm/openmfa-face-factor-implementation-plan.md), Phase 0
- [Model and scope recommendation](../../../ideation/brainstorm/openmfa-face-factor-recommendation.md)

The highest-risk questions are not code. Which model weights can a deployment lawfully run? When is server-side face worth having at all? Which data must be collected, under what consent? Which words may the product use about its accuracy?

The published AdaFace weights are now licensed for non-commercial research only. No open presentation-attack detection (PAD) model is good enough to ratify. Answering these first prevents later phases from building on a model or claim that cannot ship.

## What Changes

- **Scope decision.** Record the face factor as optional step-up evidence, always inside a challenge that also verifies a current possession binding. It is never standalone, never in browser-only flows without possession, and never Day-0 proofing; a certified vendor remains there.
- **Device user-verification question.** Record whether the wallet possession factor can carry evidence of local user verification, and of which modality. Only evidence that a device biometric gated the key counts as inherence; that would satisfy possession plus inherence with no server-side biometric data. A device PIN or passcode is knowledge, not inherence. Unevidenced modality is not inherence. The answer decides which profiles need server-side face at all.
- **Model path decision.** Name the paths in order, each run behind one model interface:
  1. AuraFace v1 (Apache-2.0 weights) with the YuNet detector (MIT) as the open reference path.
  2. A commercial AdaFace licence from MSU Technologies as the fallback.
  3. A vendor model as the last resort.
- **PAD model decision.** MiniFASNet is a harness baseline only. Deployment PAD is trained on the deployment's own consented captures and attack samples.
- **Model manifest schema** (draft, spec-leg `contracts/`). Every model a deployment loads is described by digest, licence, provenance, training-data statement and commercial-use permission. openMFA ships no weights.
- **Licence review record.** The checked licence for each candidate model and detector, with source commit or URL and date.
- **Data collection protocol.** Consented bona fide and attack capture on real devices: attack species list, minimum attempts, consent text requirements, retention and deletion. Collection starts in parallel with Phase 1.
- **Privacy templates.** A DPIA template and a biometric notice and consent template (GDPR Art. 9, BIPA-style statutes). Deployment-specific legal text stays in deployment custody.
- **Cost model.** Licence, CPU inference hosting, evaluation runs, data collection, red-team sessions and re-evaluation per model or policy change.
- **Terminology rules.** Error rates only (FMR, FNMR, APCER, BPCER, IAPAR). No "confidence" figures. ISO/IEC 30107-3 is a test method; laboratory levels belong to the named programme. Self-evaluation is never called certification. No comparison with commercial services without a cited source.
- **Ratification bar (recorded for Phase 7).** NIST SP 800-63B-4 section 3.2.3 as the minimum:
  - FMR at most 1 in 10,000 for every demographic group at a fixed threshold;
  - FNMR below 5%;
  - IAPAR below 0.07 in deployment testing.

## Capabilities

### New Capabilities
- `face-model-governance`: scope, model admission, licence evidence, data collection, privacy and terminology rules a face factor must satisfy before any face code or profile lands.

### Modified Capabilities
None. The possession-only challenge and receipt profiles are unchanged. No assurance profile gains a face method here.

## Impact

This change is draft governance. It enables no runtime behaviour and grants no assurance.

Later phases depend on its decisions:
- the evaluation harness (Phase 1) consumes the manifest schema and terminology rules;
- multi-method challenges (Phase 2) depend on the scope decision;
- enrollment and template custody (Phase 3) depend on the privacy templates;
- the face profile ratification (Phase 7) uses the ratification bar.

The device user-verification answer needs openWallet contract evidence and may lead to an openWallet-spec proposal. That is out of scope here.

A Speckit feature is created only after owner approval of this proposal.
