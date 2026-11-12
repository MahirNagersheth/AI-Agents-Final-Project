# AI Agents Final Project

The private repository includes `.env` for shared local development, organized into two sections. `.env.example` also contains Mahir’s credentials as explicitly requested; Mahika’s credential fields remain empty:

1. **Mahir:** `MAHIR_SAIL_API_KEY`, `MAHIR_FIREWORKS_API_KEY`, `MAHIR_MODAL_TOKEN_ID`, and `MAHIR_MODAL_TOKEN_SECRET`.
2. **Mahika:** the equivalent variables beginning with `MAHIKA_`.

Each section also has `SAIL_BASE_URL` and `SAIL_MODEL` settings with the owner's prefix. Choose a model available to that account. Mahir's Sail key and local Modal authentication passed read-only checks on November 12, 2026; the old assignment's Sail model was absent from the available model list. Fireworks has not been tested.

These prefixed variables are configuration conventions; application code must explicitly select an owner and map them to its clients. The OpenAI-compatible Sail client uses the selected owner's API key, base URL, and model. Modal expects `MODAL_TOKEN_ID` and `MODAL_TOKEN_SECRET` or an authenticated local profile. Never combine one owner's Modal token ID with another owner's token secret.

Mahir's section in the shared `.env` is populated. Mahika's credentials still need to be supplied. The local file also retains legacy assignment variables; the assignment 2 endpoints are specific to that assignment and are not project deployments.

## Sharing credentials

The owner explicitly chose to commit `.env` to this private repository. Collaborators can obtain the shared credentials by cloning or pulling the repository after accepting their invitation. Keep the repository private: Both `.env` and `.env.example` contain live credentials, including Modal authentication. The ignore rules still exclude other environment files; this `.env` is intentionally tracked. GitHub Actions does not load `.env` automatically.
