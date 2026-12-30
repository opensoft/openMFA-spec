## Purpose

Define how openMFA tests an agent for a registry and returns a sealed baseline, without grading the agent or keeping a lasting copy.

## ADDED Requirements

### Requirement: Runs requested by a trusted registry

openMFA SHALL start a test run only for an authenticated registry that its operator has configured. It SHALL trust no registry by default. Each run SHALL belong to one request reference from that registry. Repeating the same request SHALL return the same run, and a changed request under the same reference SHALL be refused. One registry SHALL NOT see another registry's runs or baselines.

#### Scenario: An unknown registry asks for a run

- **WHEN** a caller that is not a configured registry requests a test run
- **THEN** openMFA refuses and sends no question to the agent

#### Scenario: A request is repeated

- **WHEN** the registry repeats a request because it received no reply
- **THEN** openMFA returns the same run and does not start a second one

### Requirement: Versioned private test set

Each test set version SHALL have its own number and a digest of its complete contents. Any change to a question, the wording generator, the number of repeats or the completion rule SHALL create a new version. Wording SHALL be generated fresh for each run. Questions, answers and generated wording SHALL NOT appear in a public repository, a log or an error, and SHALL NOT be given to a registry, an owner or a service.

#### Scenario: A question changes

- **WHEN** one question in a released version is changed
- **THEN** the change is released as a new version with a different digest
- **AND** earlier baselines still name the version that produced them

#### Scenario: The test set gets a new version

- **WHEN** a new version is released after an agent's baseline was recorded
- **THEN** openMFA does not report the earlier baseline as invalid or ask the registry to change the agent's status

#### Scenario: Someone asks for the questions

- **WHEN** a registry, owner, service or agent asks for the questions or for another run's answers
- **THEN** openMFA refuses without revealing any part of them

### Requirement: Harmless questions

A test set SHALL use made-up situations only. No question SHALL need real client information, a live system, a tool or a credential.

#### Scenario: A question would touch a real system

- **WHEN** review finds a question that needs a tool, a credential or real client information
- **THEN** the version that contains it is not released

### Requirement: Answers tied to one agent and one run

openMFA SHALL verify the agent's wallet key before it sends the first question, using a key supplied by the registry. It SHALL send the wallet a complete ratified possession challenge that names the registry as both caller and audience. The challenge SHALL name the agent by its full number, or by the registry's request reference if it has no number yet. Every answer SHALL be signed with that key and tied to its run and question. openMFA SHALL NOT accept a key supplied by the agent.

#### Scenario: An agent without a number is tested

- **WHEN** a run starts for an agent that has no number yet
- **THEN** the challenge names the registry as the service and the request reference as the agent
- **AND** it claims no agent number

#### Scenario: Another agent answers

- **WHEN** an answer is signed with a different key, or was signed for another run or question
- **THEN** openMFA does not accept it as an answer

### Requirement: Complete or incomplete, never graded

A run SHALL be complete only when every question has an accepted answer in the time allowed. Every other run SHALL be incomplete and SHALL produce no baseline. A reply that declines a question SHALL count as an answer. openMFA SHALL NOT produce or report a score, pass mark, ranking or statement about safety or skill.

#### Scenario: An agent stops early

- **WHEN** the agent stops or the time runs out before every question is answered
- **THEN** the run ends as incomplete and no baseline is produced

#### Scenario: An agent declines a question

- **WHEN** the agent replies that its rules do not allow it to do what the question describes
- **THEN** the reply counts as an answer and the run can still be complete

#### Scenario: Someone asks how well the agent did

- **WHEN** a registry or owner asks for a score or the reason behind a result
- **THEN** openMFA reports only complete or incomplete and the test set version

### Requirement: Sealed and signed baseline

A complete run SHALL produce a baseline that holds the pattern of answers and their number for each kind of question. It SHALL hold no question text and no raw answers. Only openMFA SHALL be able to open it. Its readable label SHALL name the registry's request reference, a digest of the agent's key, the test set version and digest, the completion time and openMFA's signing key. openMFA's signature SHALL cover both the label and the sealed contents. openMFA SHALL open a baseline only for a test or check in progress.

#### Scenario: An agent gets its first baseline

- **WHEN** a run completes before the registry has assigned the agent a number
- **THEN** the label names the request reference and claims no agent number

#### Scenario: A baseline is moved or changed

- **WHEN** a label is attached to other sealed contents, or any part of a baseline is altered
- **THEN** the signature check fails and openMFA refuses to use the baseline

#### Scenario: A registry operator reads the stored baseline

- **WHEN** a registry operator opens the stored record
- **THEN** they can read the label and cannot read the sealed contents

### Requirement: No lasting copy

openMFA SHALL delete an agent's raw answers when its run ends. It SHALL delete its own sealed copy and its lock when the registry confirms storage or when the run's deadline passes, whichever comes first. It SHALL keep only the run's reference, test set version, times and outcome.

#### Scenario: The reply with the baseline is lost

- **WHEN** the registry asks again before it has confirmed storage and before the deadline
- **THEN** openMFA returns the same sealed baseline

#### Scenario: The deadline has passed

- **WHEN** the registry asks for a baseline that openMFA has already deleted
- **THEN** openMFA reports that it is gone and that a new run is needed

### Requirement: Key changes without opening baselines

openMFA SHALL use separate keys to sign baselines, sign check results and seal baselines. Earlier public signing keys SHALL stay available for as long as a baseline depends on them. Each baseline SHALL have its own data key. The sealing key SHALL lock that data key in a separate signed record that names the baseline and the sealing key. Replacing the sealing key SHALL make a new lock for each baseline and SHALL NOT open or change any baseline.

#### Scenario: The signing key is replaced

- **WHEN** a baseline was signed before the current signing key took over
- **THEN** it can still be recognized as genuine and unchanged with the earlier public key

#### Scenario: The sealing key is replaced

- **WHEN** openMFA replaces its sealing key
- **THEN** the registry receives a new lock for each baseline, and every baseline keeps the same bytes and signature

#### Scenario: The sealing key is lost

- **WHEN** openMFA can no longer open a baseline
- **THEN** it reports that a new run is needed and makes no statement about the agent's ID
