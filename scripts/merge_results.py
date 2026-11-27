"""Merge completed task shards; reject mismatches/duplicates/missing cells."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from eval.shards import merge_shards

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('shards',nargs='+')
    p.add_argument('--output',required=True)
    p.add_argument('--allow-partial',action='store_true',help='Explicit exploratory incomplete export')
    a=p.parse_args()
    print(json.dumps(merge_shards(a.shards,a.output,a.allow_partial),indent=2))
