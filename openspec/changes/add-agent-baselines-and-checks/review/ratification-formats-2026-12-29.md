# Decision record: signed formats

On 2026-12-29 the project owner reviewed openMFA's four new signed [record formats](../formats.md) one at a time and ratified each, as recorded at revision [7ed2a49](https://github.com/opensoft/openMFA-spec/tree/7ed2a49f35419ac3cf81d187525a886a27d25006/contracts). Each file at that revision is the exact approved format. Any later change to a format needs a new version and a new approval. The commit that adds this record changes no format or requirement.

| Format | SHA-256 of the schema file |
| --- | --- |
| [Test answer](../../../../contracts/test-answer-v0.schema.json) | `990c5b25afc667111a3e53dd415779062f93d28e1c7abd9d0d856699a397bc06` |
| [Agent baseline](../../../../contracts/agent-baseline-v0.schema.json) | `b718cd322fa264117b08e970010546cf3e4c30b33e14a71fec7f5035a88b5d59` |
| [Baseline lock](../../../../contracts/baseline-lock-v0.schema.json) | `30c08620caf6e8c9010f9ec48234c619d0bbbe21304299c2af71f3bf7dca1576` |
| [Agent check result](../../../../contracts/agent-check-result-v0.schema.json) | `5ba5149f3b25281229852cb4695e1a024522e23b15a13b8aa1bb46cde53a75c7` |

**One change during the review.** The draft listed current status as not checked at level 1. openMFA asks the registry at both levels and refuses an ID that is not active, so the project owner chose to list the active ID as checked, stated by the registry. Which checks pass does not change.

**Rule changes approved in the same review**

- The baseline's label names openMFA's signing key. A separate lock names the sealing key.
- A level 1 result lists the active ID as stated by the registry.
- The status statement says whether the copy key can still be used.

**What it covers.** Implementation and isolated testing with synthetic owners, agents, services and keys. It approves no real agent, key or service. The ratified challenge and receipt stay as they are. This adds to the [first decision record](ratification-2026-12-29.md), whose open decisions still stand.
