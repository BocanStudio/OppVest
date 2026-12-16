# OV-F01: Prepare the `Main` review path

[OV-F01 (#77)](https://github.com/BocanStudio/OppVest/issues/77) · [Project directive §7](PROJECT_DIRECTIVE.md#7-github-repository-and-branch-strategy)

## What we verified

- `BocanStudio/OppVest` is the existing repository (GitHub ID `1032202609`). Its protected default branch is `master`. At preflight it pointed to `c7b62a449117c0bd537f73cdb18ce3a8a7070b79`, which contains the reviewed Flask cleanup and the [KPI retirement (#117)](https://github.com/BocanStudio/OppVest/pull/117). Use the current reviewed tip at execution, not this historical SHA without rechecking it.
- Neither `refs/heads/Main` nor `refs/heads/main` appeared in the Git remote inventory. Use exact refs: similarly spelled names are not interchangeable. This checkout's filesystem can hold both spellings; repeat the check for each development or CI filesystem. If a case-folded ref collision appears, stop and investigate rather than renaming or deleting a branch.
- GitHub listed no Actions workflows, environments, deployment records, or applicable rules for the proposed review head or `Main`. Webhook inventory was not accessible to this principal. These observations do not prove that an external integration will ignore a push or a pull request.

## Repeat the read-only checks

Run from a checkout of the existing repository. `git ls-remote` shows the server's exact branch names, unlike local tracking branches that can be stale.

```sh
git ls-remote --symref origin HEAD
git ls-remote --heads origin
```

On the same filesystem as your checkout, use a temporary directory to check whether the two names can coexist (this does not create a Git branch):

```sh
probe=$(mktemp -d "$PWD/.oppvest-refcase.XXXXXX")
printf 'upper\n' > "$probe/Main"
printf 'lower\n' > "$probe/main"
test "$(head -n 1 "$probe/Main")" = upper &&
  test "$(head -n 1 "$probe/main")" = lower
# Remove the two temporary files and directory when finished.
```

## Keep branch creation, code review, and deployment separate

1. Before publishing this documentation-only PR, verify that both a push to `docs/OV-F01-no-deploy-review-path` and opening or updating its PR into `master` cannot deploy, publish a release, or change a live service. Check GitHub rules and workflows and have the owner or authorized operator confirm the external triggers that the reviewer cannot inspect. A PR targeting `master` does not itself move `master`, but a PR event can still trigger automation. This step does not authorize a merge.
2. Separately authorize and verify creation of the exact ref `refs/heads/Main` from a reviewed commit. Branch creation is a push event: confirm it cannot trigger a deployment or release and verify that the intended review protections apply. Do not change `master`, the default branch, repository rules, or deployment configuration as part of this preflight. An authorized operator should verify the new ref's exact spelling and SHA after creation.
3. Once `Main` exists and its review path is confirmed, base each authorized Go item on `Main`, use a fresh issue-labeled review branch, and open its PR back into `Main`. Verify the source-branch and PR triggers for that path before publishing. Do not start Go foundation implementation on `master` as a workaround.

This document records the preflight only. It does not establish `Main`, complete OV-F01, or authorize rollout.
