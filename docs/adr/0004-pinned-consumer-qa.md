# ADR 0004: Isolated pinned consumer QA

[English](0004-pinned-consumer-qa.md) · [Português](0004-pinned-consumer-qa.pt-BR.md) · [Español](0004-pinned-consumer-qa.es.md)

Decision: add a separate, read-only, narrowly triggered GitHub Actions matrix for AC-27. Fetch only fixed reviewed consumer snapshots and their pre-integration parents, use a disposable copy for write, compare the full file inventory, and keep the existing offline engine and required CI unchanged. This is a controlled evidence acquisition layer, not automatic synchronization or a floating-main gate. Alternatives rejected: writing consumers remotely, trusting fixture-only evidence, changing release/pin history, or making the required offline CI depend on remote checkouts. Consequences: network failure blocks AC-27 evidence, not offline registry checks; pin changes require independent review. No credentials persisted, consumer code executed, or deployments. Rollback by reviewed revert PR.

[ADR 0003](0003-consumer-synchronization.md) · [Specification](../integration-qa-ac27.md)
