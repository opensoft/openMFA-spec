# openMFA Face Factor — Mitigation and Implementation Plan — Brainstorm

Status: brainstorm
Kind: plan
Summary: Work around each challenge raised in the face-factor review and sequence the governed changes that would implement a face inherence factor in openMFA.
Topics: openmfa, biometrics, face-verification, liveness, presentation-attack-detection, implementation-plan
Repository context: opensoft/openMFA-spec, opensoft/openMFA-code
Captured: 2026-12-07

## Possible feats

- Land the evaluation harness first, so every threshold and claim afterwards is measured, not quoted.
- Extend the core from one possession method to a bound multi-method challenge.
- Ship a model-agnostic face adapter with no bundled weights.

This plan answers [the face-factor review](openmfa-face-verification-factor.md) issue by issue. It is non-normative: each phase below becomes an OpenSpec change and a Speckit feature before any code lands.

## Starting point in the code leg

What `openmfa_runtime` does today, and what that forces on the plan:

| Current fact (`openmfa_runtime/core.py`) | Consequence |
| --- | --- |
| `ChallengeService.create` accepts only `METHOD = wallet-ed25519-possession.v0` and `required_assurance="possession"` | A face factor needs a core change to accept a *set* of methods per challenge. |
| One `FactorVerifier` per service; `verify()` returns one `VerifiedFactor` | Composition (possession + face) needs a composite verifier or a multi-verifier core. |
| `verify()` refuses a response over 8 KiB | Frames cannot travel in the response. They go to a separate capture session; the response carries only the session reference and digests. |
| Receipt `verified_methods` is the constant `[METHOD]`; no per-method facts | Receipt profile needs a v1 with per-method facts. This is a contract change and needs owner ratification. |
| Dependencies are `cryptography` and `rfc8785` only | ML runtime goes in an optional extra (`openmfa-runtime[biometric]`) so the core stays small and auditable. |

## Plan per challenge

Each entry: **workaround** (how the problem is avoided or contained), **implementation** (what gets built and where), **acceptance** (the test that closes it).

### 1. Benchmark accuracy reported as "confidence"

- **Workaround:** Never emit or document a confidence number. Report operating-point error rates only.
- **Implementation:** The policy record (see #2) stores `target_fmr`, the measured FMR and FNMR with 95% confidence intervals, the dataset ID and the policy version. The receipt carries the policy version, never a score. Documentation templates use FMR/FNMR/APCER/BPCER wording only.
- **Acceptance:** A schema test rejects any receipt or policy field named `confidence`, `probability` or `score`. A documentation lint fails on "% confidence" in `docs/` and `contracts/`.

### 2. No portable cosine threshold

- **Workaround:** Thresholds are deployment data, derived from a local evaluation and pinned by digest. Code ships no default threshold; with none configured, the adapter refuses.
- **Implementation:**
  - `code/qualification/biometric/evaluate.py`: given a labelled pair manifest (genuine and impostor, with capture channel and demographic tags), it computes DET curves and picks the threshold where the upper 95% bound of FMR ≤ `target_fmr`.
  - Sizing rule: with zero observed false matches, at least `3 / target_fmr` impostor comparisons (rule of three), so ≥ 30,000 for 1e-4.
  - Output is a `FacePolicy` record: model digests, preprocessing version, threshold, target FMR, measured rates, dataset digest and evaluation commit. The deployment's policy signer signs it.
  - The adapter loads only a signed `FacePolicy` whose model digests match the loaded models.
- **Acceptance:**
  - A mismatched model digest makes the adapter refuse.
  - An unsigned or expired policy makes it refuse.
  - The harness reproduces a fixed threshold on a synthetic fixture.

### 3. Unsupported "rivals AWS / Azure" claim

- **Workaround:** Remove the comparison. Cite NIST FRTE 1:1 only for a specific, named submission.
- **Implementation:** Comparisons are documented only as output of our own harness against a named dataset.
- **Acceptance:** Review checklist item in the OpenSpec proposal template for the face changes.

### 4. Weight licensing incompatible with Apache-2.0 distribution

- **Workaround:** openMFA ships **no weights**. It ships a model interface and a model manifest format. The deployment supplies weights from protected custody and records their licence.
- **Implementation:**
  - `ModelBackend` protocol (`load(manifest) -> Model`, `embed(aligned_face)`, `classify(crop)`), with an ONNX Runtime implementation in the `biometric` extra.
  - `ModelManifest`: `model_id`, `sha256`, `licence_id`, `licence_ref`, `provenance`, `training_data_statement`, `commercial_use: bool`. The adapter refuses to load a model whose manifest lacks `commercial_use: true` unless the deployment sets `evaluation_only`, which caps receipts at "no assurance" (none issued).
  - Candidate weight paths, evaluated in Phase 0:
    - commercially licensed AdaFace-class weights;
    - self-training on licence-cleared data;
    - a vendor model behind the same interface.
  - Public tests use a tiny synthetic stand-in model (random-projection embedder, deterministic) so CI needs no real weights.
- **Acceptance:**
  - CI runs with no weights present.
  - A manifest without a licence statement is refused.
  - A licence review is recorded in the spec leg before any deployment profile names a model.

### 5. Face used as a standalone authenticator

- **Workaround:** The face method is only valid **inside a challenge that also verifies a current possession binding**. Alone it is refused.
- **Implementation (core change, Phase 2):**
  - `create(..., methods=frozenset[...], required_assurance=...)`, with an allowlist of method *combinations* per assurance profile. `{"face"}` is not in any combination.
  - A `CompositeVerifier` runs each method's verifier against the same challenge digest and requires every one to return a current `VerifiedFactor` for the same `subject_ref`. Any failure refuses the whole challenge.
  - The face `VerifiedFactor` records `bound_to=<possession binding_ref>`. The core checks that the two match.
- **Acceptance:**
  - A face-only challenge creation is refused.
  - Possession + face where the face reference belongs to another subject is refused.
  - Revoking either binding before consumption makes consumption refuse.

### 6. Proofing conflated with authentication

- **Workaround:** Two separate operations with separate custody.
  - **Enrollment** (administrative, once): a certified vendor, or a supervised process, proofs identity against the ID document. openMFA then captures a live high-quality reference and stores a template.
  - **Authentication** (repeat): live capture vs that enrolled template. The ID portrait is never used at authentication.
- **Implementation:**
  - `FaceTemplateRegistry` mirrors the wallet registry: `resolve(subject_ref, now) -> FaceBinding(binding_ref, revision, template_ref, policy_ref, enrolled_at, expires_at, revoked, proofing_evidence_ref)`.
  - Enrollment is an administrative API with an authorized actor, audit, and an upstream proofing reference (the vendor's result ID, never vendor raw data).
  - Re-enrollment bumps the revision and invalidates dependent receipts.
- **Acceptance:**
  - Authentication without a current `FaceBinding` is refused.
  - A revision change between verify and consume makes consumption refuse.
  - Enrollment without an authorized actor is refused.

### 7. Client-side injection checks carry no assurance

- **Workaround:** Treat the capture channel as an explicit, receipt-visible fact with an assurance ceiling.
  - `browser-unattested`: client signals are logged only.
  - `native-attested`: an App Attest or Play Integrity assertion over the challenge nonce, verified server-side.
- **Implementation:**
  - `CaptureChannelVerifier` protocol with an `AppAttestVerifier` and a `PlayIntegrityVerifier` (the Play Integrity credentials sit in deployment custody). The attestation must cover the challenge digest.
  - Browser device labels, frame-timing jitter and similar signals are recorded as `client_signals` for risk analytics. They never change the accept/refuse decision upward.
  - An optional server-side injection-detection adapter slot (CEN/TS 18099-aligned) is left for a vendor or later model.
- **Acceptance:**
  - An attestation over a different nonce is refused.
  - A receipt from browser capture carries `capture_channel: browser-unattested`, and the policy engine refuses it for any profile requiring `native-attested`.

### 8. Active challenges do not stop real-time deepfakes

- **Workaround:** Layer controls that a real-time reenactment pipeline finds expensive. Do not claim deepfake resistance.
  1. **Server-generated script:** a random sequence of 2–3 yaw/pitch targets plus a blink, derived from the challenge nonce. The client receives only the next step, so the script can't be pre-rendered.
  2. **Screen-illumination challenge ("flash"):** the client screen shows a nonce-derived colour sequence at known timestamps. The server checks that the facial skin's reflected chroma follows that sequence with the expected lag. This defeats replays and raises the cost for reenactment pipelines that don't model scene lighting.
  3. **Timing bounds:** each step must be met within a response window (e.g. 300–1500 ms). Late or perfectly regular responses are refused.
  4. **Identity continuity:** a face embedding for every sampled frame, all pairwise above the policy's same-session threshold, so the face can't be swapped mid-stream.
  5. **Rate limits:** failed attempts per subject and per device back off. Repeated failures revoke or lock the face binding pending re-enrollment.
- **Implementation:**
  - `ChallengeScript` derives the steps and colour sequence from `HMAC(server_key, challenge.digest)`.
  - `capture.py` holds the streaming session (WebSocket or chunked upload) bound to the challenge ID and caller.
  - Server-side landmarking (MediaPipe Face Mesh or equivalent ONNX model) computes the pose trajectory; `illumination.py` does the chroma correlation; checks run in `liveness.py`.
- **Acceptance:**
  - Red-team fixtures (pre-recorded replay, a correct-but-wrong-order pose, a static photo with screen flash, a mid-stream face swap) are each refused.
  - Measured APCER per species is recorded in the policy.

### 9. Client-side inference

- **Workaround:** The client only captures. Every model runs server-side (or in an attested enclave controlled by the deployment).
- **Implementation:**
  - The `verify()` response carries `{capture_session_ref, frames_digest, attestation?}` and nothing else.
  - The face verifier fetches frames from the server-held capture session, checks `frames_digest`, and computes everything itself.
  - Any `liveness`, `match` or `score` key in the response makes it refuse.
- **Acceptance:** A response with self-asserted results is refused (`factor-verification-failed`). The existing core test pattern for self-asserted facts is extended to the face adapter.

### 10. "ISO 30107-3 Level 2" misstatement

- **Workaround:** Correct the terminology everywhere. Name the conformance programme (e.g. iBeta, FIDO) and the regulation when a level is required.
- **Implementation:**
  - The test protocol in `qualification/biometric/pad_protocol.md` follows 30107-3 vocabulary: attack instrument species, APCER per species, BPCER, attempts per species.
  - The in-house protocol is labelled "30107-3-aligned self-evaluation", never "certified".
  - If a regulated profile needs certification, the deployment uses a certified vendor (see #6) or commissions an accredited lab test of the self-hosted stack later.
- **Acceptance:** Documentation lint for "Level 1/2" outside the vendor/programme context.

### 11. Combined error must be measured end to end

- **Workaround:** No multiplied or estimated combined rates. Only a measured end-to-end impostor attack acceptance per species, with intervals.
- **Implementation:**
  - `qualification/biometric/e2e.py` replays labelled capture sessions (bona fide, zero-effort impostor, each attack species) through the real `ChallengeService` with the composite verifier, and counts receipts minted.
  - Attack species list for v1: printed photo, matte high-DPI print, phone replay, OLED/4K tablet replay, paper mask, virtual-camera injection of a recording, and real-time face swap on a virtual camera.
  - Each species needs a minimum attempt count, set in the policy.
- **Acceptance:** Ratifying an assurance profile requires an e2e report whose upper-bound APCER per species is under the profile limit. Without the report, ratification is blocked.

### 12. Biometric data is regulated

- **Workaround:**
  - Minimize: no raw capture is retained after verification; only templates are kept, encrypted.
  - Make consent and deletion first-class operations.
- **Implementation:**
  - **Consent:** a `ConsentRecord` (purpose, version, granted_at, withdrawn_at) is required by enrollment. Withdrawal triggers deletion.
  - **Template custody:** each template is encrypted under a per-subject data key, wrapped by a deployment KMS key. `template_ref` points into deployment storage; openMFA public code never sees KMS material.
  - **Deletion:** crypto-shred the per-subject key, revoke the `FaceBinding`, emit an audit event. Dependent receipts fail at consume.
  - **Frames:** held in ephemeral storage scoped to the capture session, deleted at verify or expiry. Deletion is checked in tests.
  - **Retention policy:** a deployment config with a maximum template age; re-enrollment is required past it.
  - **Documents:** a DPIA template and a BIPA/GDPR Art. 9 notice template in `spec/docs/`. Deployment-specific legal text lives in deployment custody.
- **Acceptance:**
  - After withdrawal, `resolve()` refuses, and the template can't be decrypted (key absent).
  - Capture-session storage is empty after verify and after expiry.
  - No frame bytes appear in logs or the receipt.

### 13. Demographic differentials

- **Workaround:** Differentials are a ratification gate, not an afterthought.
- **Implementation:** The harness reports FMR, FNMR and BPCER per demographic stratum present in the evaluation manifest, plus the max/min ratio across strata. The policy records the ratios; the profile sets a ceiling (e.g. FNMR ratio ≤ 2×, FMR ratio ≤ 3×, tuned in governance).
- **Acceptance:** A policy whose ratios exceed the profile ceiling can't be signed by the policy tool. Strata with too few samples are reported as "insufficient", never as passing.

### 14. "Zero cost" understated

- **Workaround:** State the cost honestly as zero licence fee plus operating cost.
- **Implementation:**
  - A cost model in `spec/docs/`: inference cost per verify (CPU vs GPU), consented evaluation data, red-team sessions per release, re-evaluation per model or policy change.
  - Runtime metrics: score-distribution drift per channel, refusal reasons, and attempt rates. Drift beyond the policy bound alerts and can disable the method.
- **Acceptance:** A metrics exporter test, plus a drift-threshold test that flips the method to refusing.

## Target component layout (code leg)

```
openmfa_runtime/
  core.py                 # Phase 2: method sets, composite verification, receipt v1 facts
  composite.py            # CompositeVerifier
  biometric/              # optional extra: openmfa-runtime[biometric]
    models.py             # ModelBackend, ModelManifest, ONNX backend
    policy.py             # FacePolicy load + signature/digest checks
    registry.py           # FaceTemplateRegistry protocol, FaceBinding
    capture.py            # capture session bound to challenge; ephemeral frame store
    script.py             # nonce-derived pose + illumination script
    liveness.py           # pose trajectory, timing, identity continuity
    illumination.py       # chroma correlation
    pad.py                # multi-frame PAD aggregation (any-frame-fail + mean logit bound)
    comparison.py         # template comparison against FacePolicy threshold
    channel.py            # CaptureChannelVerifier, App Attest / Play Integrity
    face_factor.py        # FaceFactorVerifier (FactorVerifier implementation)
qualification/biometric/
  evaluate.py  e2e.py  pad_protocol.md  fixtures/ (synthetic only)
```

Receipt v1 per-method facts (proposal, needs ratification):

```json
"verified_methods": [
  {"method": "wallet-ed25519-possession.v0", "binding_ref": "...", "binding_revision": 3},
  {"method": "face-inherence.v0", "binding_ref": "...", "binding_revision": 1,
   "bound_to": "<possession binding_ref>", "policy_ref": "sha256:...",
   "model_digests": ["sha256:...", "sha256:..."], "capture_channel": "native-attested",
   "pad_species_evaluated": "policy", "attestation": "app-attest"}
]
```

No scores, frames, embeddings or demographic data appear in the receipt.

## Phased delivery

Each phase is one OpenSpec change plus a Speckit feature (numbers are provisional). Every phase keeps the default-deny property: with nothing configured, everything refuses.

| Phase | Change (provisional) | Delivers | Closes | Gate to next phase |
| --- | --- | --- | --- | --- |
| 0 | `add-face-model-governance` | Licence review of candidate weights, model manifest format, cost model, DPIA/notice templates | 3, 4, 10, 14 (docs) | A licensable model path chosen; owner sign-off |
| 1 | `add-biometric-evaluation-harness` (003) | `evaluate.py`, `e2e.py` skeleton, `FacePolicy` format and signing tool, synthetic fixtures, PAD protocol | 1, 2, 11, 13 | Harness reproduces a threshold on synthetic data; policy signing works |
| 2 | `add-multi-method-challenge` (004) | Method sets per assurance profile, `CompositeVerifier`, receipt v1 per-method facts | 5 | Owner ratification of receipt v1; all existing possession tests still pass |
| 3 | `add-face-enrollment-custody` (005) | `FaceTemplateRegistry`, consent, encrypted templates, deletion, admin enrollment API, proofing reference | 6, 12 | Deletion and revocation tests pass |
| 4 | `add-face-capture-and-comparison` (006) | Capture session, server-side inference, comparison adapter, `FaceFactorVerifier` (comparison only, browser channel, no assurance profile enabled yet) | 9, part of 2 | Self-asserted result refusal; frame deletion tests |
| 5 | `add-face-liveness` (007) | Nonce-derived pose script, illumination challenge, timing, identity continuity, multi-frame PAD, rate limits | 8, part of 11 | Red-team fixtures refused; e2e APCER per species measured |
| 6 | `add-attested-capture-channel` (008) | App Attest / Play Integrity verifiers, channel ceiling in policy engine, injection-detection adapter slot | 7 | Wrong-nonce attestation refused |
| 7 | `ratify-face-step-up-profile` | First assurance profile enabling possession + face, with real (deployment) evaluation report | — | Owner ratification against measured e2e and demographic reports |

Phases 0 and 1 can run in parallel. Phases 2 and 3 can run in parallel after Phase 1. Phases 4 → 5 → 6 are sequential. No assurance profile enables the face method until Phase 7.

## Risks this plan accepts

- **Real-time deepfakes on unattested browsers:** contained by the assurance ceiling and the mandatory possession factor, not solved.
- **Licensable weights:** Phase 0 may find no free commercially-licensable AdaFace-class weights. The fallback is a vendor model behind the same interface, which reintroduces a per-use or licence cost.
- **Evaluation data:** collecting consented, demographically representative data is the long pole and gates Phase 7.

## Relationships

[Face-factor review](openmfa-face-verification-factor.md) states the issues. [Verifier boundary](wallet-mfa-verifier-boundary.md) and [service records](wallet-mfa-service-records.md) set the custody, challenge and receipt rules this plan extends. The current core is governed by `openspec/changes/add-challenge-receipt-core` and the wallet adapter by `openspec/changes/add-wallet-factor-adapter`.
