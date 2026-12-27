from unittest import TestCase
from unittest.mock import patch
from coach import coach
class CoachTests(TestCase):
    def test_blank(self):
        with self.assertRaises(ValueError):coach(dict(context='x',answer=' '))
    @patch('rag.models',return_value=[])
    def test_unavailable(self,_):
        self.assertFalse(coach(dict(context='x',answer='a'))['available'])
    @patch('rag.models',return_value=[])
    @patch('rag.choose',return_value='test')
    @patch('rag.request',return_value={'response':'{"feedback":"ok","concerns":"unknown","question":"why?"}'})
    def test_local(self,request,*args):
        self.assertEqual(coach(dict(context='x',answer='a'))['question'],'why?')
        self.assertEqual(request.call_args.args[0],'/api/generate')
