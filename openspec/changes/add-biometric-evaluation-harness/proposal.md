---
Status: draft proposal; not approved, not commissioned, not ratified
code_surface: Code-leg offline qualification tooling under qualification/biometric/ and an optional `biometric` extra; spec-leg draft face policy and evaluation report schemas. No change to the challenge service, receipts or any assurance profile.
target_release: unallocated; no product version or release tag is reserved here.
---

# add-biometric-evaluation-harness

## Why

The [face-factor review](../../../ideation/brainstorm/openmfa-face-verification-factor.md) found that every accuracy claim in the source proposal was either a benchmark figure or unsourced. Two examples are "99%+ confidence" and "cosine 0.45–0.50". Before any face code verifies a person, openMFA needs a reproducible way to turn deployment data into a fixed threshold with measured error rates, and to bind that threshold to exact models.

This is Phase 1 of the [implementation plan](../../../ideation/brainstorm/openmfa-face-factor-implementation-plan.md). It depends on the model manifest and terminology rules drafted in `add-face-model-governance`.

## What Changes

- **Offline evaluation harness** (`qualification/biometric/evaluate.py`, code leg). It reads a labelled score manifest of genuine and impostor comparisons tagged with capture channel and optional demographic strata.
  - It selects the threshold at which the exact (Clopper-Pearson) upper 95% bound of FMR is at most the target FMR.
  - It reports FMR and FNMR with intervals, per channel and per stratum, and the max/min ratios across strata, computed on per-stratum upper bounds so they are always defined.
  - It reports `insufficient` where sample counts cannot support the target. The rule of three gives at least 3 / target impostor comparisons at zero observed errors.
- **PAD evaluation** in the same harness. It computes APCER per attack species, the worst-case species APCER, and BPCER with intervals, under the protocol from Phase 0. IAPAR needs linked authentication outcomes. Phase 1 records it as `not-measured`; the end-to-end runner (after Phase 2) measures it.
- **Scoring step** (`qualification/biometric/score.py`, optional `openmfa-runtime[biometric]` extra). It turns a capture manifest into a score manifest through a `ModelBackend` interface, with an ONNX Runtime backend. Models are admitted only by a valid model manifest whose digest matches the artifact. The harness itself needs no ML dependency.
- **Face policy record** (draft schema `contracts/face-policy.v0.schema.json`, spec leg). It holds:
  - model manifest digests;
  - preprocessing version;
  - threshold and target FMR;
  - measured rates and intervals;
  - per-stratum ratios;
  - PAD per-species results;
  - dataset digest;
  - evaluation tool commit;
  - validity window.

  It is signed with Ed25519 over `openMFA.face-policy.v0`, NUL, then the RFC 8785 canonical record, matching the receipt signing pattern.
- **Policy signing and loading** (`qualification/biometric/policy.py`). It signs only a report that meets its declared ceilings.
  - A `load_face_policy` check refuses an unsigned, tampered, not-yet-valid, expired, model-mismatched or preprocessing-mismatched policy. Later phases reuse it unchanged.
  - The deployment holds the signing key; public tests use generated throwaway keys.
- **Synthetic fixtures only.** A deterministic random-projection stand-in model and synthetic score sets, so CI needs no weights and no real faces.
- **Evaluation report** (draft schema `contracts/face-evaluation-report.v0.schema.json`). It reports error rates only, with no `confidence`, `probability` or raw per-subject fields.

## Capabilities

### New Capabilities
- `biometric-evaluation-harness`: reproducible threshold selection, error-rate measurement, demographic differential reporting, PAD measurement and signed face policies bound to admitted models.

### Modified Capabilities
None. `mfa-challenge-receipt` and `wallet-factor-adapter` are unchanged. No receipt is minted with a face method and no assurance profile changes.

## Impact

The code leg gains qualification tooling and an optional extra. The core install and its two pinned dependencies are unchanged, and `ChallengeService` still accepts only the possession method.

The spec leg gains two draft schemas. Their ratification is a separate owner decision.

Phase 4 (comparison adapter) and Phase 7 (profile ratification) consume the signed policy. Phase 5 (liveness) and the end-to-end attack runner extend the PAD report. The end-to-end runner needs Phase 2's multi-method core and is out of scope here.

A Speckit feature is created only after owner approval of this proposal.
