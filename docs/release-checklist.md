# Release readiness

The first version is an alpha. Keep a release private until these checks are
complete and the maintainer chooses to publish it.

- Fresh installation, documented demo and independent forward use succeed.
- Ordinary task queries and overlapping-topic distractors are evaluated; misses
  and irrelevant retrieval remain visible. Capture effort is compared with a
  compact handoff, and fresh host activation is verified separately from copying.
- Any format change preserves old stores explicitly. Unverified legacy receipts
  are never relabeled verified, and no automatic reinitialization erases history.
- Identity, source retention, stale/conflicting evidence, corrections, replay,
  concurrent writes and backup restoration are covered by executable checks.
- Documentation names actual limits and separates tested behavior from claims.
- Review the entire distributable and Git history for private material, personal
  paths, real project records, credentials, hidden files and unlicensed content.
  Automated scans supplement manual review; neither proves absence of secrets.
- CI passes on the declared Python/platform combinations. Host discovery beyond
  the checked environments stays labeled documented or untested.
- Version, license, installation instructions, rollback and source links agree.

After publication, collect small sanitized reproductions and opt-in measured
trials. Revisit research and change only what observed failures or needs justify.
The runtime has no telemetry or automatic upstream synchronization.
