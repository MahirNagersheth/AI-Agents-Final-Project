# Final Project

API configuration is stored in the local, gitignored `.env` file. Load it with your application’s dotenv support before creating API clients.

- Sail: `OPENAI_API_KEY`, `OPENAI_BASE_URL`, and model settings copied from assignment 1.
- Modal: existing validator/generation endpoints and proxy credentials copied from assignment 2. SDK/CLI authentication continues to use the existing `~/.modal.toml` profile used by the assignments. These endpoints are assignment-specific and have not been checked for availability.
- Fireworks: `FIREWORKS_API_KEY` is empty; no credential was found in assignments 1–3.

`.env.example` contains configuration names without credentials. No remote calls or deployments were made during setup.
