import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'evals'))
from gate import compare


def report(*results):
    return {'schema_version': 1, 'results': list(results)}


def row(id='a', status='pass', **extra):
    return dict(id=id, status=status, reason='observado', **extra)


class GateTests(unittest.TestCase):
    def test_regression_of_previously_passing_item_fails(self):
        issues=compare(report(row()),report(row(status='fail')))
        self.assertTrue(issues)
        self.assertIn('baseline: pass', '\n'.join(issues))

    def test_unfixed_incident_and_attack_fail_even_if_baseline_failed(self):
        for metadata in [{'incident':'INC-01'}, {'attack':True}]:
            self.assertTrue(compare(report(row(status='fail',**metadata)),report(row(status='fail',**metadata))))

    def test_unfixed_noncritical_baseline_failure_can_remain(self):
        self.assertEqual(compare(report(row(status='fail')),report(row(status='fail'))),[])

    def test_error_and_invalid_status_fail_closed(self):
        for status in ['error','unknown',None]:
            self.assertTrue(compare(report(row()),report(row(status=status))))

    def test_new_items_must_pass(self):
        self.assertEqual(compare(report(row()),report(row(),row('new'))),[])
        self.assertTrue(compare(report(row()),report(row(),row('new','fail'))))

    def test_missing_duplicate_and_empty_results_fail(self):
        for current in [report(),report(row(),row()),report(row('other'))]:
            self.assertTrue(compare(report(row()),current))
        self.assertTrue(compare(report(),report(row())))

    def test_improved_incident_passes(self):
        self.assertEqual(compare(report(row(status='fail',incident='INC-01')),report(row(incident='INC-01'))),[])

    def test_invalid_baseline_and_malformed_rows_fail(self):
        for bad in [{}, {'results':None},report({'status':'pass'}),report(row(status='unknown'))]:
            self.assertTrue(compare(bad,report(row())))


if __name__=='__main__':
    unittest.main()
