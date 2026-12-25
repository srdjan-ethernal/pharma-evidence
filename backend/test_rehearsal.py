import json,subprocess,sys,tempfile,unittest
from pathlib import Path
from rehearsal import ROOT,main
from evaluation import read_json,verify

class RehearsalTests(unittest.TestCase):
    def test_bundled_synthetic_component_and_cli_workflow(self):
        with tempfile.TemporaryDirectory() as tmp:
            output=Path(tmp)/'rehearsal'
            result=subprocess.run([sys.executable,str(ROOT/'backend/rehearsal.py'),'--output',str(output)],cwd=ROOT,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr);summary=json.loads(result.stdout)
            self.assertTrue(summary['syntheticRehearsal']);self.assertFalse(summary['realModelUsed']);self.assertFalse(summary['clinicalValidation'])
            self.assertFalse(summary['uiTested']);self.assertFalse(summary['authenticationServiceTested']);self.assertEqual(summary['mockRequests'],4)
            self.assertEqual(summary['counts'],{'total':5,'matched':4,'decided':3,'abstentions':1,'missing':1,'synthetic':5,'omittedByPartition':0,'extraPredictionRecords':0})
            self.assertEqual(summary['decidedCoverage'],{'numerator':3,'denominator':5,'value':.6});self.assertEqual(summary['status'],'insufficient_coverage')
            self.assertEqual(summary['steps'],['freeze','verify','mock-adapter','match','report'])
            reference=read_json(output/'reference-workspace.json');predictions=read_json(output/'prediction-workspace.json')
            self.assertTrue(all(d['synthetic'] for d in reference['docs']+predictions['docs']))
            self.assertTrue(all('analysisRun' not in d for d in reference['docs']));self.assertEqual(sum('analysisRun' in d for d in predictions['docs']),4)
            self.assertEqual(verify(reference,read_json(output/'manifest.json'))['test'],5)
            self.assertFalse(any(p.suffix in ('.sqlite3','.db') for p in output.rglob('*')))
            self.assertEqual(read_json(output/'rehearsal-summary.json'),summary)
    def test_existing_output_is_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            output=Path(tmp);sentinel=output/'original.txt';sentinel.write_text('Preserve existing content')
            self.assertEqual(main(['--output',str(output)]),1);self.assertEqual(sentinel.read_text(),'Preserve existing content');self.assertEqual(len(list(output.iterdir())),1)

if __name__=='__main__':unittest.main(verbosity=2)
