# openMFA Face Factor — Model and Scope Recommendation — Brainstorm

Status: brainstorm
Kind: reference
Summary: Check the face-factor review against sources, compare permissively licensed comparison and PAD models, and recommend a model path, scope, ratification bar and hosting footprint for openMFA.
Topics: openmfa, biometrics, face-verification, liveness, presentation-attack-detection, model-licensing, cost
Repository context: opensoft/openMFA-spec, opensoft/openMFA-code
Captured: 2026-12-09

## Possible feats

- Close Phase 0 of the implementation plan with a named model path instead of three open candidates.
- Start consented capture and attack-data collection before any face code lands.
- Ratify the first face profile against published NIST error-rate requirements.

This note is non-normative. It supplies evidence and a recommendation for Phase 0 (`add-face-model-governance`) of [the implementation plan](openmfa-face-factor-implementation-plan.md) and records the source checks behind [the face-factor review](openmfa-face-verification-factor.md). Licences, prices and repository states are as observed on 2026-12-09 and must be re-checked at the Phase 0 licence review.

## Recommendation

Keep the plan's architecture as written: no weights shipped, face valid only with a possession factor in the same challenge, server-side inference, measured thresholds, default deny. The findings below strengthen each of those choices. Seven decisions follow.

1. **Scope the face factor as optional step-up evidence.** Possession is mandatory in every face challenge. Where the possession factor can already show that the device verified its user locally (device biometric or PIN gating the wallet key), that gives possession plus inherence with no server-side biometric data, model licensing or template custody. Server-side face earns its place only where a session must be tied to the person who was proofed: high-value step-up, and re-binding a new device. A certified vendor stays for regulated Day-0 proofing.
2. **Comparison model: AuraFace v1 with the YuNet detector as the open reference path.** AuraFace is the only ResNet-100 class model found with Apache-2.0 weights. Its training-data statement is thin, and the model manifest's `training_data_statement` must say so. If it misses the ratification bar on deployment data, license AdaFace from Michigan State University behind the same `ModelBackend` interface instead of changing architecture.
3. **Do not adopt SeetaFace6 or SFace as the comparison model.** SeetaFace6 has had no commits since November 2021, discloses no training data and uses its own model format and engine, so it cannot satisfy the manifest's provenance fields. SFace is a small MobileFaceNet whose reported accuracy is too low for a 1-in-10,000 false-match target.
4. **PAD: train a deployment model; treat MiniFASNet as a harness baseline only.** No open PAD model found is good enough to ratify. Collect consented bona fide captures and attack samples on the real capture devices now, in parallel with Phases 0 and 1. The plan already names evaluation data as the long pole, and the same data gates Phases 5 and 7.
5. **Ratification bar for Phase 7: NIST SP 800-63B-4 section 3.2.3.** False match rate of 1 in 10,000 or better for every demographic group at a fixed threshold, false non-match rate below 5%, and an impostor attack presentation accept rate below 0.07 in deployment testing.
6. **Active challenge: head pose plus screen illumination, with a detector slot.** Head pose has the best published evidence against real-time face swaps. Add a frame-level deepfake-detector slot to Phase 5 (`add-face-liveness`), because the measured gain depended on one.
7. **Host inference on a CPU VM.** About $130 a month on-demand. Rent a GPU only for training runs.

### Proposed changes to the implementation plan

| Plan element | Change |
| --- | --- |
| Phase 0 candidate weight paths | Name AuraFace v1 + YuNet as the reference path and the MSU AdaFace licence as the fallback; keep the vendor-model path as the last resort. |
| Phase 0 deliverables | Add a device-user-verification question: can the possession factor carry evidence of local user verification, and does that remove the need for server-side face in a given profile? |
| Evaluation data | Start consented capture and attack-data collection alongside Phases 0 and 1 rather than before Phase 7. |
| Phase 5 | Add a deepfake-detector adapter slot scored on challenge frames; keep pose and illumination, drop reliance on expression or occlusion gestures. |
| Phase 7 gate | Adopt the SP 800-63B-4 section 3.2.3 figures as the minimum bar. |
| Risk "Licensable weights" | Downgrade: a free commercially licensable ResNet-100 path exists (AuraFace); the residual risk is its accuracy and data provenance, not availability. |

## Source check of the review

Eight review items were checked against primary sources where they could be reached. Items 6, 9 and 11–14 are design positions rather than factual claims and were not checked.

| Review item | Verdict | Basis |
| --- | --- | --- |
| 1. Benchmark accuracy is not confidence | Holds | The LFW protocol tests 3,000 match and 3,000 non-match pairs, too few to measure performance at low false-accept rates. |
| 2. No portable threshold | Holds | The AdaFace README recommends no threshold. NIST requires a fixed threshold backed by a measured false match rate. |
| 3. "Rivals AWS / Azure" unsupported | Holds | No source in the note and no published head-to-head found. NIST FRTE tables were not checked for Amazon or Microsoft entries. |
| 4. Weight licensing | Holds, stronger | AdaFace's `LICENSE` now limits the pretrained models to non-commercial research and routes commercial use to MSU Technologies. |
| 5. Face is not a standalone authenticator | Holds | SP 800-63B-4 section 3.2.3 permits biometrics only within multi-factor authentication with a physical authenticator and requires PAD for face. |
| 7. Client-side injection checks advisory only | Holds | A 2025 virtual-camera detection study collected camera labels and discarded them as unreliable; a browser add-on spoofs label, device ID and capabilities; a W3C media-capture issue records that `enumerateDevices()` gives no way to tell a virtual device from a physical one. Metadata-based detection reached AUC above 0.9 in that study, so it has value as a signal. |
| 8. Active challenges and real-time deepfakes | Overstated; revised | Pose challenges raised detection AUC from 0.878 to 0.988 in a 2026 study, but only with a deepfake detector scoring the frames. |
| 10. ISO/IEC 30107-3 has no "Level 2" | Holds | The standard defines test method and metrics. Levels belong to test laboratories such as iBeta. |

Three further corrections to the figures quoted in the original note:

- **MiniFASNet training set and accuracy.** The upstream README names no training set and does not mention CelebA-Spoof. Its only figure for the open model is TPR 97.8% at FPR 1e-5 on an unnamed test set. A 2026 secondary source lists the training data as CelebA-Spoof plus proprietary data without citing a primary source.
- **MiniFASNet cross-domain error.** No source was found for "15%–30%+". The one independent measurement found is worse: a 2026 test by Axon Labs on its own iBeta-aligned data reported APCER 66.4% on paper and replay attacks and 94.2% on 3D masks at BPCER 3.1%. Axon Labs sells the datasets it recommends, so weigh the result accordingly.
- **AdaFace benchmark figures.** For the ResNet-100 WebFace12M model the upstream README gives LFW 99.82%, CFP-FP 99.26%, AgeDB 98.00%, and IJB-B / IJB-C TAR at FAR 0.01% of 96.41% / 97.66%. The note's "~99.1%" and "~95.6%–97.3%" do not match that row exactly.

## Comparison models

| Model | Origin | Weights licence | Architecture | Reported accuracy | Notes |
| --- | --- | --- | --- | --- | --- |
| AdaFace R100 (WebFace12M) | Michigan State University, US | Non-commercial research; commercial licence from MSU Technologies | ResNet-100, 112×112 | LFW 99.82, CFP-FP 99.26, AgeDB 98.00, IJB-C 97.66 | Best open accuracy found. Code is MIT. |
| AuraFace v1 | fal, US | Apache-2.0 | ResNet-100, ArcFace loss | LFW 99.65, CFP-FP 95.19, AgeDB 96.10, CALFW 94.70, CPLFW 90.93 | Trained on an undisclosed "commercial dataset"; card warns of limited demographic coverage. A third-party listing says the pack's detector is InsightFace's, which is non-commercial; verify and replace with YuNet. No IJB figures published. |
| SFace (OpenCV Zoo) | OpenCV Zoo, contributed by Yaoyao Zhong | Apache-2.0 | MobileFaceNet | LFW 99.40 | Small and fast. Training data not stated in the model README. |
| SeetaFace6 | SeetaTech / Chinese Academy of Sciences, China | BSD-style; README states free for commercial use | ResNet-50 (1024-d), MobileFaceNet light variant | None published in README | 57 ms per face on an i7-6700 (ResNet-50). Last commit 2021-11-29. Models on Baidu Pan in a proprietary format for the TenniS engine. Training set described only as over 100 million images. |
| InsightFace model packs | InsightFace, China | Non-commercial research; commercial licences sold | ResNet / ViT | Highest academic benchmarks | Code is MIT. |
| Tencent TFace | Tencent Youtu Lab, China | Repository Apache-2.0; weights not verified | Various | Not checked | Research platform. |

YuNet (OpenCV Zoo face detector) is MIT-licensed and replaces the InsightFace detector in any permissive stack.

Accuracy gap to note: against AdaFace R100, AuraFace is 0.17 points lower on LFW but about 4 points lower on CFP-FP (pose) and about 2 points lower on AgeDB (age). Selfie-versus-enrolled-reference comparison is closer to the LFW case than selfie-versus-old-ID-portrait. This supports the review's item 6: compare against a live reference captured at proofing, not against the ID portrait.

## PAD models

| Model | Weights licence | Training data | Evidence |
| --- | --- | --- | --- |
| MiniFASNet (Silent-Face-Anti-Spoofing) | Apache-2.0, weights in repository | Not stated upstream | README: TPR 97.8% at FPR 1e-5, unnamed test set. Axon Labs test: APCER 66.4% (paper/replay), 94.2% (3D masks), BPCER 3.1%. Last commit 2020-08-05. |
| facenox face-antispoof-onnx (MiniFASNet retrain) | Apache-2.0 | Not confirmed; evaluated on CelebA-Spoof | README: 98.20% accuracy on 70k+ CelebA-Spoof samples, an in-domain figure. |
| Faceplugin open-source liveness | MIT-0 including weights | Not stated | MobileNetV2, 32 MB. No published evaluation. |
| OpenVINO anti-spoof-mn3 | Not checked | CelebA-Spoof (per Axon Labs) | Axon Labs test: APCER 40.0% / 66.4%, BPCER 56.6%. |
| SeetaFace6 `fas_first` / `fas_second` | As SeetaFace6 | Not stated | No published evaluation. |

In the Axon Labs test the best of six open models (a 2024 challenge Swin V2 entry) still accepted 35.3% of paper and replay attacks and 74.2% of 3D-mask attacks. The article concludes that no open-source model passes iBeta Level 1 or 2 and attributes the gap mainly to training data.

## China-origin options

SeetaFace6 is the only China-origin stack found with an explicit free-commercial-use statement covering comparison and PAD models together; the reasons not to adopt it are in recommendation 3. InsightFace has the strongest open comparison models but restricts its weights to non-commercial research unless licensed. MiniFASNet, already in the proposal, is from Minivision. YuNet is from the OpenCV China team and ships through OpenCV Zoo alongside SFace. Alibaba ModelScope hosts a DAMO RGB liveness model whose licence was not verified.

## Hosting

Inference for 1:1 verification does not need a GPU. A ResNet-100 comparison model is about 65 M parameters and 24 GFLOPs per 112×112 face; SeetaFace reports 57 ms per face for a ResNet-50 on a 2015 desktop CPU, so 100–200 ms for a ResNet-100 on a current server CPU is a reasonable estimate (not measured here). MiniFASNet is about 0.08 GFLOPs.

| Option | Instance (AWS us-east-1, on-demand) | Per hour | Per 730-hour month |
| --- | --- | --- | --- |
| CPU only, 4 vCPU / 8 GiB | c7i.xlarge | $0.1785 | about $130 |
| NVIDIA T4, 16 GB | g4dn.xlarge | $0.526 | about $384 |
| NVIDIA L4, 24 GB | g6.xlarge | $0.805 | about $588 |
| NVIDIA A10G, 24 GB | g5.xlarge | $1.006 | about $734 |

Google Cloud's L4 instance (g2-standard-4) lists at about $516 a month. One-year reserved pricing for c7i.xlarge is about $80 a month. A GPU pays off only at sustained high request volume or for training. Phase 0's cost model should add storage, the evaluation runs and the data-collection effort, which dominate.

## What can be trained

**PAD (recommended).**

- Retrain MiniFASNet with its Apache-2.0 training code, or put a small head on a permissively licensed foundation backbone: DINOv2 (Apache-2.0) or CLIP (MIT repository; its model card lists deployed use as out of scope, so review before relying on it).
- A 2026 benchmark of 24 frozen encoders with linear heads found strong within-dataset PAD performance that does not transfer reliably across datasets, with CLIP ViT-B/32 the best transfer-for-compute trade-off. The practical consequence is that training data must come from the deployment's own capture devices and attack species.
- Compute is small: hours on a single L4 or A10G. Under $50 of rented GPU per run is an estimate, not a quote.

**Comparison (fine-tune only).**

- Fine-tune AuraFace on consented enrolment captures if the harness shows a gap on deployment data.
- Training from scratch is not realistic. Public real-face training sets are restricted to non-commercial research. Microsoft's DigiFace-1M synthetic set is also non-commercial. Other synthetic sets inherit real data: Vec2Face is trained from WebFace4M identities with features from a Glint360K-trained model, and, according to the CemiFace authors, DCFace depends on a model trained on FFHQ, whose terms exclude face recognition use. Synthetic-only models also trail: a 10k-identity Vec2Face model reached 98.87% on LFW but 92.0% averaged over five benchmarks, and the 2026 IJCB synthetic-data competition still reports a gap to real data.

## Limits of this research

- WebFace260M dataset terms were not read from a primary source; the AdaFace licence change makes that moot for AdaFace but not for other WebFace-trained models.
- NIST FRTE 1:1 result tables were not searched for AuraFace, Amazon or Microsoft entries.
- AuraFace pack contents (which detector it bundles) come from a third-party listing, not from inspecting the files.
- The ResNet-100 CPU latency and the training-cost figure are estimates.
- Tencent TFace weights, ModelScope model licences and the OpenVINO anti-spoof-mn3 licence were not verified.
- The Axon Labs benchmark is a vendor publication on private data and has not been reproduced.
- Whether the wallet possession factor can evidence local user verification was not checked against the openWallet contracts.

## Sources

Licences and model facts read directly from repositories on 2026-12-09:

- AdaFace: <https://github.com/mk-minchul/AdaFace> (`LICENSE`, `README.md`; licence commit 7f1dc6a)
- Silent-Face-Anti-Spoofing (MiniFASNet): <https://github.com/minivision-ai/Silent-Face-Anti-Spoofing>
- SeetaFace6: <https://github.com/seetafaceengine/SeetaFace6>
- OpenCV Zoo (YuNet, SFace): <https://github.com/opencv/opencv_zoo>
- facenox face-antispoof-onnx: <https://github.com/facenox/face-antispoof-onnx>
- Faceplugin open-source liveness: <https://github.com/Faceplugin-ltd/Open-Source-Face-Liveness-Detection-SDK>

Web sources:

- AuraFace v1 model card: <https://huggingface.co/fal/AuraFace-v1>
- AuraFace third-party listing (detector note): <https://mixpeek.com/models/auraface-v1.md>
- InsightFace licensing: <https://www.insightface.ai/>
- Tencent TFace: <https://github.com/Tencent/TFace/>
- NIST SP 800-63B-4, authenticators: <https://pages.nist.gov/800-63-4/sp800-63b/authenticators>
- ISO/IEC 30107-3 and laboratory levels: <https://hyperverge.co/blog/iso-pad-level-3-meaning/>
- LFW protocol limits (BLUFR): <https://shengcailiao.github.io/doc/ijcb2014-blufr.pdf>
- Interactive liveness against real-time face swaps: <https://arxiv.org/abs/2610.16417>
- Virtual camera detection: <https://arxiv.org/abs/2512.10653>
- W3C media capture issue 896: <https://github.com/w3c/mediacapture-main/issues/896>
- Axon Labs open-source liveness benchmark: <https://axonlab.ai/best-open-source-face-liveness-detection-models/>
- Foundation models for face PAD, linear-probing benchmark: <https://arxiv.org/abs/2607.26993>
- DINOv2 licence announcement: <https://ai.facebook.com/blog/dinov2-facet-computer-vision-fairness-evaluation/>
- CLIP licence discussion: <https://discuss.huggingface.co/t/question-regarding-clips-model-open-sourceness-and-commerciality/67501>
- DigiFace-1M: <https://github.com/microsoft/DigiFace1M>
- Vec2Face: <https://arxiv.org/html/2409.02979>
- CemiFace (FFHQ and DCFace note): <https://arxiv.org/pdf/2409.18876>
- Synthetic face datasets survey: <https://arxiv.org/pdf/2510.17372>
- IJCB-AFMFR 2026 competition: <https://arxiv.org/html/2607.24422v1>
- ArcFace ResNet-100 size: <https://github.com/cyrusbehr/deeplearningInferenceBenchmarks>
- AWS and Google Cloud GPU prices: <https://massivegrid.com/blog/gpu-server-pricing-2026-dedicated-vs-hourly-cloud/>, <https://idlefy.com/cloud-costs/gpu/>
- AWS c7i.xlarge price: <https://www.economize.cloud/resources/aws/pricing/ec2/c7i.xlarge/>

## Relationships

[Face-factor review](openmfa-face-verification-factor.md) states the issues this note checks. [Implementation plan](openmfa-face-factor-implementation-plan.md) holds the phases this note proposes to adjust. [Verifier boundary](wallet-mfa-verifier-boundary.md) defines the custody rules the model manifest must respect. Nothing here is adopted until an OpenSpec change records it.
