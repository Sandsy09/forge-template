# CI runner baseline

This is the living contract for which GitHub-hosted runner images
`forge-template`'s own workflows run on, how the next Ubuntu image is trialled,
when it is promoted, and how a promotion is rolled back. [ADR
0074](adr/0074-pin-the-ubuntu-runner-baseline-with-a-canary.md) records the
decision. `check_runner_labels` in `src/forge_template/github_actions.py`
(run by `uv run poe check` through `schema.check_all()`) and
`tests/test_runner_baseline.py` enforce the parts a CI edit could silently
break. The sibling `create-forge` repository made the same decision
independently for its own workflows.

## Why it matters

`ubuntu-latest` is an alias GitHub repoints on its own schedule. Left in place,
the effective Linux baseline changes without a reviewed commit, and the first
sign is a red protected check. The
[17 September 2026 announcement](https://github.blog/changelog/2026-09-17-ubuntu-26-generally-available-and-latest-migration/)
([runner-images #14747](https://github.com/actions/runner-images/issues/14747),
[#14748](https://github.com/actions/runner-images/issues/14748)) says
`ubuntu-latest` moves from Ubuntu 24.04 to **26.04**, rolling out gradually
between **19 October and 19 November 2026**, and that the move may break
workflows relying on software that differs between the images. The
review-reported 19 October date is the start of that window, not a single
cut-over day. GitHub does not state an end-of-support date for 24.04.

## Current labels

The `Baseline` and `Canary` rows are read by `tests/test_runner_baseline.py`,
which fails if the workflows disagree with them.

| Role | Label | Runs |
| --- | --- | --- |
| Baseline | `ubuntu-26.04` | every protected Ubuntu job: in `test-template.yml` the `linux` call and every other job but `windows` (`classify`, `audit`, `budget` and the `all-green` aggregate), and every job in `release.yml` |
| Canary | `ubuntu-24.04` | the identical Linux checks, in `runner-canary.yml`, non-blocking; the rollback lane on the previous baseline since the promotion ([#206](https://github.com/Sandsy09/forge-template/issues/206)) |
| Unpinned | `windows-latest` | the `windows` smoke job in `test-template.yml`; a known gap, see below |

Pinning is per image, so it still receives GitHub's routine image updates (a
new `20260920.314.1`-style version of the same OS). What it removes is the
*OS* moving under a merge.

## How the pieces fit

- `linux-checks.yml` is a reusable workflow (`workflow_call`, one required
  `runner` input) holding the eight Linux jobs: lint with the fast suite, the
  four direct-Copier combinations, archetype builds, both composition sweeps,
  `copier update` compatibility, wheel contents and the released-client check.
  It has read-only permissions and the same SHA pins as every other workflow.
- `test-template.yml` calls it once with the baseline label. Its own jobs
  (change classification, dependency audit, validation budget and the
  aggregate) name the baseline directly. The required aggregate `All checks
  passed` needs all of them and the Windows job.
- `runner-canary.yml` calls it once with the canary label, on the same
  triggers (push to `main`, pull requests, the Monday cron, manual dispatch).
  It has no aggregate job and nothing depends on it, so it cannot block a
  merge and cannot produce the required check's name.

Because both callers share one definition, the canary cannot drift from the
protected checks: what the rollback lane proves on 24.04 is exactly what is
required on 26.04.

`release.yml` holds release-capable scopes (`contents: write`, `id-token:
write`), so it is pinned to the baseline and deliberately not canaried. The
checks that protect a release are the ones the canary runs.

## Generated-project boundary

This contract governs this repository's workflows only. The workflow the
`github` platform and the direct-Copier template *generate* still name
`runs-on: ubuntu-latest` (`tests/test_github_platform.py`,
`tests/test_pyright_capability.py`), and `check_runner_labels` is not applied
to `template/`. Changing what a user's project runs on is a compatibility
decision for that project, not a repository housekeeping change, and needs
its own decision under [the compatibility
policy](compatibility-policy.md).

The canary still gives advance evidence about that decision. Its `scaffold`,
`archetype` and `update-compat` jobs render real projects, resolve and build
native scientific dependencies, run each generated project's own checks and
exercise Git initialisation and `copier update` on 26.04.

## Ownership

The repository maintainer owns the canary. A red canary is triaged within one
week of the first failing run, by one of:

1. fixing the code or test so it works on both images;
2. filing an `area:ci` issue that names the failing job and the image
   difference, when the fix is larger than the change that surfaced it.

An open canary-attributed issue blocks promotion.

## Promotion

The baseline moves to the canary's image when **all** of these hold:

- the canary is green on `main` HEAD;
- the canary is green on each of the four most recent Monday scheduled runs;
- no canary-attributed issue is open;
- the counted runs include the `scaffold`, `archetype`, `update-compat` and
  `wheel` jobs, not merely lint.

Promotion is one pull request that changes the label everywhere it is named:
every Ubuntu job in `test-template.yml` (the `linux` call and the jobs that
name `runs-on` directly), every job in `release.yml`, and the `Baseline` row
above. The canary is then pointed at the next candidate image, or kept on the
old baseline as a rollback lane. A promotion needs no new ADR while it follows
these criteria; changing the criteria, or dropping the canary, does.

The 24.04 to 26.04 promotion
([#206](https://github.com/Sandsy09/forge-template/issues/206)) kept the
canary on `ubuntu-24.04` as the rollback lane, since no newer candidate image
exists. When one does, or when GitHub announces a 24.04 deprecation, the
canary moves on.

If GitHub announces a deprecation or brownout schedule for the baseline
image, promotion moves ahead of it regardless of the four-run window.

## Known image difference: `/tmp` on 26.04, the baseline

`ubuntu-26.04`, the baseline, mounts `/tmp` as a RAM-backed tmpfs (about 7.8G, `usrquota`,
roughly 6.3G usable per user); `ubuntu-24.04` keeps it on the root disk. It
is a Ubuntu 26.04 default that GitHub's announcements do not mention
([runner-images #14777](https://github.com/actions/runner-images/issues/14777),
open, with an image-side fix under discussion). The `archetype` job's temp
venvs fill that quota, so its first step exports `TMPDIR` from `RUNNER_TEMP`
on the workspace disk, the same filesystem as the uv cache;
`tests/test_runner_baseline.py` pins the step. Since the promotion this step
is what keeps the protected `archetype` job green; on the 24.04 rollback lane
it is harmless. Jobs that write little to
`/tmp` (the combos and `copier update`: 131M to 392M) need nothing. Do not
mask `tmp.mount` in a job to hide this: the canary exists to show it. If
GitHub changes the image default, revisit the step, not the baseline.

## Rollback

Every label is explicit, so rolling back is reverting the promotion pull
request. Nothing else moves: the canary lane is the previous baseline
(`ubuntu-24.04`) until it is retired, so the revert's target is proven green
on every push and Monday.

## Known gap: `windows-latest`

The Windows smoke job still uses the moving alias (today the image reports
`windows-2025-vs2026`). The decision was scoped to Ubuntu, and a tracked
follow-up pins it: [#207](https://github.com/Sandsy09/forge-template/issues/207).
`check_runner_labels` rejects `ubuntu-latest` only. Whoever pins Windows
extends that check and this document in the same change.

## Evidence

Recorded for FT-24.01 ([#191](https://github.com/Sandsy09/forge-template/issues/191)).

### Inventory before the change

Image observed in `main` run 35741510636 (22 September 2026, `be1ee24`) and,
for `release.yml`, in the `0.6.0` release run 35539758128 (20 September
2026). Everything below was `ubuntu-latest` or `windows-latest` before this
change.

| Workflow | Jobs | Label | Resolved image |
| --- | --- | --- | --- |
| `test-template.yml` | `lint`, `scaffold` ×4, `archetype`, `sweep-composition`, `sweep-independence`, `update-compat`, `wheel`, `released-client`, `all-green` | `ubuntu-latest` | `ubuntu-24.04`, version `20260907.300.1`–`20260920.314.1` |
| `test-template.yml` | `windows` | `windows-latest` | `windows-2025-vs2026` |
| `release.yml` | `release`, `publish` | `ubuntu-latest` | `ubuntu-24.04`, version `20260907.300.1` |

The repository has no reusable workflows and no third-party runner labels.
The only required status check is `All checks passed`.

### Validation of this change

Pull request [#208](https://github.com/Sandsy09/forge-template/pull/208), head
commit `c8d5780`. The image each job reports in its "Set up job" log:

| Run | Workflow | Image | Version | Result |
| --- | --- | --- | --- | --- |
| [36200255467](https://github.com/Sandsy09/forge-template/actions/runs/36200255467) | `test-template.yml`, baseline | `ubuntu-24.04` | `20260920.314.1` | all 8 Linux jobs and `All checks passed` green |
| [36200255467](https://github.com/Sandsy09/forge-template/actions/runs/36200255467) | `test-template.yml`, Windows | `windows-2025-vs2026` | `20260922.246.2` | green |
| [36200255549](https://github.com/Sandsy09/forge-template/actions/runs/36200255549) | `runner-canary.yml` | `ubuntu-26.04` | `20260920.143.1` | 10 of 11 jobs green; `Archetype builds` red |

The canary ran the whole Linux set on 26.04, not a subset. Green there: lint
with the fast suite, all four direct-Copier combinations (real Git
initialisation and commits), `copier update` compatibility, wheel and sdist
contents, the released-client check, and both exhaustive composition sweeps.

**Finding: `Archetype builds` failed on 26.04** (first canary run 36200255549,
and on `main` 36232875535). It passed 57 of 57 on 24.04 and failed 27 of 57 on
26.04, all with `OSError: [Errno 122] Disk quota exceeded` under
`/tmp/pytest-of-runner` (mostly installing scipy and mypy into fresh venvs),
plus uv's `Failed to hardlink files` warning from its cache into `/tmp`. No
generated content differs between the two runs. It did not block the merge of
the pull request that introduced the canary, and was tracked as
[#209](https://github.com/Sandsy09/forge-template/issues/209).

**Diagnosis**, from a temporary diagnostic step in pull request
[#210](https://github.com/Sandsy09/forge-template/pull/210) (head `644e799`;
runs [36233745972](https://github.com/Sandsy09/forge-template/actions/runs/36233745972)
and [36233745968](https://github.com/Sandsy09/forge-template/actions/runs/36233745968)):

| Image | `/tmp` | Size | `archetype` job `/tmp` used at the end |
| --- | --- | --- | --- |
| `ubuntu-24.04` | `/dev/root` ext4 | 145G, ~82G free | 3.7G (57 pass) |
| `ubuntu-26.04` | `tmpfs`, `usrquota` | 7.9G | 6.3G, 80% of the tmpfs, the quota (27 fail) |

The 24.04 figure is the end-of-session total, not the peak, so these numbers
show that 26.04 reaches the quota, not by how much the job overruns it. The
hardlink warning fits the same cause (cache and `/tmp` on different
filesystems) but the split was not measured. The other project-building jobs
used 131M to 392M on 26.04.

**Guard evidence:** planting `ubuntu-latest` in `release.yml`, and in the
`linux` caller's `runner` input, each failed two tests
(`test_real_workflows_name_no_moving_ubuntu_alias` and
`test_protected_ubuntu_jobs_run_on_the_contract_baseline`); restoring the
labels passed.

## Promotion evidence

Recorded for [#206](https://github.com/Sandsy09/forge-template/issues/206)
and [PR #228](https://github.com/Sandsy09/forge-template/pull/228).

### Scheduled canaries

All 11 jobs passed in each of the four most recent Monday scheduled runs
of `runner-canary.yml` on `main`, including the four Copier scaffolds,
archetype builds, both composition sweeps, Copier update compatibility and
the wheel check. Image versions come from the setup log of each run's lint
job.

| Date | Run | Commit | Image | Version | Result |
| --- | --- | --- | --- | --- | --- |
| 16 Nov 2026 | [43888620128](https://github.com/Sandsy09/forge-template/actions/runs/43888620128) | `829e2ca` | `ubuntu-26.04` | `20261111.82.6` | 11 of 11 green |
| 23 Nov 2026 | [45226248283](https://github.com/Sandsy09/forge-template/actions/runs/45226248283) | `829e2ca` | `ubuntu-26.04` | `20261116.202.1` | 11 of 11 green |
| 30 Nov 2026 | [46482641074](https://github.com/Sandsy09/forge-template/actions/runs/46482641074) | `829e2ca` | `ubuntu-26.04` | `20261122.9.1` | 11 of 11 green |
| 7 Dec 2026 | [47889975178](https://github.com/Sandsy09/forge-template/actions/runs/47889975178) | `829e2ca` | `ubuntu-26.04` | `20261129.15.1` | 11 of 11 green |

### Main and promotion checks

On 8 Dec 2026, the push canary passed all 11 jobs on `main` at `80d9756`.
The run for `04c1fd4` was still running when this evidence was recorded.
Confirm a green run on the latest `main` commit before merging.
[Passing push canary][main-canary-80d9756] · [Newer push canary][main-canary-04c1fd4]

The 26.04 `/tmp` quota issue was closed by its fix PR. Issue #207 tracks
Windows runner pinning. [Quota issue][runner-issue-209] · [Fix][runner-pr-210] ·
[Windows pinning][runner-issue-207]

On the original PR head `31eba70`, protected CI and the rollback canary
passed. Before merging #228, refresh the branch against `main` and verify
protected CI on `ubuntu-26.04`, the rollback canary on `ubuntu-24.04`, and
the validation budget.
[Original CI][original-ci] · [Original canary][original-canary]

The required check remains `All checks passed`. The validation budget
and `ci_timings.py` match the `Linux (…)` and `Runner canary (…)` job-name
prefixes across Ubuntu versions.

[main-canary-80d9756]: https://github.com/Sandsy09/forge-template/actions/runs/48070420115
[main-canary-04c1fd4]: https://github.com/Sandsy09/forge-template/actions/runs/48074171637
[runner-issue-209]: https://github.com/Sandsy09/forge-template/issues/209
[runner-pr-210]: https://github.com/Sandsy09/forge-template/pull/210
[runner-issue-207]: https://github.com/Sandsy09/forge-template/issues/207
[original-ci]: https://github.com/Sandsy09/forge-template/actions/runs/37994626057
[original-canary]: https://github.com/Sandsy09/forge-template/actions/runs/37994626023
