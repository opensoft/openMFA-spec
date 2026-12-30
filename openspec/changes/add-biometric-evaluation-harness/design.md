# Draft design

Status: draft; not approved

## Context

The core already fixes the project's conventions:
- Ed25519 via `cryptography==50.0.1`;
- RFC 8785 canonical bytes via `rfc8785==0.1.4`;
- `sha256:` digests;
- default refusal;
- trusted server components rather than request data.

The harness reuses all of them. Phase 0 (`add-face-model-governance`) supplies the model manifest, the attack species list and the terminology rules.

## Goals / Non-Goals

**Goals:**
- Deterministic, offline threshold selection and error-rate reporting from deployment data.
- Demographic differential and PAD reporting.
- A signed face policy that binds threshold to exact models.
- A loader that later phases reuse to refuse bad policies.

**Non-Goals:**
- Any change to `ChallengeService`, receipts or assurance profiles.
- Live capture, liveness challenges, enrollment or templates.
- End-to-end attack replay through the challenge service (needs Phase 2).
- Collecting data.
- Choosing ceilings for a real profile. Ceilings are inputs here; Phase 7 ratifies values.

## Decisions

### D1. Two stages: score, then evaluate

`score.py` (optional extra) maps a capture manifest to a score manifest using admitted models. `evaluate.py` (no ML dependency) maps a score manifest to an evaluation report.

Splitting them:
- keeps the auditable statistics free of ML runtime code;
- lets CI test the statistics on synthetic scores;
- lets a deployment score inside its own custody and publish only aggregate reports.

### D2. Score manifest

JSON Lines, one comparison per line:
- `pair_id`;
- `kind` (`genuine` or `impostor`);
- `score` (finite float, higher means more similar);
- `channel`;
- optional `strata` (map of stratum name to label).

The manifest header carries:
- `dataset_sha256`;
- model manifest digests;
- preprocessing version;
- score direction.

Subject identifiers never leave the scoring custody; `pair_id` is opaque. PAD lines carry:
- `attempt_id`;
- `presentation` (`bona-fide` or a species id from the Phase 0 list);
- `score`;
- `channel`;
- optional `strata`.

### D3. Threshold selection

The threshold is the lowest score threshold whose exact one-sided 95% Clopper-Pearson upper bound on FMR is at most `target_fmr`, computed over all impostor pairs and again per channel. Ties are resolved toward stricter thresholds.

If the impostor count is below `ceil(3 / target_fmr)`, or no threshold meets the bound, the result is `insufficient` and no policy can be signed.

FNMR and its two-sided 95% interval are reported at the chosen threshold.

The Clopper-Pearson bound is computed with a pure-Python beta inverse via bisection on the regularized incomplete beta function. That adds no SciPy dependency, and it is tested against published reference values.

### D4. Demographic differentials

For every stratum, the harness reports FMR and FNMR (and BPCER and APCER for PAD) at the global threshold, with intervals and counts. Ratios are max/min across strata with sufficient counts. They are computed on each stratum's one-sided 95% upper bound, which is always positive, so a ratio is defined even when strata observe zero errors. Observed rates are reported beside them. In addition, every sufficient stratum's FMR upper bound must be at or below the declared FMR ceiling, which matches the per-group FMR bar in Phase 0. Strata below the sufficiency rule are listed as `insufficient`, never omitted and never treated as passing. Demographic labels appear only as aggregate stratum names in the report.

### D5. PAD metrics

At the policy's PAD decision threshold, the harness reports:
- APCER per species, with upper bound;
- the worst-case species APCER;
- BPCER;
- IAPAR is **not measured** in Phase 1. It is the fraction of attack attempts that end in authentication acceptance, so it needs each attempt's linked comparison and PAD outcome through the full decision. A per-attempt PAD score gives APCER, not IAPAR. The policy records `iapar: {"status": "not-measured"}` until the end-to-end runner, which needs Phase 2, supplies linked outcomes. No Phase 1 policy can satisfy an IAPAR requirement.

It uses ISO/IEC 30107-3 vocabulary, and the report is labelled "30107-3-aligned self-evaluation". A species with fewer attempts than the Phase 0 protocol minimum is `insufficient`.

### D6. Face policy record and signature

`openmfa.face-policy.v0` fields:
- `policy_id`, `issuer`, `key_ref`;
- `model_manifests` (list of `sha256:` digests by role);
- `preprocessing_version`;
- `threshold`, `target_fmr`;
- `measured` (FMR and FNMR with intervals and counts, per channel);
- `strata` (aggregate rates, ratios, insufficient list);
- `pad` (per-species APCER, worst-case, BPCER, decision threshold, and `iapar` with status `not-measured` in Phase 1);
- `ceilings` (declared FMR, FNMR and stratum-ratio ceilings, plus PAD limits);
- `dataset_sha256`, `evaluation_tool` (code-leg commit);
- `not_before`, `expires_at`;
- `signature`.

The signature input is ASCII `openMFA.face-policy.v0`, NUL, then the RFC 8785 bytes of all unsigned fields. That is the receipt pattern with its own context string, so a receipt signature can never verify as a policy, and the reverse.

### D7. Signing gate

`policy.py sign` refuses:
- any report with an `insufficient` global result;
- any measured upper bound above its declared ceiling;
- any stratum ratio (on upper bounds) above its ceiling;
- any sufficient stratum whose FMR upper bound is above the FMR ceiling;
- any PAD worst-case species above its limit.

The ceilings are inputs from the deployment. The tool does not invent defaults.

### D8. Loader for later phases

`load_face_policy(record, *, trusted_keys, loaded_manifests, active_preprocessing_version, now)` returns a frozen policy, or raises `MFAError` with one fixed code:
- `policy-unsigned`;
- `policy-signature-invalid`;
- `policy-key-untrusted`;
- `policy-not-yet-valid` (now before `not_before`);
- `policy-expired` (now at or after `expires_at`);
- `policy-model-mismatch`;
- `policy-preprocessing-mismatch`;
- `policy-schema-invalid`.

A policy loads only when `not_before <= now < expires_at`. The loaded model manifest digests must equal the policy's by role, exactly, and the active preprocessing version must equal the policy's `preprocessing_version`. A threshold evaluated under one pipeline never applies to another.

### D9. Synthetic fixtures

- A deterministic stand-in `ModelBackend` projects seeded pseudo-images to embeddings.
- Synthetic genuine and impostor score generators use known distributions, so the expected threshold is analytically checkable.
- Synthetic PAD sets cover every species id.

No real face appears anywhere in the code leg.

### D10. Dependencies

- The core install is unchanged.
- The `qualification` extra may add `jsonschema` (pinned) for schema checks.
- A new `biometric` extra pins `onnxruntime` and `numpy` for `score.py` only.
- `evaluate.py` and `policy.py` run on the core dependencies plus the standard library.

## Risks / Trade-offs

- **Score-manifest trust.** The harness trusts that scores came from the declared models. Mitigations: the header binds model digests and dataset digest; the scoring step runs in deployment custody; the signed policy records the evaluation tool commit. Independent re-scoring remains a deployment audit activity.
- **Statistics correctness is safety-critical.** Mitigations: published reference values for the beta inverse; analytic synthetic cases; property tests for monotonicity and tie handling.
- **Ceiling choice is deferred.** This change can sign a policy against any declared ceilings. Nothing consumes a policy for assurance until Phase 7 ratifies the values against the Phase 0 bar.

## Work breakdown (seed for the Speckit feature)

1. Spec leg: draft `face-policy.v0` and `face-evaluation-report.v0` schemas with valid and invalid examples and schema tests.
2. Code leg: Clopper-Pearson and the regularized incomplete beta, with reference-value tests.
3. Code leg: score-manifest parser with strict validation; header binding.
4. Code leg: threshold selection, per-channel and per-stratum reporting, the insufficient rule.
5. Code leg: PAD metrics.
6. Code leg: face policy sign, verify and load, with fixed refusal codes and tamper, expiry and mismatch tests.
7. Code leg: `ModelBackend` protocol, manifest admission, ONNX backend behind the `biometric` extra, and the synthetic stand-in backend.
8. Code leg: a CLI (`python -m qualification.biometric evaluate|sign|verify|score`) and a synthetic end-to-end CI job.
9. Terminology lint over reports and schemas, reusing the Phase 0 rule set.
10. Owner review; record approval under `review/`.

## Migration Plan

Additive tooling, an optional extra and draft schemas. Remove the extra and the qualification directory to roll back. No runtime state changes.
