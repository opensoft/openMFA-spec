# Delivery sequence

The project owner [ratified the proposal](review/ratification-2026-12-29.md) on 2026-12-29 for implementation and isolated testing with synthetic agents. One Speckit feature owns the detailed task list. This file tracks the decisions and what that feature must show.

## 1. Settle the decisions

- [x] 1.1 Review the recommended choices in the [design](design.md) and record each as accepted, changed or rejected. All were accepted on 2026-12-28.
- [ ] 1.2 Decide who may write, read and release the private questions, and where they are kept.
- [x] 1.3 Agree with openAgent on the agent ID format and the status statement format. The project owner ratified [both](https://github.com/opensoft/openAgent-spec/blob/263576a8c75ba1e570bc44b1bec5766acadb8c9b/openspec/changes/add-agent-id-registry/formats.md) on 2026-12-29. The rest is settled: openAgent [approved](https://github.com/opensoft/openAgent-spec/blob/74f303d31c1ee3f560592baf210a704d3ec05adb/openspec/changes/add-agent-id-registry/alignment.md) the service's reference and reading status after the key check on 2026-12-29.
- [x] 1.4 Agree with openWallet on main keys, copy keys and the rule that a wallet signs only for the service its agent contacted. [Approved there](https://github.com/opensoft/openWallet-spec/tree/58153b0afc86054a5e6954593dd03a9c892337df/openspec/changes/add-lasting-agent-wallet) on 2026-12-29. The format of signed test answers belongs to 2.1.
- [x] 1.5 Record the owner's ratification, including which signed formats it covers. See the [decision record](review/ratification-2026-12-29.md). It covers none. A [later record](review/ratification-formats-2026-12-29.md) ratifies the four new formats.

## 2. Hand over to one implementation feature

- [ ] 2.1 Create the paired spec and code feature. Draft the schemas for the baseline header, the signed test answer and the check result with structural tests, agree on the test answer with openWallet, and keep the ratified schemas byte for byte. The [formats](formats.md) are ratified and have structural tests. The code feature is not started.
- [ ] 2.2 Build checks first, against a stand-in registry. Cover both levels, every refusal, a suspension during the check and a lost reply.
- [ ] 2.3 Build the test runner and baselines with synthetic agents. Cover early stops, declined questions, swapped and altered baselines, deletion, and both key changes.
- [ ] 2.4 Measure how much a synthetic agent's answers vary between runs. Choose the number of repeats from that and record the method.
- [ ] 2.5 Verify that no question, answer or baseline content appears in a repository, log, error or result.
- [ ] 2.6 Record isolated evidence separately from any claim about real agents.

## 3. Ask for separate decisions

- [ ] 3.1 Request approval before testing any real agent or connecting a live registry.
- [ ] 3.2 Propose live challenges, setup checks and the use of baselines in decisions as later changes, with measured error rates.
