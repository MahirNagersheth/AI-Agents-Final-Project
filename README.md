# AI Agents Final Project

Copy `.env.example` to `.env` and fill in the credentials shared securely by each teammate. The template contains two sections:

1. **Mahir:** `MAHIR_SAIL_API_KEY`, `MAHIR_FIREWORKS_API_KEY`, `MAHIR_MODAL_TOKEN_ID`, and `MAHIR_MODAL_TOKEN_SECRET`.
2. **Mahika:** the equivalent variables beginning with `MAHIKA_`.

Each section also has `SAIL_BASE_URL` and `SAIL_MODEL` settings with the owner's prefix. Choose a model available to that account. Mahir's Sail key and local Modal authentication passed read-only checks on November 12, 2026; the old assignment's Sail model was absent from the available model list. Fireworks has not been tested.

These prefixed variables are configuration conventions; application code must explicitly select an owner and map them to its clients. The OpenAI-compatible Sail client uses the selected owner's API key, base URL, and model. Modal expects `MODAL_TOKEN_ID` and `MODAL_TOKEN_SECRET` or an authenticated local profile. Never combine one owner's Modal token ID with another owner's token secret.

Mahir's local `.env` is populated. Mahika's credentials still need to be supplied. The local file also retains legacy assignment variables; the assignment 2 endpoints are specific to that assignment and are not project deployments.

## Sharing credentials

The `.env` file is ignored by Git. Share it through a password manager or another secure channel so each teammate can save it locally. GitHub Actions repository secrets can instead support shared CI workflows, but collaborators cannot download their values for local development. A private repository with an accepted collaborator invitation allows access to committed files, but committed credentials remain in Git history; keep actual keys out of commits.
