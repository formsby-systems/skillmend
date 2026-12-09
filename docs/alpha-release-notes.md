> Historical 0.1.0a4 candidate notes. The repository is public as an experimental
> alpha source (December 2026); no new release has been cut. This page is not a
> new release approval.

# Skillmend 0.1.0a4 alpha

Project learning for coding agents: turn an observed result into a tested,
reversible project procedure and check whether a later session actually uses it.

## Start small

Use the existing project map and original evidence. The alpha supplies a short
Agent Skills workflow, Codex/Claude project installers and a two-session synthetic
walkthrough. It changes no host configuration, starts no background process and
initializes no memory store on installation. The technical invocation remains
`$project-memory` in Codex or `/project-memory` in Claude Code.

For projects that need retained source bytes and audit history, the optional
standard-library SQLite ledger supports changed-byte warnings, append-only
corrections, consultation/result bindings and read-only historical recovery.
It requires Linux/macOS and Python 3.10+ with sqlite3. The installed demo works
without the repository checkout. Existing instruction owners keep their authority.

## Evidence and limits

A nine-session, three-method synthetic comparison found equal accepted work and
later procedure use for the map, ledger workflow and existing learning skills.
The map used less observed session effort. A later map-first regression retake
passed but did not establish incremental skill value. All negative results and
redistributable inputs remain available in the repository.

The software suite has 57 tests. Real Codex fresh-session workflows are exercised;
Claude format, installer and runtime checks are separate from its deferred
authenticated session. Lexical ledger retrieval misses some relevant paraphrases
and returns some weak matches. This is external project memory, not model training,
a guarantee of permanent mistake prevention, or proven superiority over other tools.

## Upgrade and feedback

Keep earlier installed code outside host discovery before upgrading; the installer
refuses overwrites. Restore that code to roll back. Schema 2 is unchanged, schema-1
stores remain read-only, and no data migration or deletion is performed. Follow
`docs/compatibility.md` before using existing memory.

Try the README's two-session sample, then one eligible task in your own project.
Useful feedback includes setup friction, missed procedure use, wrong advice,
accepted work, total upkeep and a simple-map baseline. Report only fresh synthetic
reproductions; do not upload private project notes, captures or databases.
