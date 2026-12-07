"""Durable responses, account exhaustion and explicit uncertain-call recovery.

One process owns a database at a time; independent calls within it use threads.
SQLite transactions protect records; the process lock protects whole-run exports.
"""
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import threading
from uuid import uuid4

from core.types import Completion


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


class RecoveryRequired(RuntimeError):
    pass


class AccountsExhausted(RuntimeError):
    pass


def exhausted(exc):
    # Structured, explicit billing signals only; no message-substring matching.
    body = getattr(exc, 'body', None)
    if not isinstance(body, dict):
        return False
    error = body.get('error', body)
    return (getattr(exc, 'status_code', None) in (402, 403, 429)
            and isinstance(error, dict)
            and error.get('code') in {'insufficient_quota', 'insufficient_credits',
                                     'credit_balance_exhausted', 'billing_hard_limit_reached'})


class Store:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.lock = open(str(self.path) + '.lock', 'a')
        try:
            fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            self.lock.close()
            raise RuntimeError('Checkpoint database already in use') from None
        with self.connect() as db:
            db.executescript('''
                CREATE TABLE IF NOT EXISTS manifests (id TEXT PRIMARY KEY, data TEXT);
                CREATE TABLE IF NOT EXISTS calls
                  (id TEXT PRIMARY KEY, experiment TEXT, cell TEXT, request TEXT,
                   state TEXT, response TEXT, owner TEXT, deployment TEXT);
                CREATE TABLE IF NOT EXISTS accounts
                  (provider TEXT, owner TEXT, disabled INTEGER,
                   PRIMARY KEY(provider, owner));
                CREATE TABLE IF NOT EXISTS events
                  (time TEXT, kind TEXT, call_id TEXT, owner TEXT, detail TEXT);
                CREATE TABLE IF NOT EXISTS cells
                  (experiment TEXT, cell TEXT, result TEXT, PRIMARY KEY(experiment, cell));
            ''')
        os.chmod(self.path, 0o600)

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=30)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    def close(self):
        self.lock.close()

    def event(self, kind, call_id='', owner='', detail=''):
        with self.connect() as db:
            db.execute('INSERT INTO events VALUES (?,?,?,?,?)', (now(), kind, call_id, owner, detail))

    def disable(self, provider, owner):
        with self.connect() as db:
            db.execute('INSERT OR REPLACE INTO accounts VALUES (?,?,1)', (provider, owner))
        self.event('account_disabled', owner=owner, detail=provider)

    def disabled(self, provider, owner):
        with self.connect() as db:
            row = db.execute('SELECT disabled FROM accounts WHERE provider=? AND owner=?',
                             (provider, owner)).fetchone()
        return bool(row and row[0])

    def resolve(self, call_id):
        with self.connect() as db:
            row = db.execute('SELECT state FROM calls WHERE id=?', (call_id,)).fetchone()
            if not row or row[0] != 'pending':
                raise ValueError('Only pending/uncertain calls can be explicitly retried')
            db.execute("UPDATE calls SET state='retryable' WHERE id=?", (call_id,))
        self.event('operator_authorized_retry', call_id, detail='Possible duplicate charge acknowledged')


class Session:
    def __init__(self, store, manifest, accounts, send):
        self.store, self.accounts, self.send = store, accounts, send
        self.manifest = manifest
        self.id = digest(manifest)
        self.condition = threading.Condition(threading.RLock())
        self.active = {a.owner: 0 for a in accounts}
        self.cell_id = None
        self.replayed = False
        self.handoff = False
        with store.connect() as db:
            db.execute('INSERT OR IGNORE INTO manifests VALUES (?,?)', (self.id, json.dumps(manifest)))

    @contextmanager
    def cell(self, key):
        self.cell_id = digest(key)
        self.replayed = self.handoff = False
        try:
            yield self.cell_id
        finally:
            self.cell_id = None

    def generate(self, **request):
        if self.cell_id is None:
            raise RuntimeError('Calls require a cell scope')
        call_id = digest([self.id, self.cell_id, request])
        with self.store.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            row = db.execute('SELECT * FROM calls WHERE id=?', (call_id,)).fetchone()
            if row and row['state'] == 'done':
                self.replayed = True
                saved = json.loads(row['response'])
                return Completion(**saved, call_id=call_id, raw={'checkpoint': True, 'call_id': call_id})
            if row and row['state'] == 'pending':
                raise RecoveryRequired(f'Uncertain call {call_id}; inspect and explicitly authorize retry')
            db.execute('INSERT OR REPLACE INTO calls VALUES (?,?,?,?,?,?,?,?)',
                       (call_id, self.id, self.cell_id, json.dumps(request), 'pending', None, None, None))
        while True:
            with self.condition:
                # Drain already-issued calls before moving to the next account.
                while any(self.active[a.owner] and self.store.disabled(a.provider, a.owner)
                          for a in self.accounts):
                    self.condition.wait()
                account = next((a for a in self.accounts if not self.store.disabled(a.provider, a.owner)), None)
                if account is None:
                    with self.store.connect() as db:
                        db.execute("UPDATE calls SET state='retryable' WHERE id=?", (call_id,))
                    raise AccountsExhausted('All configured accounts exhausted; responses remain checkpointed')
                self.active[account.owner] += 1
            quota = False
            try:
                self.store.event('dispatch', call_id, account.owner, account.deployment)
                with self.store.connect() as db:
                    db.execute('UPDATE calls SET owner=?, deployment=? WHERE id=?',
                               (account.owner, account.deployment, call_id))
                response = self.send(account, **request)
                saved = {'text': response.text, 'output_tokens': response.output_tokens,
                         'latency_s': response.latency_s, 'input_tokens': response.input_tokens,
                         'finish_reason': response.finish_reason,
                         'provider_metadata': response.provider_metadata}
                with self.store.connect() as db:
                    db.execute("UPDATE calls SET state='done', response=? WHERE id=?",
                               (json.dumps(saved), call_id))
                self.store.event('completed', call_id, account.owner)
                response.call_id = call_id
                return response
            except Exception as exc:
                quota = exhausted(exc)
                if quota:
                    with self.condition:
                        self.store.disable(account.provider, account.owner)
                    self.handoff = True
                else:
                    status = getattr(exc, 'status_code', None)
                    # Explicit HTTP rejection may be retried on next invocation.
                    # Timeouts, 5xx and crashes remain pending: outcome is unknown.
                    state = 'retryable' if status in (400, 401, 403, 404, 422, 429) else 'pending'
                    with self.store.connect() as db:
                        db.execute('UPDATE calls SET state=? WHERE id=?', (state, call_id))
                    self.store.event('failed', call_id, account.owner,
                                     f'{type(exc).__name__};status={status};state={state}')
                    raise RecoveryRequired(f'Call {call_id} failed; state={state}; no automatic retry') from None
            finally:
                with self.condition:
                    self.active[account.owner] -= 1
                    self.condition.notify_all()
            if quota:
                self.store.event('handoff', call_id, account.owner)

    def usage(self):
        with self.store.connect() as db:
            responses = [json.loads(r[0]) for r in db.execute(
                "SELECT response FROM calls WHERE experiment=? AND cell=? AND state='done'",
                (self.id, self.cell_id))]
        inputs = [r.get('input_tokens') for r in responses]
        input_tokens = sum(inputs) if all(v is not None for v in inputs) else None
        output_tokens = sum(r['output_tokens'] for r in responses)
        rates = self.manifest['config']
        inp, out = rates.get('input_usd_per_million'), rates.get('output_usd_per_million')
        estimate = ((input_tokens * inp + output_tokens * out) / 1e6
                    if input_tokens is not None and inp is not None and out is not None else None)
        return {'input_tokens': input_tokens, 'measured_output_tokens': output_tokens,
                'estimated_token_cost_usd': estimate,
                'truncated_calls': sum(r.get('finish_reason') == 'length' for r in responses)}

    def provenance(self):
        with self.store.connect() as db:
            rows = db.execute("SELECT id,owner,deployment FROM calls WHERE experiment=? AND cell=? AND state='done'",
                              (self.id, self.cell_id)).fetchall()
            switched = db.execute(
                "SELECT 1 FROM events JOIN calls ON events.call_id=calls.id "
                "WHERE calls.experiment=? AND calls.cell=? AND events.kind='handoff' LIMIT 1",
                (self.id, self.cell_id)).fetchone() is not None
        owners = sorted({r['owner'] for r in rows})
        deployments = sorted({r['deployment'] for r in rows})
        return {'experiment_id': self.id, 'provider': self.manifest['provider'],
                'accounts_used': owners, 'deployments_used': deployments,
                'call_ids': [r['id'] for r in rows], 'checkpoint_replayed': self.replayed,
                'account_handoff': switched or self.handoff or len(owners) > 1,
                'latency_valid': (self.manifest['provider'] == 'modal' and not self.replayed
                                  and not switched and not self.handoff and len(owners) == 1
                                  and all(a.warmed for a in self.accounts if a.owner in owners))}
