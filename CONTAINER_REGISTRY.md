# Shared evaluator on GitHub Container Registry

Package: `ghcr.io/mahirnagersheth/finql-evaluator`

Use the frozen digest, not a moving tag:

```text
ghcr.io/mahirnagersheth/finql-evaluator@sha256:5960fc9a5ef03bf6aacb22a249fc53d567c523aed351d76f509980406e0b3db9
```

The image has been published and its remote digest verified. The package is
private, but GitHub has NOT linked it to the repository yet. Publication run
45962493895 passed the copy/digest checks and failed only the repository-link
check. Browser control was unavailable, so that access step remains pending.

Open [the package](https://github.com/users/MahirNagersheth/packages/container/package/finql-evaluator),
connect it to `AI-Agents-Final-Project`, then enable **Inherit access from
repository** in Package settings → Manage access. Keep visibility private.
Mahika already has repository read access. Rerun the publisher after linking
to verify association; her local pull still needs her own authentication.
If access is denied after login, check package Settings → Manage access and
confirm inheritance from AI-Agents-Final-Project is enabled. Do not make it public.

## One-time login on each machine

For local Docker pulls, GitHub documents a personal access token (classic) with
`read:packages`. Each teammate uses their own GitHub account and token. The
existing Git/GitHub login does not necessarily carry package permissions.

Create the token in GitHub Settings → Developer settings → Personal access
tokens → Tokens (classic), with `read:packages` and an appropriate expiry.
Then run this command with your own username:

```sh
docker login ghcr.io --username YOUR_GITHUB_USERNAME
```

Paste the token at Docker's password prompt, not into a command, chat, `.env`,
or the repository. Docker's configured credential store manages the login.
This is GitHub authentication, not a SAIL/Modal/Fireworks key.

## Pull and verify

```sh
docker pull --platform linux/amd64 ghcr.io/mahirnagersheth/finql-evaluator@sha256:5960fc9a5ef03bf6aacb22a249fc53d567c523aed351d76f509980406e0b3db9
docker image inspect ghcr.io/mahirnagersheth/finql-evaluator@sha256:5960fc9a5ef03bf6aacb22a249fc53d567c523aed351d76f509980406e0b3db9 --format '{{.Id}} {{.Os}}/{{.Architecture}}'
docker tag ghcr.io/mahirnagersheth/finql-evaluator@sha256:5960fc9a5ef03bf6aacb22a249fc53d567c523aed351d76f509980406e0b3db9 finql-evaluator:science-amd64-v1
```

Expected local ID: `sha256:5960fc9a5ef03bf6aacb22a249fc53d567c523aed351d76f509980406e0b3db9`.
Expected platform: `linux/amd64`. If a different Docker storage backend reports
a different ID, stop and resolve it before preparing/running a shard.

Then follow EVALUATOR_HANDOFF.md for evaluator validation and prepare-only checks.
The study still uses a shared 30-second timeout. Registry publication does not
change the evaluator, experiment ID, labels, provider configuration or launch
gates. The original release tar and checksum remain a fallback download route.

## Publishing and future versions

Actions → Publish validated evaluator to GHCR → Run workflow publishes the
existing checked release artifact. It verifies the archive checksum and copies
OCI content with `--preserve-digests`, without rebuilding or modifying labels.
It then checks the registry digest, package privacy and repository association.
The workflow uses GitHub's repository-scoped token with `contents: read` and
`packages: write`; no personal publishing token is stored in repository secrets.

The current workflow deliberately pins one approved artifact. For future images,
create a new version/tag, validate it, and review the artifact checksum/digest
change in the workflow. Do not replace this frozen study's image silently.
This shares image bytes; each laptop still runs its own containers.

Official guidance:
- [Container registry authentication and publishing](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry)
- [Package access and inheritance](https://docs.github.com/en/packages/learn-github-packages/configuring-a-packages-access-control-and-visibility)
