## Purpose

Govern scope, model admission, licence evidence, data collection, privacy and claims for an optional openMFA face inherence factor before any face code or assurance profile exists.

## ADDED Requirements

### Requirement: Face is optional step-up evidence bound to possession
openMFA SHALL treat any face method as evidence that is valid only inside a challenge that also verifies a current possession binding for the same subject. It SHALL NOT offer a face method standalone, in a flow without a possession factor, or as Day-0 identity proofing.

#### Scenario: Face-only profile proposed
- **WHEN** an assurance profile lists a face method without a possession method
- **THEN** the profile is refused at governance review and is not ratified.

#### Scenario: Day-0 proofing
- **WHEN** identity proofing against an identity document is required
- **THEN** the governance record directs it to a certified proofing provider whose result is referenced, not re-performed by openMFA.

### Requirement: Device user verification is decided before server-side face
The governance record SHALL state, with cited openWallet evidence or as `unknown`, whether the possession factor can evidence local user verification and its modality. Only evidenced biometric local verification SHALL be classified as inherence. PIN or passcode verification SHALL be classified as knowledge, and verification of unevidenced modality SHALL NOT be classified as inherence. A profile SHALL NOT require server-side face while that answer is unrecorded.

#### Scenario: PIN-gated key
- **WHEN** the evidence shows the wallet key was unlocked by a device PIN
- **THEN** it is classified as possession plus knowledge and cannot replace a face check in a profile requiring inherence.

#### Scenario: Answer not yet evidenced
- **WHEN** no openWallet contract evidence is cited
- **THEN** the answer is recorded as `unknown` and no profile requiring server-side face may be ratified.

### Requirement: No bundled model weights
openMFA public code and contracts SHALL NOT contain, mirror or download model weights. Deployments SHALL supply models from deployment custody.

#### Scenario: Weights in a contribution
- **WHEN** a change adds a model weight file or an automatic weight download
- **THEN** review refuses the change.

### Requirement: Every model is admitted by manifest
Every detector, comparison, PAD, landmark or deepfake-detector model SHALL be described by a model manifest. The manifest SHALL carry artifact digest, licence identifier and reference, licence check date, commercial-use permission, provenance and an explicit training-data statement. A manifest with `use: deployment` SHALL require `commercial_use: true`.

#### Scenario: Missing training-data statement
- **WHEN** a manifest omits `training_data_statement` or leaves it empty
- **THEN** schema validation refuses it.

#### Scenario: Non-commercial weights for deployment
- **WHEN** a manifest sets `use: deployment` with `commercial_use: false`
- **THEN** schema validation refuses it.

### Requirement: Recorded model path and licence review
The governance record SHALL name the comparison and PAD model paths in priority order and SHALL include a licence review for each candidate. The review SHALL give the source, commit or URL, and the check date. Open PAD models SHALL be admitted only as `evaluation-baseline`.

#### Scenario: Open PAD model proposed for a profile
- **WHEN** an open PAD model without deployment-data evaluation is proposed for an assurance profile
- **THEN** it is refused; it may be used only as an evaluation baseline.

### Requirement: Consented data collection protocol
Evaluation and training data SHALL be collected only under a published protocol. The protocol SHALL define consent and withdrawal, the attack species list, minimum attempts per species, optional separately consented demographic self-identification, retention limits and deletion verification. Public fixtures SHALL be synthetic.

#### Scenario: Real capture proposed as a public fixture
- **WHEN** a change adds a real person's face capture to public tests or contracts
- **THEN** review refuses the change.

### Requirement: Error-rate terminology only
Normative face documents and contracts SHALL express performance only as measured error rates at a fixed operating point: FMR, FNMR, APCER, BPCER or IAPAR. They SHALL NOT state confidence percentages, call self-evaluation certification, assign ISO/IEC 30107-3 levels outside a named programme, or claim parity with a named commercial service without a cited source.

#### Scenario: Confidence claim
- **WHEN** a normative face document states a percentage confidence of identity or liveness
- **THEN** the terminology lint fails.

### Requirement: Recorded ratification bar
The governance record SHALL set the minimum bar for any face assurance profile, per NIST SP 800-63B-4 section 3.2.3:
- FMR at most 1 in 10,000 for every demographic group at a fixed threshold;
- FNMR below 5%;
- impostor attack presentation accept rate below 0.07 in deployment testing.

#### Scenario: Profile below the bar
- **WHEN** a face profile is proposed whose measured rates do not meet the bar for every reported group
- **THEN** it is not ratified.
