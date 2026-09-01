# Beta V2 Branch-Agent Rules

These instructions apply to every agent working anywhere in this repository.
They supplement `CODEX.md`; safety rules in either file remain mandatory.

## Required reading before work

Before inspecting, editing, building, or testing a Beta V2 branch, read:

1. `CODEX.md`
2. `00_project_docs/BETA_RELEASE_UPDATER_PACKAGE_SAFETY_GATE.md`
3. `00_project_docs/BETA_2_GATE_EXECUTION_ORDER.md`
4. `00_project_docs/BETA_2_RELEASE_CHECKLIST.md`
5. The work record for the assigned original gate, when one exists
6. The latest relevant entries in `00_project_docs/PROGRESS.md`

The updater/package safety gate applies to every present and future beta, not
only Beta V2. Before compiling or packaging any artifact intended for a public
release, public tester, updater catalogue, or mirror, record the gate
document's commit and SHA-256 using its acknowledgement template. An absent
acknowledgement is release-blocking.

Do not infer acceptance from a branch name, old checked box, artifact filename,
or successful offline build. The execution-order document defines current
priority and status.

Priority labels may be reassigned as work is reordered. Branch names, existing
worktree directory names, and historical progress entries keep their original
identifiers; always use the current label in the execution-order table for new
handoffs, builds, and status reports.

## One agent, one branch, one worktree

Every writing agent must have its own Git worktree and its own branch. Opening
another tab on the same directory is not isolation.

An agent must:

- confirm `pwd`, `git status --short --branch`, and `git worktree list` before
  editing;
- work only in the worktree path assigned to it;
- remain on the assigned branch;
- treat all pre-existing modified and untracked files as user or another
  agent's work;
- stop and report the collision if its branch or worktree is already owned by
  another active agent.

An agent must not:

- switch branches in another agent's worktree;
- edit files through another worktree's path;
- stash, reset, clean, restore, delete, move, or overwrite another agent's work;
- rewrite shared branch history, force-push, or delete a branch/worktree;
- merge into `main`, tag, publish, or mark a final pass unless assigned as the
  integration owner;
- copy an artifact from another worktree and present it as its own build.

## Creating an isolated worktree

Create worktrees as siblings of the repository so generated files remain
separate. From a terminal, substitute the priority label and existing branch:

```sh
repo='/Users/bryce/Developer/GitHub/RockBox Y2/y2-rbox'
worktrees='/Users/bryce/Developer/GitHub/RockBox Y2/agent-worktrees'
mkdir -p "$worktrees"
git -C "$repo" worktree add \
  "$worktrees/P02-centre-button-wake" \
  beta2/10-centre-button-wake
```

Then open the new agent/tab with its working directory set to that exact new
path. Do not ask the agent to check out a different branch after launch.

`beta2/08-pictureflow-cache-artwork` is already checked out in the primary
repository worktree. `beta2/07-bluetooth-stock-ui` already has a separate
worktree. `git worktree list` is authoritative because these locations may
change.

## Parallel-work boundary

Agents on later priorities may perform source analysis, implementation, unit or
offline validation, and documentation in parallel. They must label resulting
packages as provisional when an earlier priority is not yet accepted.

Only the integration owner may advance the accepted baseline. Physical
acceptance remains sequential in P01–P18 order. Before physical acceptance, a
later branch must incorporate the latest accepted baseline, rebuild its exact
candidate, and rerun all affected validators.

No two agents may concurrently:

- operate on the physical Y2;
- run a flasher, writer, updater, recovery, or device-connection workflow;
- write to the same removable SD card or evidence directory;
- use the same build-output directory;
- regenerate the same manifest or named artifact;
- edit the shared external `y2-rbox-toolchains` directory.

If a build script writes outside its worktree or uses a fixed shared output
path, the agent must stop and isolate that output before running it.

## Mandatory main-baseline check before a test build

Every new physical-test candidate must contain the integration owner's latest
local `main` commit. Before building, record both commits and run:

```sh
git rev-parse HEAD
git rev-parse main
git merge-base --is-ancestor main HEAD
```

The final command must exit `0`. If it does not, stop and ask the integration
owner to merge the latest `main` into the branch. Do not build or reuse a
physical-test candidate from the older branch state. If `main` advances after a
candidate is built, that candidate is superseded until rebuilt from the new
baseline and all affected validators pass again.

A post-build `main` advance may be classified as documentation-only by the
integration owner without superseding the exact candidate. The owner must audit
and record the complete changed-file list and prove that the advance changes
only human-readable documentation, agent instructions, or text evidence. It
must not change source, scripts, configuration, manifests, submodule pointers,
firmware inputs, generated payloads, validators, or artifact-lock data. Any
uncertain or non-documentation delta supersedes the candidate normally. This
exception prevents the act of recording a completed build from invalidating
that same byte-locked build; it does not permit feature work to bypass the
latest accepted runtime baseline.

Git ancestry alone does not prove firmware lineage. Before building, read
`config/y2-beta2-current-accepted-baseline.json`, verify the exact accepted
package SHA-256 used as the firmware input, and record that hash in the branch
handoff and candidate manifest. Any older package named as an integrated or
baseline build is superseded unless the lock explicitly identifies it.

When a feature branch and `main` point the Rockbox submodule at different
commits, do not resolve the conflict by choosing either pointer wholesale.
Integrate the feature changes onto the accepted-baseline submodule commit and
prove that both the accepted fixes and the new feature remain present.

## Integration ownership

The integration owner is the only agent allowed to:

- merge an accepted priority into local `main`;
- merge the latest accepted `main` into a feature branch;
- resolve cross-branch conflicts;
- update a gate from focused pass to final pass;
- create the next physically testable integrated package;
- update final hashes and release approval state.

Feature agents must not merge `main` into their branch merely to make a branch
look current. They should report the exact base commit and let the integration
owner choose a non-destructive merge strategy after reviewing the delta.

## Required branch handoff

Before declaring its task complete, every branch agent must record:

- priority label, original gate number, branch name, and worktree path;
- base commit and final commit;
- files changed and why;
- validators/tests run with exact results;
- artifact names and SHA-256 hashes, if any;
- what was physically tested and what was not;
- known failures, superseded candidates, and remaining work;
- whether the branch is safe to integrate or is provisional behind an earlier
  priority.

The handoff must use the status terms in
`00_project_docs/BETA_2_GATE_EXECUTION_ORDER.md`. “Built,” “works,” or “passed”
without the focused/final distinction is not sufficient.

## Device safety

Repository work does not authorize device access. No agent may flash, write,
erase, format, unlock, or otherwise modify the Y2 without explicit user
approval for that exact physical step and the verified recovery path required
by `CODEX.md`. One operator session owns the device at a time.
