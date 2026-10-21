# Release readiness

**Publication on hold.** Development version: **0.1.0a5**. The earlier 0.1.0a4
draft/tag is retained unchanged as historical source; its draft is marked on hold.
New field-derived failure checks and their limits must be reviewed before choosing
a new release candidate. This checklist records preparation while the repository
is private. Publication is a separate maintainer decision after reviewing the exact
candidate and release notes.

## What is ready

- [x] Project-local installation preserves instructions and refuses overwrites.
  The installed ledger demo runs without this checkout.
- [x] Default workflow uses existing project files. The README has an isolated
  two-session sample, target-project guidance and a visible recurring-use step.
- [x] Real fresh Codex workflows are tested; installation, source consultation,
  normal procedure use and observed outcomes are distinguished.
- [x] Original comparison and negative results are retained. The map matched the
  ledger with less observed effort. No superiority or productivity gain is claimed.
- [x] Retrieval misses and irrelevant matches remain visible; capture/upkeep and
  backup-copy costs are reported rather than hidden behind passing tests.
- [x] Schema 2 is unchanged; legacy stores remain read-only. No reinitialization,
  migration or writable restore promotion is performed. Rollback is documented.
- [x] Source retention, changed/conflicting evidence, corrections, replay,
  concurrent writes and historical recovery have executable checks.
- [x] Root/bundled MIT license, version, commands and source links agree.

See [validation](validation.md), [comparison](multi-session-comparison.md),
[compatibility](compatibility.md) and [alpha release notes](alpha-release-notes.md).
The runtime is optional; no new feature is needed to offer this scoped alpha.

## Verify for the exact release commit

Before publishing, the maintainer's release record must name the candidate SHA
and retain evidence for these gates. An earlier pass does not certify a later diff.

- Review every tracked distributable file and all Git history becoming public for
  private material, personal paths, records, credentials, hidden files and rights.
  Scan the source archive as well as the working tree/history. Automated scans
  supplement review; neither proves absence of every possible secret.
- Confirm remote CI for that SHA on Ubuntu Python 3.10/3.14 and macOS Python 3.12.
  Check a fresh clone, the demo, skill format and local documentation links.
- Bind the draft prerelease tag to that SHA and review its actual notes. Verify
  the repository is still private and that the draft is unpublished.

## Deliberate publication

After approval, verify the candidate has not changed, make the repository public,
validate unauthenticated clone/install from that public source, and publish the
reviewed draft as an **alpha prerelease**. The experimental-alpha label applies
before and after publication. Do not automatically send announcements or contact
prospective users.

Authenticated Claude use, unfamiliar humans returning across independent projects,
net productivity, long-term retention and demand remain unproved. Disclose those
limits; they are not promises made by this alpha or prerequisites for inviting
opt-in testing. Keep the same simple-map baseline for future claims. Proposed
larger-launch targets in the adoption plan are future evidence, not current users.

After publication, collect small synthetic reproductions and opt-in measured
trials. Change what observed failures justify. No telemetry, background learning,
automatic upstream synchronization or permanent model training is included.
