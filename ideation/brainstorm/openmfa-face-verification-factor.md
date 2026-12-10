# openMFA Face Verification and Presentation-Attack Detection Factor — Brainstorm

Status: brainstorm
Kind: architecture
Summary: Assess an open-source AdaFace + MiniFASNet face factor and the receipt, custody and assurance limits openMFA must keep around it.
Topics: openmfa, biometrics, face-verification, liveness, presentation-attack-detection, assurance
Repository context: opensoft/openMFA-spec
Captured: 2026-12-07

## Possible feats

- Qualify a server-side face-comparison verifier behind the default-deny `FactorVerifier` interface, bound to an existing possession factor.
- Build a local evaluation harness (FMR/FNMR, APCER/BPCER per attack species, demographic differentials) before any threshold is ratified.
- Separate identity proofing (selfie vs ID portrait) from authentication (live capture vs enrolled reference).

## Proposal under review

A two-stage, self-hosted face factor with no per-use vendor fee:

1. **AdaFace** (ResNet-100, WebFace12M weights) — 1:1 comparison of a live capture against a reference portrait by cosine similarity.
2. **MiniFASNet** (Minivision Silent-Face-Anti-Spoofing; V2 at 2.7× crop and V1SE at 4.0× crop, ~1.8 MB) — single-frame passive presentation-attack detection (PAD) looking for moiré, print texture and colour distortion.
3. Hardening: a randomized active challenge (head turn, blink) tracked with MediaPipe Face Mesh over ~2 s, MiniFASNet over 5–10 sampled frames, and client-side virtual-camera checks.
4. Positioning: medium-assurance step-up and recurring login use this stack; regulated Day-0 onboarding keeps a certified commercial PAD/IDV vendor (e.g. Persona).

Figures quoted in the source note:

| Claim | Quoted value | Status |
| --- | --- | --- |
| AdaFace LFW / CFP-FP / AgeDB-30 | ~99.82% / ~99.1% / ~98.0% | Consistent in magnitude with the AdaFace paper; re-pin against the paper's table for the exact backbone and training set before citing. |
| AdaFace IJB-B / IJB-C TAR @ FAR 1e-4 | ~95.6%–97.3% | Same. |
| Operating threshold | cosine 0.45–0.50 | Unsupported as a portable constant (see review). |
| MiniFASNet in-domain | ~97–98% accuracy, BPCER < 5% | **Not traceable to the upstream repository.** Its README names no training set and does not mention CelebA-Spoof; the only figure it gives for the open model is TPR 97.8% at FPR 1e-5 on an unnamed test set. Treat the quoted accuracy, BPCER and training-set attribution as unsourced. |
| MiniFASNet cross-domain APCER | 15%–30%+ on modern replay/print/injection | Plausible direction, **no source given**; cite or measure before relying on it. |
| Combined confidence | "99%+ identity", "75–95% spoof" | Not a valid statistic (see review). |

## Review

### What holds

- The two-stage split is correct: comparison (is this the same face?) and PAD (is this a live face presented to this sensor?) are separate questions with separate error rates and must be evaluated separately.
- AdaFace is a credible open comparison model, particularly for quality-varied inputs; its adaptive-margin loss targets exactly the low-quality-reference case.
- MiniFASNet is correctly characterized as a lightweight baseline filter, not a certified PAD subsystem.
- Keeping a certified vendor for regulated onboarding while self-hosting recurring checks is a sound economic split.

### What must change before this becomes a proposal

1. **Benchmark accuracy is not operational confidence.** LFW/CFP/AgeDB accuracy is measured at a dataset-optimal threshold on curated pairs. "99%+ confidence the face matches" conflates benchmark accuracy with a per-decision posterior. openMFA reports operating-point error rates (FMR, FNMR at a fixed threshold, measured on representative data), never a "confidence".
2. **No portable threshold.** Cosine 0.45–0.50 depends on model weights, alignment, preprocessing, capture device and population. Selfie-vs-ID-portrait (small, laminated, hologram-glared, years old) is a cross-domain pair IJB does not represent. The threshold is ratified from a local evaluation at a target FMR (e.g. ≤ 1e-4), per policy version.
3. **"Rivals AWS Rekognition / Azure Face" is unsupported.** The neutral reference is NIST FRTE 1:1; cite a submission or drop the comparison.
4. **Weight licensing is a blocker for an Apache-2.0 product.** AdaFace code is MIT, but the upstream repository's `LICENSE` (amended 2026-12-02, "Clarify license: free for non-commercial research, commercial use via MSU") now states that the pretrained models are free for non-commercial research only and that commercial use requires a licence from Michigan State University (MSU Technologies). The restriction is therefore the author's own stated term, not only an inference from the WebFace/MS1MV2 dataset terms. openMFA cannot ship or recommend those weights for deployment without that licence; alternatives are permissively licensed weights, commercially licensed weights or a deployment-supplied model in protected custody. MiniFASNet's repository is Apache-2.0 with the two weight files committed in it, but it names no training data, so its weights still need a provenance review.
5. **Face is not a standalone authenticator.** A face is not a secret and is captured routinely. Under NIST SP 800-63B, biometric comparison is acceptable only as part of multi-factor authentication bound to a physical authenticator, with PAD required. In openMFA terms the face factor *adds* inherence evidence to an existing possession binding (wallet, device key); it never replaces one and never mints a receipt on its own.
6. **Proofing ≠ authentication.** Selfie-vs-ID is identity proofing (SP 800-63A territory). Recurring login should compare against a high-quality reference template captured live at proofing, not against the ID portrait each time. These are separate operations with separate custody and audit.
7. **Client-side injection checks are advisory only.** `navigator.mediaDevices` labels and frame-timing jitter are under attacker control on a hostile client (renamed virtual devices, hooked JS, modified browsers, emulators). They can raise cost; they cannot carry assurance. Meaningful injection resistance needs platform attestation (Play Integrity, App Attest) for native capture, server-side injection-attack detection (see CEN/TS 18099), or both.
8. **Active challenges alone do not stop real-time deepfakes.** Randomized head-turn/blink defeats prints and pre-recorded replays. Real-time face reenactment/swap follows instructions, so passing the challenge proves little by itself. Challenges do help a detector: an October 2026 study of real-time face swaps injected through a virtual camera (arXiv 2610.16417) reports session-level detection AUC rising from 0.878 on a static segment to 0.988 during active-gesture windows, with head pose among the most useful gestures, expressions adding little and hand occlusion falling below the static baseline against one tool. That gain came from a frame-level deepfake detector scoring the challenge frames, which this proposal does not include. Keep the challenge, prefer pose, pair it with a detector, and test the set against current attack tools. The challenge must be server-issued, bound to the openMFA challenge nonce, and verified server-side on the received frames; a client-reported "challenge passed" is a self-asserted fact and is refused.
9. **Inference location.** Comparison and PAD run server-side (or in an attested environment). Client-side inference results are self-asserted and refused, exactly like any other unverified factor claim.
10. **ISO/IEC 30107-3 has no "Level 2".** 30107-3 defines PAD testing and reporting (APCER, BPCER, attack species). "Level 1/2" are conformance-programme tiers (e.g. iBeta, FIDO biometric certification) tested against it. Whether a programme is *legally* mandated depends on jurisdiction and sector; state the specific regulation when it is.
11. **Combined error is measured, not multiplied.** End-to-end impostor acceptance must be tested with the full pipeline (challenge + multi-frame PAD + comparison) per attack species, with confidence intervals and enough attempts to support the stated rate.
12. **Biometric data is regulated data.** Templates and captures are special-category data (GDPR Art. 9), covered by BIPA/CUBI-style statutes and, in medXfactory deployments, PHI-adjacent. Requirements: explicit consent, purpose limitation, retention and deletion schedule, no raw-capture retention by default, template encryption under deployment custody, and acknowledgement that embeddings are partially invertible and therefore not anonymous.
13. **Demographic differentials.** Both models must be evaluated for FNMR/FMR and BPCER differentials across demographic groups before ratification; failure here is both an equity and a legal risk.
14. **"Zero cost" is zero licence cost.** Compute, an evaluation dataset with consent, red-team attack species, threshold maintenance and model-drift monitoring are real ongoing costs.

## Fit with the openMFA receipt model

The face factor is a candidate `FactorVerifier` adapter, governed like the wallet adapter:

- **Default deny.** No configured comparison model, PAD model, reference template or current binding → refuse; no receipt.
- **Bound challenge.** The capture session, active-challenge script and sampled frames are bound to the openMFA challenge nonce, subject, audience and expiry. Frames outside the window or for another challenge are refused.
- **Bound to possession.** The face factor composes with a current possession binding in the same challenge. Alone it neither satisfies nor raises assurance.
- **Observed facts, not verdicts.** The receipt reports method `face-comparison` + `pad`, model identifiers and digests, policy version (threshold, target FMR, PAD decision rule), capture channel (browser / attested native), whether injection attestation was present, and the reference-template binding revision. It does not carry raw scores or images. It does not assert "identity verified" or "live human"; it asserts that the configured comparison and PAD policy accepted this capture.
- **Assurance ceiling.** Browser capture without attestation is capped below attested native capture. Neither raises a receipt above what the bound possession factor plus the ratified biometric policy supports; MFA claims require owner ratification of the profile, as with the possession-only core.
- **Enrollment and revocation.** Reference-template enrollment, replacement and deletion are administrative operations with authorized actors, audit and revocation that invalidates dependent receipts.
- **Custody.** Templates, model weights not cleared for redistribution, thresholds tuned on private data and any vendor credentials live in deployment custody, never in public contracts or tests. Public tests use synthetic or licence-cleared fixtures only.

## Recommended positioning

| Use | Stack | Assurance claim |
| --- | --- | --- |
| Regulated Day-0 identity proofing | Certified IDV/PAD vendor (ISO/IEC 30107-3 tested by an accredited lab) | Vendor's certified result, recorded as upstream evidence |
| Reference capture at proofing | Live high-quality capture, stored as encrypted template under consent | Enrollment record, not a receipt |
| Recurring step-up / login | Possession factor + self-hosted comparison + multi-frame PAD + server-verified active challenge | Possession + policy-accepted inherence evidence, ceiling by capture channel |
| Browser-only, no possession factor | Not offered | — |

## Open decisions

- Model weights with a licence compatible with deployment (and whether openMFA ships any weights or only an interface).
- Target FMR/FNMR and PAD BPCER/APCER per assurance profile, and the evaluation dataset that establishes them.
- Attested native capture vs browser capture as the first supported channel.
- Template protection scheme and retention policy.
- Whether a second PAD model (texture + depth/rPPG) is required before any MFA-profile ratification.

## Relationships

[Verifier boundary](wallet-mfa-verifier-boundary.md) defines custody and factor independence. [Service records](wallet-mfa-service-records.md) defines challenge, receipt and revocation semantics this factor must obey. [Overview](wallet-mfa-overview.md) maps the product. [Implementation plan](openmfa-face-factor-implementation-plan.md) addresses each issue above. [Model and scope recommendation](openmfa-face-factor-recommendation.md) records the source checks behind this review and names a model path. Review items 4 and 8 and the MiniFASNet in-domain row were revised on 2026-12-09 after those checks. Implementing this factor requires an OpenSpec proposal and a Speckit implementation feature.
