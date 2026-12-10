# Delegated Reviews

## Roles and Responsibilities

- **Author:** Creator of changeset. (For code, designs, proposals, etc....)
    - Produces review packets.
    - Addresses findings with fixups.
    - Prepares commit stack for merge.
- **Tier-1 Reviewer:** First-pass reviewer and technical gate with approve-or-block disposition.
    - Covers the whole change: design, correctness, validation evidence, and commit structure.
    - Produces a coverage ledger — what was inspected, at what tip, with what evidence, what was not verified.
    - Usually a Reviewer General. A large project may have specialized reviewers (e.g., Frontend Reviewer, Data Models Reviewer, etc...).
    - Except for cross-functional work, a tier-1 review goes to the designated tier-1 reviewer for Author's lane, area, project, or team.
- **Tier-2 Reviewer:** Second gate per blast radius, independent architecture/security verdict.
    - Engaged only after tier-1 approval on an explicit trigger.
    - Usually an Advisor.
- **Integrator:** Accepts the **approved, cleaned** commit stack for merge.
    - Checks that the branch is based on the current `<local-integration-base>`.
    - Checks that the merge can proceed without conflict.
    - Checks that human merge/push policy is respected.
    - Does **not** perform a technical review of the change content, except for merge conflict avoidance.
    - Usually a Coordinator. A large project may have multiple integration tiers with tech leads (e.g., Backend Tech Lead, Chief Cartographer, etc...) under a Coordinator.
- **Operator:** Human operator for your session.
    - Performs pre-reviews of proposals.
    - Arbitrates deviations from the review process and exit conditions for long review cycles.

The same person may wear more than one role only when the project explicitly allows it. Do not treat "send to integrator for merge" as another round of code review.

## Per-Role Procedures

### Author

0. If changeset is for a proposal, then present to the **operator** for pre-review.
   Implementations do not need to be presented to the operator, unless explicitly requested by the operator.
   All relevant validations should be run on implementations and proposals before submitting for review.

1. Create hash-stable private review commits. Rebase only if the stack is private and unreviewed.
2. Send Review Request Packet to the Tier-1 Reviewer **only**. (I.e., no carbon-copy to Integrator or Tier-2 Reviewer.)
3. Address findings with `fixup!` commits. (Use first-class follow-up commits only in exceptional circumstances. See "Commit Guidance" section.)
4. Repeat steps 2 and 3 until Tier-1 Reviewer approves or an operator escalation condition is triggered. (See "Operator Escalation" section.)

If a criterion for tier-2 escalation is satisfied, then continue with step 5. (See "Tier-2 Escalation" section.)
If no criteria for tier-2 escalation are satisfied, then skip to step 8.

5. Send Review Request Packet to the Tier-2 Reviewer **only**. (I.e., no carbon-copy to Integrator or Tier-1 Reviewer.)
6. Address findings with `fixup!` commits. (Use first-class follow-up commits only in exceptional circumstances. See "Commit Guidance" section.)
7. Repeat steps 5 and 6 until Tier-2 Reviewer approves or an operator escalation condition is triggered. (See "Operator Escalation" section.)

8. Squash fixups onto an appropriate base. (See "Rebase Guidance" section.)
9. Present the cleaned commit stack to Integrator for merge with the post-squash hash and equivalence proof. (See "Refresh an approved stack".)

### Reviewer

0. Confirm the packet names you as the active reviewer and the exact tip under review.
   If the packet is misaddressed or the tip is stale, then route it back to the author without starting review.

#### Tier-1 Reviewer

1. Thoroughly review the whole changeset: design, correctness, validation evidence, and commit structure.
2. Send Review Response Packet to the Author **only**. (I.e., no carbon-copy to Integrator or Tier-2 Reviewer.)
3. Repeat steps 1 and 2 until approval or an operator escalation condition is triggered. (See "Operator Escalation" section.)
4. If final reviewer, then notify Integrator of approval at the pre-squash tip hash.

#### Tier-2 Reviewer

1. Counter-check the Tier-1-approved commit stack on architecture and security; do not repeat the tier-1 review.
   May include additional observations beyond purview, but they should be indicated as such.
2. Send Review Response Packet to the Author **only**. (I.e., no carbon-copy to Integrator or Tier-1 Reviewer.)
3. Repeat steps 1 and 2 until approval or an operator escalation condition is triggered. (See "Operator Escalation" section.)
4. If final reviewer, then notify Integrator of approval at the pre-squash tip hash.

### Integrator

0. Confirm the Merge Request Packet names every engaged tier with approval. (Contents under "Merge Request Packet".)
   Before counting an approval, verify the issuing seat identity, the review scope, and the exact-tip receipt. For a squashed private stack, verify the post-squash tip against the pre-squash approval tip using the equivalence proof. (See "Refresh an approved stack".) Confirm each tier's approved tip and scope plus the persistence assessment for each intervening change.
   If fixups are still present on a private stack, then send it back to the Author to fold before merge. (See "Commit Guidance".)
   If the tip under review is itself published or consumed downstream (another checkout or branch uses it as a base), then hold the Merge Request Packet and route to the Author and project policy with hashes preserved; never rewrite it to fold. (See "Classify history before synchronizing".)

1. Fetch the approved work from Author's repository by filesystem path. (See "Merge Request Packet".)
   Verify FETCH_HEAD equals the Merge Request Packet tip hash; on mismatch, stop and route back to Author.
2. Confirm the fetched stack is based on the current `<local-integration-base>`. (See "Rebase Guidance".)
   If the base advanced on a private stack, then refuse the Merge Request Packet and route Author to rebase first; an equivalent stack may return as a refreshed Merge Request Packet. (See "Refresh an approved stack".)
   If the tip under review is itself published or consumed downstream (another checkout or branch uses it as a base), then require a new candidate that preserves both histories, naming the exact candidate commit and both input tips, with fresh review and validation on its exact commit; it re-enters at step 0 and lands only via step 3.
3. If the base is current for the Merge Request Packet or candidate and the merge is otherwise clear, then integrate: fast-forward a linear advance, or use an explicit merge commit only to preserve a delegated-work or lane boundary or to reconcile an approved divergent shared history.
   For a shared reconciliation, integrate only the exact reviewed candidate: verify FETCH_HEAD equals that candidate and that it contains both named input tips. If either input moved, then hold and require a refreshed candidate with fresh review and validation. Review of a tentative merge never covers a rerun.
4. Send the Merge Completion Notification when the merge lands, or the Merge Rejection Notification with the reason and route back when refusing. (See "Merge Completion Notification" and "Merge Rejection Notification".)

## Notifications and Packets

Review packets are routed by Author directly to the reviewer; they are not routed through Integrator. The final reviewer's approval notice to the Integrator is an intentional exception: it saves the Integrator checking for reviewer approval. Reviewers never exchange packets with each other; the Operator may override routing at any time.

### Review Request Packet

For non-trivial delegated work, review requests include:

- Base ref for rebase: the `<local-integration-base>` to use for `git rebase` or `git rebase -i --autosquash`.
- Intended merge target: the branch/ref where the work should eventually land (destination). This may differ from the rebase base, and may be a shared branch.
- Source branch/ref: the reviewed branch in the author's repository that the integrator fetches. Name it separately from the destination; fetching the destination name from the author's repository can fetch the wrong stack.
- Author's repository filesystem path: the path to the author's repository, required for fetching the work in topologies without shared objects. Objects are not shared with the reviewer's repository, so hashes alone are not reviewable until fetched; give the path as well, and use patch artifacts only as a fallback when the reviewer cannot access the repository directly.
- Complete commit list with hashes and one-line descriptions.
- For updated packets: changed files/contracts plus finding addressed plus evidence identity.
- Validation commands run and results, including skipped checks or known gaps.
- Intended contract: what must be true after the change lands.
- For each added test/control: claim established; referenced behavior/contract (version/hash plus location); relevant ordering/setup; assertions that actually prove it; limits. New behavior may cite the approved contract, not invent a retired implementation.
- Coverage requests: a blocking request for more coverage must name a credible failure path, material consequence, and gap in existing coverage; otherwise mark it nonblocking. Authors may answer with existing evidence, a smaller test, or a simpler design; reviewers retain full inspection scope. For new integration/smoke tests, state what contract requires that boundary, why a smaller test cannot verify it, and the material regression consequence the boundary guards. Follow the canonical test design rules in `.auxiliary/agents/standards/tests.md` rather than duplicating them here.
- Review concerns, if any: genuine uncertainty or risky areas only.
- Known risks, accepted tradeoffs, deferred items, or intentional branch staleness.

Author-provided review concerns are supplemental context, not a limit on review
scope, and not an instruction the reviewer must follow. Independent inspection
remains the reviewer responsibility.

### Review Response Packet

- Verdict: approve or request changes, at the exact reviewed tip (commit hash).
- Blocking items: file:line, violated property, and discharge condition for each.
- Coverage ledger: what was inspected, at what tip, with what evidence, what was not verified.
- Escalation recommendation with reason, if any.
- Prior-approval assessment: one sentence identifying any prior approval and whether the delta affects it.
- Related packets may share one evidence attachment with separate verdicts.

### Merge Request Packet

- Cleaned commit list.
- Validation status.
- Base/merge refs.
- Repository filesystem path.
- Source branch/ref.
- Every engaged tier with its approval, approved tip hash, and review scope.
- Persistence assessment for each intervening change between tier tips.
- Pre-squash approval tip hash (squashed stacks only).
- Equivalence proof linking the cleaned tip to the pre-squash approval tip (squashed stacks only).
- For a shared-history candidate: exact candidate commit plus both input tips.

A Merge Request Packet is not a review packet.

### Merge Completion Notification

- Merged commit hash and base branch/ref it landed on.
- Depending on conditions, zero or more of:
    - dispatch of next task (with notebook or proposal references),
    - request for status report and agenda,
    - request to pause further work until Operator compacts conversation.

### Merge Rejection Notification

- Refused tip.
- Reason (stale base, FETCH_HEAD mismatch, fixups still present, or missing tier approval).
- Route back (corrected Merge Request Packet, rebase with a refreshed Merge Request Packet, or Author and project-policy routing for shared history).

## Tier-2 Escalation

Default posture: Tier-1 approval is **final**.

Engage Tier-2 Reviewer on one of the following triggers:
- Author, Tier-1 Reviewer, and Integrator concur that tier-2 review is needed.
  Any one of these roles may suggest tier-2 review with reason, but all three need to concur. Either Author or Tier-1 Reviewer may request early Integrator concurrence.
- Operator requests tier-2 review.

Good reasons for tier-2 review are:
- changed trust/privilege/credential boundary,
- new publishing/deployment authority,
- destructive/shared-state migration or rollback model,
- untrusted-input confinement/execution,
- significant new cross-subsystem API/precedence/ownership invariants

Requests for tier-2 review MUST state the area(s) of concern and escalation reason(s) in concrete detail.

Insufficient reasons for tier-2 escalation include, but are not limited to,
"nontrivial", "cross-repo", "public enum", "proposal", or "executable config".

Examples of typically Tier-1-only review coverage:
- established-pattern command flags,
- pins/config defaults,
- local/CI parity,
- naming/docs-only changes,
- regression fixes,
- schema/spec carry-forward where no substantive boundary changes

Tier-2 Reviewer MUST reject any review requests which have insufficient or inappropriate escalation reasons. Operator requests are held to the same standard: a request without stated areas of concern and reasons is returned for clarification rather than actioned.

When in doubt about whether to escalate, ask Operator.

## Operator Escalation

- A reviewer needs to raise a new finding on the initial review scope after two substantive rounds.
    - Hold approval while a credible late release blocker is pending admission.
    - State the violated property and the concrete release consequence.
    - (See "Bounded Review Cycles" section.)
- Total review rounds exceed six.
    - Author escalates for direction before beginning a seventh.
    - This is not automatic approval or a waiver of open findings.
    - (See "Bounded Review Cycles" section.)
- Doubt about whether to engage Tier-2 Reviewer. (See "Tier-2 Escalation" section.)
- Escalation holds the procedure. The Author stops and awaits Operator direction, then resumes as directed.
- Approval to push a merged commit stack to a protected branch (`master`/`release-*`) on a Github remote.
- Author or reviewer session in need of compaction.

## Rules of Engagement

### Approval Persistence

Once a tier approves, that approval stands. Fixups from a later tier do not
send the changeset back to an already-approved tier -- unless the fixup would
undermine the earlier approval. Practical test: would the earlier tier
reasonably change its verdict because the fixup changes a behavior it approved,
invalidates evidence it relied on, or changes the scope of that approval? A fix that changes the Tier-1 contract returns to Tier-1. The Author then sends an updated Review Request Packet to the Tier-1 Reviewer; after re-approval, review resumes where it left off.

The active reviewer records one sentence at the final tip identifying the prior
approval and whether the delta affects it. If the effect is materially
uncertain, return the specific question to the affected tier. Same-file overlap
alone does not qualify as undermining.

### Bounded Review Cycles

A round is one completed reviewer response on an updated packet. A round is
substantive if the reviewer produces at least one new finding; a return that
only verifies existing findings is verification-only and does not spend the
window.

Each reviewer tier gets two substantive rounds to produce new findings on the
changeset and anything adjacent -- behavior plausibly affected by the
changeset, including existing callers. Unrelated discoveries are referrals to
the owning lane, not findings on this changeset.

After two substantive rounds, only new findings on the fixups for initial
findings are admitted. Causal-effect test: a defect introduced or exposed by
the fixup's changed behavior belongs in that round; an unfinished original
finding stays open without being relabeled as new.

A reviewer who needs to raise a new finding on the initial review scope after
two substantive rounds must escalate to the operator. Hold approval while a
credible late release blocker is pending admission; give the operator the
violated property and the concrete release consequence. Routine late findings
are filed to the owning lane with a link, without any prescribed future pass.

If total review rounds exceed six -- all completed responses including
verification, across tiers -- the author escalates to the operator for
direction before beginning a seventh. The operator directs; this is not
automatic approval or a waiver of open findings.

These rules are topology-independent and apply regardless of hierarchy depth.
The escalation valves are operator-facing; project guidance names the operator.

## Commit Guidance

### Fixups and Follow-ups

When feedback targets one specific commit in the current review stack, use `git commit --fixup <target-hash>`.
- This applies even when the review stack has only one commit.
- Do not directly amend reviewed commits while review is in progress; fixup commits preserve review visibility until the stack is ready for final cleanup.

A fixup is valid only when the entire fix belongs to code introduced by one target commit in the current stack.
- Prefer a fixup wherever one is valid: fixups vanish at fold time, leaving the target's substantive message intact.
- By contrast, narrative fix commits ("round 2", "review feedback") persist as noise in the folded history.

Use a first-class follow-up commit when:
- the fix touches code that is already merged/pushed upstream,
- the fix spans or refactors code introduced by two or more in-stack commits,
- the operator requests a distinct design change.

Name the review finding or rationale in the first-class follow-up commit message or review reply so reviewers know why it is not a fixup.

Author holds targeted fixups in place until **final** approval.
- Each fixup stays visible on the branch in the context of its target commit, which preserves review visibility for the response.
- Do **not** autosquash before or during technical review! (That rewrites hashes, stales the packet under review, and hides which fix addressed which finding.)
- After final approval, the author autosquashes into the target commits.

### Pushes

Do not push any commit while any review of it is still in progress!
- (Not to `origin/master`, any protected merge target, or any shared or review-visible ref.)
- Autosquash rewrites hashes, so a reviewed stack pushed mid-review strands its fixups unfusable
- (On protected refs the rewrite is refused outright).
- Push only the final cleaned stack, and only with explicit human approval.

### Hook Rejections

If `git commit` fails because a hook rejects it, assume no commit was created unless Git clearly reports otherwise.
- Fix the hook finding, restage the intended files, and rerun the same `git commit` command.
- Do not use `git commit --amend` to recover from a failed commit attempt.

## Rebase Guidance

The agreed `<local-integration-base>` is a Git ref in the current repository, such as local `master` or a local lane integration branch.
- It is not a filesystem path and is not a remote-tracking ref.
- Do not use `origin/master`, another `origin/*` ref, a path like `/path/to/repo/master` as a base for rebase.
- Do not use a raw commit hash as the rebase base unless Integrator explicitly names that exact ref or hash.
- When in doubt, ask for the local branch/ref name before rebasing.
- A filesystem path is never a valid base: do not write `git rebase /path/to/repo/master`.

### Sync Rebases

A sync rebase moves a private, unreviewed branch onto a new base; never sync-rebase in-flight, published, or consumed history (see "Classify history before synchronizing").

- Lane-clone syncing pulls from `origin/<integration-base>` as named by the clone topology, not by per-review direction.
- Which sync operation applies there follows "Classify history before synchronizing":
    - Fast-forward a clean tracking branch.
    - Use `git pull --rebase` only for a private unreviewed tracking branch when Integrator names that sync.

#### Classify history before synchronizing

Synchronizing with an upstream rewrites local history whenever the branches diverge. Rewriting is safe only for private history -- commits that have not been submitted for review and that no other checkout or branch uses as a base -- so classify the local commits before choosing a sync method.

Fetch the upstream named by the project and inspect the local checkout divergence before integrating it. If there are no local commits to replay and the upstream is ahead, fast-forward only. An unexpected divergence or a dirty tree requires the Author to identify and preserve the work before choosing a sync method. Do not set an unconditional merge or rebase default for divergent branches.

Classify the commits that would be rewritten:

1. Private, unreviewed work. The author may rebase freely onto the agreed current base if the commits have not been submitted for review and no other checkout or branch uses them as a base.
2. In-flight review. Keep the submitted hashes and their reachable ref stable from the first review request through approval by all engaged tiers. Append review fixups per this procedure; do not rebase, amend, or autosquash the submitted stack. Fetch upstream freely; when current upstream is needed during review, use a separate ref or checkout. After final approval, a still-private stack may be cleaned or rebased under "Refresh an approved stack" below.
3. Published or consumed downstream. Do not rewrite commits already integrated into shared history or used as a base by another branch or checkout. This includes a local integration branch that others pull from, whether or not it has been pushed to a central remote. Advance it by fast-forward when possible; handle true divergence under the project's integration policy with history-preserving operations. Land corrections as new commits. If classification is uncertain, preserve the hashes and check with the Author.

The published/consumed rule takes precedence over private-stack cleanup and applies at any depth in a clone or branch hierarchy. A review fetch for inspection does not itself mean the reviewer is building downstream work on the packet. Project guidance names the upstreams, sync order, and integration style.

#### Refresh an approved stack

An approved stack sometimes needs cleaning or rebasing before it can merge: autosquash-only folding on an unchanged base, or a rebase onto an advanced base. Preserve the approved base and tip identifiers first so every check below names what it compares.

- **Autosquash only, base unchanged:** verify that the cleaned tip tree equals
  the approved tip tree, and report the new hashes and validation status on the
  Merge Request Packet to the Integrator. No technical re-review.
- **Rebase onto an advanced base:** verify the base-relative change, not equality of the full tip trees — the trees legitimately differ by the moved base. For a like-for-like stack, use `git range-diff <old-base>..<approved-tip> <new-base>..<rebased-tip>` (or an equivalent check); require nonempty output covering the whole stack, with only equivalent (`=`) commit pairs. When autosquash changed the commit grouping, use an equivalent check that proves the complete approved change was preserved relative to the respective bases, and describe the check. Neither an empty comparison nor a passing test run proves equivalence.
- **Fresh validation:** re-run the applicable lints, tests, and boundary checks on the exact rebased tip — never trust results from the pre-rebase tip.
- **Refreshed Merge Request Packet:** record both compared ranges, the equivalence evidence, the new hashes, and the fresh validation. If validation fails, hold the Merge Request Packet and diagnose.
- **Return to Tier-1** when the change is non-equivalent (including substantive conflict resolution), or when the new base changes the approved behavioral or authority contract — even when tests pass. Re-engage Tier-2 after the new Tier-1 approval when the existing tier rules require it.

A successful refresh produces a Merge Request Packet, not a new review packet.

This section applies to private stacks only. A published or consumed stack is never rebased here; it follows the held Merge Request Packet route under "Integrator".

### Autosquash Rebases

Autosquash rebases only fold fixups; they never change the base.

Distinguish post-approval hash changes under "Refresh an approved stack":
- autosquash-only needs tree identity against the approved tip;
- an advanced base needs base-relative equivalence proof;
- non-equivalence returns to Tier-1 for re-review.

The full equivalence procedure is under "Refresh an approved stack".

Fold a stack of fixup commits with `--autosquash`, which requires `-i` explicitly.
- Use of `--autosquash` alone is a silent no-op.
- Use `<local-integration-base>` as the rebase base.

#### Inspect and apply the fold

`git log <local-integration-base>..HEAD` shows current commit order, not the autosquash-reordered todo. To print the prepared plan without applying it, point `GIT_SEQUENCE_EDITOR` at a small unique script file that prints the todo file contents to stderr and exits non-zero:

```sh
show_todo=$(mktemp)
printf '%s\n' 'cat "$1" >&2' 'rm -f "$0"' 'exit 1' > "$show_todo"
GIT_SEQUENCE_EDITOR="sh $show_todo" \
  git rebase -i --autosquash <local-integration-base>
```

The preview aborts before rewriting history, but it may leave a `.git/rebase-merge` directory behind. Check `git status` after previewing; if a rebase is in progress, run `git rebase --abort` to return to the pre-preview tip before applying. Prefer a script file over nested-quote one-liners in `GIT_SEQUENCE_EDITOR`; agent harnesses often break the latter.

In agent environments, apply the prepared plan non-interactively:

```sh
GIT_SEQUENCE_EDITOR=true git rebase -i --autosquash <local-integration-base>
```

`GIT_SEQUENCE_EDITOR=true` accepts the autosquash-prepared todo unchanged and continues. It rewrites the branch; it is not a preview.

In an interactive human terminal you may instead run `git rebase -i --autosquash <local-integration-base>` and edit the plan in your editor.

If the result is wrong, recover with `git reset --hard ORIG_HEAD` — git sets `ORIG_HEAD` to the exact pre-rebase position regardless of how far back `<local-integration-base>` was.

## Review Guidance

- Prefer reviewing commits by hash.
- Suggest code snippets, exact designs, and logic flows as part of feedback, to reduce rounds lost to miscommunication.
- Give the required outcome and accept an equivalent fix; suggestions are not prescriptive.
- Do not dictate what a reviewer reviews.

### Evidence Contract

- Reference-first for behavioral claims: cite file:line at the reviewed tip
  (version/hash), the candidate lines, and the delta. Substantive evidence, not
  token citation. A behavioral-comparison claim without a checked reference is
  asserted, not verified.
- Supplied references are untrusted discovery aids (packet summaries, control
  comments, author references). Check each claim at the reviewed tip; never
  inherit verified from the packet.
- Verify each policy conjunct separately. Check assertion values against the produced type.
- Name lifetimes and fd ownership (closer, waiter, bound).
- Absence claims need enumeration plus scope bound plus the residual channel not excluded.
- Verified requires a named basis: inspection, execution, or both, plus the
  exact SHA/reference or command plus receipt, plus what it establishes and
  does not. Execution verifies the observed result only, not historical
  attribution, completeness, or old-new fidelity.
- Verify the consequence, not the composition: check the effect on the quantity
  the contract names — a composition fitting inside a bound can still shrink
  what the bound permits.
- A pin must reach the claimed branch: confirm the control executes the claimed
  path (call counts, recorded effects, path-taken assertion) and would fail if
  the property were removed. A pin passes vacuously when the fake itself
  supplies the tested property or the exercised path bypasses production code
  (including early-exit paths). Production-path tests that use a fake only as a
  collaborator for an adjacent dependency, while the claimed path executes in
  production code, are valid.
- An assertion of a property is a claim, not evidence: verify comments, test
  names, and doc sentences against code at the boundary where the property is
  checked.
- When a standing rule and newer direction conflict, surface the conflict to
  Operator before acting on the newer direction.
