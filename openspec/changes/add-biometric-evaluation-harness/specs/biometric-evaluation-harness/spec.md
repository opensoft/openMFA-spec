## Purpose

Turn deployment biometric data into a fixed threshold with measured, interval-bounded error rates, and bind that threshold to exact admitted models in a signed face policy that later phases must load before any face decision.

## ADDED Requirements

### Requirement: Threshold from a measured upper bound
The harness SHALL select the threshold at which the exact one-sided 95% upper bound on FMR is at most the declared target FMR. It SHALL report FNMR with a 95% interval at that threshold. Code and contracts SHALL NOT ship a default threshold.

#### Scenario: Synthetic known distribution
- **WHEN** the harness evaluates a synthetic score set with an analytically known threshold
- **THEN** it selects that threshold and reports the expected FMR and FNMR within tolerance.

#### Scenario: No configured policy
- **WHEN** any later component asks for a face threshold without a loaded signed policy
- **THEN** it refuses; there is no fallback value.

### Requirement: Insufficient data is reported, never passed
The harness SHALL report `insufficient` when the impostor count is below `ceil(3 / target_fmr)` or no threshold meets the bound. It SHALL do the same for any stratum or attack species below its sufficiency rule. An `insufficient` global result SHALL prevent policy signing.

#### Scenario: Too few impostor comparisons
- **WHEN** 10,000 impostor comparisons are evaluated against a target FMR of 1e-4
- **THEN** the result is `insufficient` and signing refuses.

#### Scenario: Small stratum
- **WHEN** a demographic stratum has too few samples
- **THEN** it is listed as `insufficient` and is neither omitted nor counted as passing.

### Requirement: Demographic differentials are reported and gated
The harness SHALL report per-stratum error rates with intervals and counts at the global threshold, and the max/min ratio across sufficient strata. Ratios SHALL be computed on each stratum's one-sided 95% upper bound, so they are defined when observed error counts are zero; observed rates SHALL be reported alongside. Signing SHALL refuse when any ratio exceeds its declared ceiling, or when any sufficient stratum's FMR upper bound exceeds the FMR ceiling. Reports SHALL contain only aggregate stratum data.

#### Scenario: All strata observe zero false matches
- **WHEN** every sufficient stratum observes zero false matches
- **THEN** the FMR ratio is computed on the strata's upper bounds, reported as a finite value with the zero observed rates, and gated like any other ratio.

#### Scenario: One stratum zero, another positive
- **WHEN** one sufficient stratum observes zero false matches and another observes some
- **THEN** the ratio is the larger upper bound over the smaller, finite and deterministic, and signing applies the ratio ceiling and the per-stratum FMR ceiling.

#### Scenario: Ratio above ceiling
- **WHEN** the FNMR ratio across strata exceeds the declared ceiling
- **THEN** signing refuses and names the exceeded ceiling.

### Requirement: PAD is measured per attack species
The harness SHALL report APCER with an upper bound for each attack species in the governance protocol, plus the worst-case species APCER and BPCER. It SHALL record the impostor attack presentation accept rate as `not-measured` until linked end-to-end authentication outcomes are supplied, and a `not-measured` value SHALL NOT satisfy any IAPAR requirement. It SHALL label the result a self-evaluation aligned with ISO/IEC 30107-3, never a certification.

#### Scenario: IAPAR without linked outcomes
- **WHEN** the input supplies per-attempt PAD scores without linked authentication outcomes
- **THEN** IAPAR is recorded as `not-measured` and no policy or profile can rely on it.

#### Scenario: Missing species
- **WHEN** a PAD set lacks attempts for a species in the protocol
- **THEN** that species is reported as `insufficient` and the PAD result cannot satisfy a ceiling.

### Requirement: Error-rate reporting only
Evaluation reports and face policies SHALL contain error rates, intervals and counts only. They SHALL NOT contain confidence or probability fields, per-subject identifiers, raw scores per subject, images or embeddings.

#### Scenario: Forbidden field
- **WHEN** a report or policy contains a field named `confidence`, `probability` or a per-subject identifier
- **THEN** schema validation refuses it.

### Requirement: Models admitted by manifest digest
The scoring step SHALL load a model only with a valid model manifest whose artifact digest matches the loaded bytes. The score manifest header SHALL bind the model manifest digests, preprocessing version and dataset digest.

#### Scenario: Digest mismatch
- **WHEN** the model file's digest differs from its manifest
- **THEN** scoring refuses before producing any score.

### Requirement: Signed face policy bound to models
A face policy SHALL be signed with Ed25519 over the ASCII context `openMFA.face-policy.v0`, a NUL byte, then the RFC 8785 canonical bytes of all unsigned fields. It SHALL carry model manifest digests by role, preprocessing version, threshold, target FMR, measured results, declared ceilings, dataset digest, evaluation tool commit and a validity window.

#### Scenario: Cross-context signature
- **WHEN** a receipt signature is presented as a face policy signature, or the reverse
- **THEN** verification fails.

### Requirement: Policy loading refuses by default
`load_face_policy` SHALL load a policy only when `not_before <= now < expires_at`. It SHALL refuse with a fixed code an unsigned, tampered, untrusted-key, not-yet-valid, expired, schema-invalid, model-mismatched or preprocessing-mismatched policy. It SHALL require the loaded model manifest digests to equal the policy's by role and the active preprocessing version to equal the policy's.

#### Scenario: Model swapped after signing
- **WHEN** a deployment loads a comparison model whose manifest digest differs from the policy's
- **THEN** loading refuses with `policy-model-mismatch`.

#### Scenario: Preprocessing changed, models unchanged
- **WHEN** the active preprocessing version differs from the policy's while the model digests match
- **THEN** loading refuses with `policy-preprocessing-mismatch`.

#### Scenario: Policy staged for the future
- **WHEN** the current time is before the policy's `not_before`
- **THEN** loading refuses with `policy-not-yet-valid`.

#### Scenario: Expired policy
- **WHEN** the current time is at or after the policy's `expires_at`
- **THEN** loading refuses with `policy-expired`.

### Requirement: Offline, synthetic and core-neutral
The harness SHALL run offline and deterministically. CI SHALL use synthetic fixtures and a stand-in model only. The core install, its pinned dependencies and `ChallengeService` behaviour SHALL be unchanged; ML runtime dependencies SHALL live only in an optional extra.

#### Scenario: Core install
- **WHEN** `openmfa-runtime` is installed without extras
- **THEN** its dependencies are unchanged and the challenge service still accepts only the possession method.
