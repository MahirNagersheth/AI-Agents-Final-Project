# Separate accounts, cumulative project budget

Decision: November 22, 2026. Mahir and Mahika retain their own accounts. Prefer
Mahir's credits first, then Mahika's, independently for each provider. The
November 16 balances in PLAN.md are a historical planning snapshot.

## Implemented account selection

Select credentials when starting a process:

```sh
USER_PREFIX=MAHIR PROVIDER=sail python scripts/check_providers.py sail
SAIL_ACCOUNT=MAHIKA PROVIDER=sail python scripts/check_providers.py sail
MODAL_ACCOUNT=MAHIKA PROVIDER=modal python scripts/check_providers.py modal
```

The checks above make real inference requests. They are examples, not checks
already executed. Each provider's ACCOUNT setting overrides USER_PREFIX only
for that provider. USER_PREFIX retains its existing MAHIKA default for backward
compatibility; specify it explicitly to use Mahir first. Restart the process to
change selection. Keys remain in owner-prefixed environment variables. This
implements explicit selection, not automatic exhaustion detection.

## Required before reliable automatic handoff

- Record provider, account, model revision, deployment/serving configuration,
  experiment ID, cell and call IDs, actual usage and errors in durable artifacts.
- Persist completed responses outside either provider workspace. Account changes
  must preserve completed cells but record the account used on each new call.
- On confirmed credit exhaustion, stop issuing new calls to that account, drain
  in-flight calls, checkpoint, and continue unfinished work on the prepared
  secondary account. A generic 429 can be rate limiting; it is not evidence of
  exhausted credit. Authentication errors and timeouts must not trigger blind
  retries that could double-charge or conceal a configuration error.
- Verify the same model and settings on both accounts. Never change providers
  or model families silently. Preserve partial-cell artifacts and mark any cell
  spanning accounts; repeat latency measurements only as a separately labeled run.
- Current harness resume identity is incomplete: do not use its shared result
  file to resume a research sweep after account/provider/config changes yet.

## Modal preparation

Changing an API token does not migrate an app, GPU container, volume, or secret.
Deploy the same pinned model/server image/configuration in Mahika's workspace;
configure its endpoint and appropriate endpoint authentication separately from
SDK deployment tokens. Keep datasets and results in a portable artifact store,
export/import any needed volume data, and verify checksums before switching.
Warm the new endpoint and rerun the standard calibration; label its deployment
as a separate latency cohort. Switching cannot continue an in-flight GPU call.

No Modal migration/deployment or automatic handoff was performed by this change.
The existing router endpoint-authentication issue must be resolved before use.
See [Modal workspaces](https://modal.com/docs/guide/workspaces) and
[volumes](https://modal.com/docs/guide/volumes).

## Sail and Fireworks

For hosted inference, select the second account's key and the same verified
model/deployment alias. Fireworks dedicated deployments and uploaded artifacts
also need preparation in the second account. Fireworks support for the selected
pilot model remains unverified, so it is currently excluded from that model's
production routing. Independent account quotas and credit validity still apply.
