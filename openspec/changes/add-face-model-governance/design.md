# Draft design

Status: draft; not approved

## Context

The current core issues possession-only receipts and refuses higher assurance. A face factor would be the first non-possession method and the first biometric data openMFA handles. Licence, privacy and claim risks therefore precede code.

Evidence for each decision is in the [recommendation note](../../../ideation/brainstorm/openmfa-face-factor-recommendation.md). Licences and prices there were observed on 2026-12-09 and are re-checked by this change's licence review.

## Goals / Non-Goals

**Goals:**
- A recorded scope decision.
- A named model path with fallbacks.
- A machine-checkable model manifest.
- A licence review.
- A data collection protocol.
- Privacy templates.
- A cost model.
- Terminology rules that later phases are tested against.

**Non-Goals:**
- Inference code, enrollment, capture or templates.
- Any change to the challenge or receipt wire profile.
- Shipping, mirroring or recommending downloads of model weights.
- Collecting data. This change defines the protocol; collection is a deployment activity under its own consent.

## Decisions

### D1. Scope

The face method is valid only in a challenge that also verifies a current possession binding for the same subject. It is optional step-up evidence for:
- high-value operations;
- re-binding a new device to the proofed person.

It is not offered:
- standalone;
- for browser-only flows without possession;
- for Day-0 identity proofing.

Proofing uses a certified vendor whose result is referenced, not re-performed.

### D2. Device user verification first

Before any profile requires server-side face, the governance record states whether the possession factor can evidence local user verification, and the verification modality. Modalities are classified separately:

| Evidence | Classification |
| --- | --- |
| Device biometric gated the key (modality evidenced) | Possession + inherence |
| Device PIN or passcode gated the key | Possession + knowledge; not inherence |
| User verification asserted, modality not evidenced | Not inherence |

Only evidenced biometric local verification may stand in for server-side face in a profile that requires inherence. PIN-backed verification may satisfy a profile that requires any second factor, but never one that requires inherence. The answer is recorded as `unknown` until openWallet contract evidence is cited. It must not be assumed.

### D3. Model path

| Order | Comparison | Detector | Condition |
| --- | --- | --- | --- |
| 1 | AuraFace v1 (Apache-2.0) | YuNet (MIT) | Reference path |
| 2 | AdaFace R100, commercial licence from MSU Technologies | YuNet | Used if path 1 misses the ratification bar on deployment data |
| 3 | Vendor model behind the same interface | Vendor or YuNet | Last resort; reintroduces licence cost |

Rejected:
- SeetaFace6: no commits since 2021, undisclosed training data, proprietary model format, so it cannot fill the manifest provenance fields.
- SFace: too small for a 1e-4 FMR target.
- InsightFace packs: non-commercial weights.

The InsightFace detector reportedly bundled with AuraFace must not be used. YuNet replaces it.

### D4. PAD path

No open PAD model is admitted for an assurance profile. MiniFASNet and similar models may be loaded only with `use: evaluation-baseline`.

Deployment PAD is trained on the deployment's own consented data, either:
- by retraining MiniFASNet with its Apache-2.0 training code; or
- with a small head on a permissively licensed backbone such as DINOv2 (Apache-2.0).

CLIP-based heads need a separate licence review because the model card scopes out deployed use.

### D5. Model manifest

A draft JSON Schema at `contracts/face-model-manifest.v0.schema.json` (spec leg). Fields:

| Field | Rule |
| --- | --- |
| `profile` | `openmfa.face-model-manifest.v0` |
| `model_id` | Reference token |
| `role` | `detector` / `comparison` / `pad` / `landmark` / `deepfake-detector` |
| `artifact_sha256` | `sha256:` + 64 hex |
| `format` | `onnx` only in v0 |
| `licence_id` | SPDX identifier or `LicenseRef-*` |
| `licence_ref` | URL or deployment-custody reference |
| `licence_checked_on` | Date |
| `commercial_use` | Boolean |
| `provenance` | Source URL and commit or release |
| `training_data_statement` | Required non-empty text; "undisclosed" is a valid, explicit value |
| `use` | `evaluation-baseline` / `deployment` |

`use: deployment` requires `commercial_use: true`. No field carries weights, credentials or deployment identifiers. Later phases refuse to load a model without a valid manifest whose digest matches the artifact.

### D6. Data collection protocol

`docs/face/data-collection-protocol.md` defines:
- capture devices and channels;
- bona fide sessions per subject;
- the v1 attack species list:
  1. printed photo;
  2. matte high-DPI print;
  3. phone replay;
  4. OLED or 4K tablet replay;
  5. paper mask;
  6. virtual-camera injection of a recording;
  7. real-time face swap on a virtual camera;
- minimum attempts per species;
- demographic self-identification as optional and separately consented;
- consent and withdrawal;
- retention limits;
- deletion verification.

Raw captures stay in deployment custody. Public fixtures are synthetic only.

### D7. Privacy templates

The templates are at `docs/face/dpia-template.md` and `docs/face/biometric-notice-template.md`. They cover:
- lawful basis and explicit consent;
- purpose limitation;
- the retention schedule;
- the no-raw-capture default;
- template encryption under deployment custody;
- crypto-shred deletion;
- partial invertibility of embeddings;
- the demographic differential evaluation.

They are templates, not legal advice. Deployment text lives in deployment custody.

### D8. Terminology lint

A spec-leg test scans `docs/face/`, the face change packets and face contracts for forbidden claim patterns:
- percent confidence;
- certified or "Level 1/2" outside a named programme context;
- "rivals" or "matches" a named commercial service.

The brainstorm folder is non-normative and excluded.

### D9. Ratification bar

Recorded for Phase 7 as the minimum, per SP 800-63B-4 section 3.2.3:
- FMR ≤ 1e-4 for every demographic group at a fixed threshold;
- FNMR < 5%;
- IAPAR < 0.07.

The Phase 1 harness reports exactly these quantities.

## Risks / Trade-offs

- **AuraFace accuracy and data provenance.** It is about 4 points behind AdaFace on pose (CFP-FP) and its training data is undisclosed. Mitigations: the manifest records "undisclosed"; Phase 1 measures it on deployment data; the fallback is the licensed AdaFace path.
- **PAD has no open shortcut.** Deployment PAD depends on data collection. Starting collection now keeps it off the critical path.
- **Licence drift.** Licences changed once (AdaFace). The review records the date and source commit, and is repeated at Phase 7.
- **Device user verification may make server-side face unnecessary.** That is an acceptable outcome. It removes biometric custody from openMFA for those profiles.

## Work breakdown (seed for the Speckit feature)

1. Re-check every candidate licence against primary sources; write `docs/face/licence-review.md`.
2. Write `contracts/face-model-manifest.v0.schema.json` with valid and invalid examples; add schema tests.
3. Write `docs/face/scope-decision.md`, covering D1, D2 and D9, with the device user-verification question marked `unknown` and the evidence needed.
4. Write the data collection protocol, DPIA and notice templates.
5. Write `docs/face/cost-model.md`.
6. Add the terminology lint test.
7. Owner review; record approval or ratification under `review/`.

## Migration Plan

Additive documents and a draft schema only. Nothing to migrate or roll back in the runtime.
