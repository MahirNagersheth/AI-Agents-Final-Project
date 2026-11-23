"""Inspect or explicitly recover a checkpoint database; never dumps responses/keys."""
import argparse
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from providers.checkpoints import Store


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('database')
    sub = p.add_subparsers(dest='command', required=True)
    sub.add_parser('status')
    retry = sub.add_parser('retry-uncertain')
    retry.add_argument('call_id')
    retry.add_argument('--accept-possible-duplicate-charge', action='store_true', required=True)
    for name in ('disable-account', 'enable-account'):
        command = sub.add_parser(name)
        command.add_argument('provider', choices=['sail', 'fireworks', 'modal'])
        command.add_argument('owner', choices=['MAHIR', 'MAHIKA'])
    args = p.parse_args()
    if not Path(args.database).is_file():
        p.error('Database does not exist')
    store = Store(args.database)
    try:
        if args.command == 'status':
            with store.connect() as db:
                for row in db.execute('SELECT id,state,owner,deployment FROM calls'):
                    print(json.dumps(dict(row)))
                for row in db.execute('SELECT * FROM accounts'):
                    print(json.dumps(dict(row)))
        elif args.command == 'retry-uncertain':
            store.resolve(args.call_id)
        elif args.command == 'disable-account':
            store.disable(args.provider, args.owner)
        else:
            with store.connect() as db:
                db.execute('DELETE FROM accounts WHERE provider=? AND owner=?', (args.provider, args.owner))
            store.event('operator_enabled_account', owner=args.owner, detail=args.provider)
    finally:
        store.close()


if __name__ == '__main__':
    main()
