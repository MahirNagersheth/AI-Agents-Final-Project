"""Re-score saved task 6 code in Docker; diagnostic variants never replace study tests."""
import argparse
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from core import config
from tasks.loader import load_bigcodebench_subset
from eval.executor import evaluate,executor_identity

REAL_FS_TESTS = '''
import unittest, tempfile, os
class TestCases(unittest.TestCase):
    def test_latest_existing_file(self):
        with tempfile.TemporaryDirectory() as d:
            for name, stamp in [('access.log.1',3),('access.log.2',1),('access.log.3',2)]:
                path=os.path.join(d,name)
                with open(path,'w') as f: f.write('log')
                os.utime(path,(stamp,stamp))
            self.assertEqual(task_func(r'^access.log.[0-9]+$',d),os.path.join(d,'access.log.1'))
    def test_no_match(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d,'unrelated.txt'),'w') as f: f.write('x')
            self.assertIsNone(task_func(r'^access.log.[0-9]+$',d))
    def test_empty(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertIsNone(task_func(r'^access.log.[0-9]+$',d))
'''


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--results',default='results/sail-pilot.jsonl')
    p.add_argument('--output',default='results/task6-diagnosis.json')
    a=p.parse_args()
    source=Path(a.results)
    rows=[json.loads(l) for l in source.read_text().splitlines() if l.strip()]
    rows=[r for r in rows if r['task_id']=='BigCodeBench/6']
    original=next(t for t in load_bigcodebench_subset(manifest_path='tasks/research_pilot.json') if t.id=='BigCodeBench/6')
    identity=executor_identity([original],'stub')
    config.FROZEN['eval_image']=identity['image_id']
    consistent=replace(original,test_code=original.test_code+'''
# DIAGNOSTIC ONLY: make existence mocks consistent with mocked directory contents.
_dir_patch = patch('os.path.isdir', return_value=True); _dir_patch.start()
_file_patch = patch('os.path.isfile', return_value=True); _file_patch.start()
_exists_patch = patch('os.path.exists', return_value=True); _exists_patch.start()
''')
    real=replace(original,test_code=REAL_FS_TESTS)
    out=[]
    for r in rows:
        result={k:r[k] for k in ['task_id','condition','n','seed']}
        for name,task in [('published',original),('consistent_mocks',consistent),('real_filesystem',real)]:
            result[name]=evaluate(r['code'],task).to_dict()
        out.append(result)
        print(result['condition'],result['n'],result['seed'],{k:result[k]['passed'] for k in ['published','consistent_mocks','real_filesystem']},flush=True)
    report={'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
            'published_test_sha256':hashlib.sha256(original.test_code.encode()).hexdigest(),
            'executor':identity,'rows':out,
            'note':'Diagnostic re-evaluation of saved code only. Original pilot scores and benchmark tests are unchanged. Real-filesystem checks cover three representative cases, not full equivalence.'}
    path=Path(a.output);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':main()
