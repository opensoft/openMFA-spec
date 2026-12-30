## Purpose

Define how openMFA checks an agent for a named service and signs a short-lived result that states what was and was not checked.

## ADDED Requirements

### Requirement: Checks requested by a trusted registry

openMFA SHALL run a check only for an authenticated registry that its operator has configured. Each check SHALL carry the agent ID that was presented and SHALL name one service, the service's own reference and one level. The first version SHALL offer levels 1 and 2 only. An unsupported level SHALL be refused, and openMFA SHALL NOT substitute another.

#### Scenario: No registry is configured

- **WHEN** any caller requests a check and openMFA has no configured registry
- **THEN** the check is refused

#### Scenario: A live challenge is requested

- **WHEN** a check asks for level 3 or level 4
- **THEN** openMFA refuses it as unsupported and signs no result for a lower level

### Requirement: Genuine ID and key

openMFA SHALL verify the agent ID's signature against the issuer key configured for that registry. It SHALL then send a new ratified possession challenge that names the registry as caller, the service as audience and the agent as subject. When the registry needs a check for itself, it SHALL be both caller and audience. openMFA SHALL send the complete challenge, never only its digest, so that the agent's wallet can see which service it names. The signature SHALL verify with an unexpired and unrevoked key from the registry's record. openMFA SHALL accept a key reference from the agent and SHALL NOT accept a key.

#### Scenario: An ID is copied without its key

- **WHEN** a caller presents a genuine agent ID and cannot sign the challenge with a recorded key
- **THEN** the check is refused at every level

#### Scenario: The wallet needs to see the service

- **WHEN** openMFA sends a challenge to an agent
- **THEN** the agent's wallet receives every field of it, including the service's name

#### Scenario: An ID names another issuer

- **WHEN** the ID's signature does not verify with the key configured for the requesting registry
- **THEN** the check is refused before any challenge is sent

#### Scenario: An answer was meant for another service

- **WHEN** the agent returns a signature over a challenge that names a different service or was already used
- **THEN** the check is refused

### Requirement: Status read after the key check

openMFA SHALL ask the registry for a signed status statement only after the key check succeeds. The request SHALL carry a new random value and the statement SHALL repeat it. The statement SHALL cover the same agent ID and key and SHALL say whether the ID is active, whether the key can still be used, whether the key belongs to the signed-out copy and whether the owner's reports are overdue. openMFA SHALL NOT use an earlier statement.

#### Scenario: An ID is suspended during a check

- **WHEN** the registry commits a suspension after the challenge is sent and before it answers the status request
- **THEN** the check is refused at every level

#### Scenario: An old statement is replayed

- **WHEN** a status statement carries a different random value, agent ID or key
- **THEN** openMFA refuses the check

#### Scenario: The registry does not answer

- **WHEN** no valid status statement arrives in time
- **THEN** the check ends without a signed result

### Requirement: Passed, unknown or refused

A check SHALL end as passed, unknown or refused. Level 1 SHALL pass when the ID is genuine, the key answers and the registry states that the ID is active and the key can still be used. Level 2 SHALL also require the key of the signed-out copy. When those are met but the owner's reports are overdue, level 2 SHALL end as unknown. Every other case SHALL be refused.

#### Scenario: An older copy asks at each level

- **WHEN** an earlier copy answers with a copy key that has not expired and a newer sign-out is current
- **THEN** level 1 can pass and level 2 is refused

#### Scenario: The owner's reports are overdue

- **WHEN** the registry states that the ID is active and the owner's reports are overdue
- **THEN** level 2 ends as unknown and is never reported as passed

### Requirement: Signed check result

openMFA SHALL sign a result only when a check ends as passed or unknown. The result SHALL name the outcome, the level, the service, the service's own reference, the registry, the agent's name and full number, the time and the expiry. It SHALL list each check performed with its outcome, whether openMFA checked it or the registry stated it, and each check not performed. It SHALL expire within 60 seconds and no later than the status statement, the agent's key, the agent ID or openMFA's signing key. It SHALL contain no baseline, score, question or answer.

#### Scenario: Level 1 passes

- **WHEN** a level 1 check passes
- **THEN** the result lists the active ID as stated by the registry, and sign-out, setup and live behavior as not checked

#### Scenario: A check is refused

- **WHEN** a check is refused for any reason
- **THEN** openMFA returns a fixed refusal to the registry and signs no result

#### Scenario: A result reaches the wrong service

- **WHEN** a service receives a result that names another service, carries a reference it did not send, or has expired
- **THEN** the service can detect this from the signed result alone and reject it

### Requirement: One outcome for each check

Repeating the same check request SHALL return the stored outcome without extending its expiry. A changed request under the same reference SHALL be refused. A result that has expired SHALL NOT be renewed.

#### Scenario: The reply is lost

- **WHEN** the registry repeats a check request after openMFA signed its result
- **THEN** openMFA returns the same result with its original expiry

### Requirement: The ratified receipt stays unchanged

The check result SHALL be a separate signed record with its own profile name and signing context. The ratified challenge and receipt SHALL keep their exact fields and meaning. Neither record SHALL be accepted in place of the other.

#### Scenario: A check result is offered as a receipt

- **WHEN** a check result is presented where a possession receipt is required, or the reverse
- **THEN** it is refused

### Requirement: A result is not permission

A check result SHALL NOT state or imply human approval, multi-factor authentication, safety, skill or permission. openMFA SHALL NOT change an agent's status because of a check.

#### Scenario: A service treats a pass as approval

- **WHEN** an agent with a passed level 2 result asks a service to act
- **THEN** the result contains nothing that grants the request, and the service decides under its own rules
