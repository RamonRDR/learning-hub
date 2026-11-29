# LH-03D3-B: AC-27 real consumer verification

[English](integration-qa-ac27.md) · [Português](integration-qa-ac27.pt-BR.md) · [Español](integration-qa-ac27.es.md)

## Specification
Close D3-F002 by running the existing Python synchronizer against the three actual integrated consumer snapshots and their immediate pre-integration parents. Use only the full SHA pairs fixed in the separate AC-27 workflow. Do not change the consumer repositories, canonical paths, releases, tags, pins, catalog, engine or required offline CI.

## Plan and tasks
1. Review the six full commit IDs against the D2 closure records and confirm the parent relationship and six-path scope.
2. Check out the registry and the two pinned consumer revisions in disjoint directories with read-only permissions and no persisted credentials. Execute only registry code.
3. Verify clean exact HEADs; inventory all regular files by SHA-256 and executable bit, excluding Git metadata. The integrated checkout must pass the real CLI check; the legacy checkout must report exactly six drift paths and remain unchanged.
4. Copy the legacy checkout to a temporary directory without Git metadata. Run the real CLI with explicit write, require exactly six changes and complete file inventory equality to the integrated checkout. Check again, write again, require no drift or mutation. Recheck originals and HEADs.
5. Require three successful matrix jobs, native Registry quality, exact-head Codex Review, independent final audit, explicit squash and post-merge CI. Record evidence; D3-C visual QA remains separate.

## Acceptance
AC27-01 exact clean pins; AC27-02 current check PASS; AC27-03 legacy read-only check reports six paths; AC27-04 write only in disposable copy; AC27-05 full-tree equality; AC27-06 repeat check/write idempotent; AC27-07 originals unchanged; AC27-08 all three jobs and independent gates pass. Fail closed on any mismatch. Network acquisition is isolated, not part of the offline synchronizer or required Registry quality; a successful historical run is evidence for its fixed snapshots only. Update pins through reviewed PR, never floating main. No new release/deployment. Rollback by reviewed revert PR.

[ADR 0004](adr/0004-pinned-consumer-qa.md) · [Synchronization](synchronization.md)
