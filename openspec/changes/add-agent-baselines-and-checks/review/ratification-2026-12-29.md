# Decision record

On 2026-12-29 the project owner ratified this proposal for implementation and isolated testing with synthetic agents, owners, services and keys.

**The decision.** The project owner was asked what to do with the openMFA and openWallet proposals, and chose this option:

> Approve both. Record your approval for building and isolated testing, mark both ready; I won't merge

**What was approved.** The baseline and check requirements, with the design as recorded at revision [89dec70](https://github.com/opensoft/openMFA-spec/tree/89dec7017905d86716cdd5217ecaa4ede79dcc67/openspec/changes/add-agent-baselines-and-checks). The same answer approved the matching [openWallet proposal](https://github.com/opensoft/openWallet-spec/tree/58153b0afc86054a5e6954593dd03a9c892337df/openspec/changes/add-lasting-agent-wallet) at `58153b0`. Each project keeps its own decisions and its own release. The commit that adds this record changes no requirement.

**What it covers.** Checks against a stand-in or isolated registry, the test runner, sealed baselines, and a synthetic test set. The ratified possession challenge and receipt stay as they are.

**No signed format is ratified yet.** The formats do not exist. Each one needs the project owner's exact approval once its schema is drafted and tested.

**Still needs a separate decision.** Testing any real agent, connecting a live registry, and who writes, approves and keeps the private questions. Live challenges, setup checks and any use of baselines in decisions are later changes.
