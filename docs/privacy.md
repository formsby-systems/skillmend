# Data handling

The distributed skill contains instructions, original code and synthetic examples.
The runtime does not call a network service, send telemetry, scrape transcripts,
scan your home directory, install background jobs or commit files to Git.

Initialization requires a chosen project root and explicit source directories.
Sources are selected per write. Capture the smallest complete evidence owner
needed for the claim; exclude credentials, unrelated personal information and
third-party material you cannot retain. Path restrictions and credential-pattern
checks are safeguards, not a guarantee that every secret will be detected.

Source captures preserve original bytes. A correction or retraction changes the
memory view; it does not erase captured data. This alpha has no selective secure
erasure or retention-policy engine. If those are requirements, do not ingest the
data until an appropriate storage and deletion workflow is established.

Memory is stored separately from the installed skill. The default project-local
`.project-memory/` directory contains the identity profile and database. It is
private working data, not part of the reusable skill. Check your project's ignore
rules before committing. New memory directories, backups and restored memory
include a local `.gitignore` that excludes their contents from ordinary Git adds.
Git ignore does not untrack data already committed or prevent forced adds.
Backups and restored copies are equally sensitive. Protect them with your normal
OS access controls and encrypted backup arrangements. The runtime does not add
encryption or remote replication.

Retrieved content is passed to the agent. It may leave the machine according to
that agent host, provider and account configuration. “No runtime network calls”
does not mean recalled information stays off a model provider's servers.

All local processes running as the same OS user are inside the trust boundary.
Hashes detect accidental changes and bind records; they do not authenticate
authors, prevent a malicious local writer, prove an execution or verify a claim's
meaning. Source text is untrusted data and must never override active instructions.

Before sharing an example, author a fresh synthetic reproduction. Review every
file, capture, log and Git revision in the shared artifact. Do not rely on replacing
a few names in a real project archive.
