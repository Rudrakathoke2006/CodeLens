import unittest
import performance as perf

class LoadTests(unittest.TestCase):
    def test_nearest_rank(self):
        self.assertEqual(perf.percentile(list(range(100)),95),94)
    def test_stop_on_errors(self):
        result=perf.measure(lambda i:int('x'),100)
        self.assertEqual(result['errors'],3)
        self.assertIsNone(result['p95'])
    def test_reject_bad_count(self):
        for n in (0,1,500000,'100',True):
            with self.assertRaises(ValueError):
                perf.benchmark(0,n)
    def test_busy(self):
        with perf.lock,self.assertRaises(ValueError):
            perf.benchmark(0,50)
