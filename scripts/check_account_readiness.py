"""Offline validation of handoff declarations; does not verify live endpoints."""
import argparse
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core import config
from providers.accounts import load_accounts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('provider', choices=['sail', 'fireworks', 'modal'])
    args = parser.parse_args()
    try:
        accounts = load_accounts(args.provider, config.FROZEN['model_id'])
    except ValueError as exc:
        print(f'NOT READY: {exc}')
        return 1
    print('Declarations valid for: ' + ' -> '.join(a.owner for a in accounts))
    print('Live model compatibility, balances, and deployment health are not checked.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
