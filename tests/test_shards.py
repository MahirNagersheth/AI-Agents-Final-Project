import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from eval.harness import run
from eval.shards import merge_shards
from tasks.loader import load_sample_tasks

class ShardTests(unittest.TestCase):
    def test_disjoint_resume_and_strict_merge(self):
        with tempfile.TemporaryDirectory() as folder:
            paths=[str(Path(folder)/f'{i}.jsonl') for i in range(2)]
            tasks=load_sample_tasks(for_stub=True)
            for i,p in enumerate(paths):
                kw=dict(provider='stub',results_path=p,budget_tokens=60,verbose=False,shard_index=i,shard_count=2)
                run(tasks,['single','ensemble'],[1,2],[1],**kw)
                before=Path(p).read_bytes()
                run(tasks,['single','ensemble'],[1,2],[1],**kw)
                self.assertEqual(before,Path(p).read_bytes())
            a=merge_shards(paths,Path(folder)/'merged.jsonl')
            self.assertTrue(a['complete']);self.assertEqual(a['cells'],9)
            with self.assertRaisesRegex(ValueError,'cannot be resumed'):
                run(tasks,['single','ensemble'],[1,2],[1],provider='stub',results_path=str(Path(folder)/'merged.jsonl'))
            with self.assertRaisesRegex(ValueError,'Duplicate'):
                merge_shards([paths[0],paths[0]],Path(folder)/'duplicate.jsonl')
            missing=Path(folder)/'empty.jsonl';missing.write_text('')
            Path(str(missing)+'.manifest.json').write_bytes(Path(paths[1]+'.manifest.json').read_bytes())
            with self.assertRaisesRegex(ValueError,'missing'):
                merge_shards([paths[0],missing],Path(folder)/'missing.jsonl')
            partial=merge_shards([paths[0],missing],Path(folder)/'partial.jsonl',allow_partial=True)
            self.assertFalse(partial['complete'])
            manifest=json.loads(Path(paths[1]+'.manifest.json').read_text());manifest['budget']=61
            Path(paths[1]+'.manifest.json').write_text(json.dumps(manifest))
            with self.assertRaisesRegex(ValueError,'Incompatible'):
                merge_shards(paths,Path(folder)/'mismatch.jsonl')

    def test_prepare_only_creates_manifest_without_model_calls(self):
        with tempfile.TemporaryDirectory() as folder, patch('providers.router.send_account') as send:
            path=Path(folder)/'prepared.jsonl'
            run(load_sample_tasks(True),['single'],[1],[1],provider='stub',results_path=path,prepare_only=True)
            send.assert_not_called()
            self.assertEqual(path.read_text(),'')
            self.assertTrue(Path(str(path)+'.manifest.json').exists())

    def test_bad_assignment_is_rejected_before_generation(self):
        for i,n in [(0,0),(2,2),(-1,2),(0,10),(True,2)]:
            with self.assertRaises(ValueError):
                run(load_sample_tasks(True),['single'],[1],[1],provider='stub',shard_index=i,shard_count=n)
