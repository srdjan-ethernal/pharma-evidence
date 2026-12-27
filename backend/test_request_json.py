"""Raw loopback requests are rejected before ambiguous input can mutate data."""
import json
import sys
import unittest
import urllib.error
import urllib.request
from unittest.mock import patch
import test_server as base
from test_version_contract import snapshot


class RequestJSONTests(unittest.TestCase):
    setUp = base.APItests.setUp
    tearDown = base.APItests.tearDown
    request = base.APItests.request

    def raw_request(self, path, raw, method='POST'):
        req = urllib.request.Request(self.base + path, raw.encode('utf-8'), {
            'Content-Type':'application/json', 'X-Pharma-Request':'1'}, method=method)
        try:
            with urllib.request.urlopen(req) as response:
                return response.status, json.load(response)
        except urllib.error.HTTPError as error:
            return error.code, json.load(error)

    def assert_rejected_unchanged(self, path, raw, method='POST'):
        before = snapshot(self.http.store)
        status, result = self.raw_request(path, raw, method)
        self.assertEqual(status, 400)
        self.assertIsInstance(result.get('error'), str)
        self.assertEqual(snapshot(self.http.store), before)

    def test_duplicate_names_at_root_and_nested_levels_do_not_write(self):
        self.assert_rejected_unchanged('/api/documents',
            r'{"title":"First","ti\u0074le":"Second","text":"An invented source for a local JSON decoding test."}')
        _, doc = self.request('/api/documents', 'POST', {
            'title':'Fictional annotation', 'text':'An invented source for a local JSON decoding test.'})
        raw = ('{"version":1,"category":"N","fields":{"drug":'
               '{"value":"First","value":"Second","evidence":""}}}')
        self.assert_rejected_unchanged('/api/documents/' + doc['id'], raw, 'PUT')
        with patch('server.model_request') as model:
            self.assert_rejected_unchanged('/api/documents/' + doc['id'] + '/analyze',
                '{"version":0,"version":1}')
            model.assert_not_called()

    def test_nonstandard_number_tokens_do_not_create_records(self):
        for token in ('NaN', 'Infinity', '-Infinity'):
            with self.subTest(token=token):
                self.assert_rejected_unchanged('/api/documents',
                    '{"title":"Fictional","text":"An invented source for a local JSON decoding test.",'
                    '"unused":' + token + '}')

    def test_parser_nesting_failure_returns_controlled_error_and_server_stays_usable(self):
        depth = max(10000, sys.getrecursionlimit() + 100)
        self.assert_rejected_unchanged('/api/documents',
            '{"unused":' + '[' * depth + '0' + ']' * depth + '}')
        self.assertEqual(self.request('/api/health')[0], 200)
        status, _ = self.request('/api/documents', 'POST', {
            'title':'Healthy follow-up', 'text':'An invented source after a rejected nested JSON request.'})
        self.assertEqual(status, 201)

    def test_literal_strings_unicode_and_distinct_keys_remain_valid(self):
        raw = json.dumps({'title':'Fictional Unicode Ž test',
            'text':'The literal strings NaN and Infinity appear only as quoted source text.',
            'unused':{'value':'NaN', 'Value':'Infinity'}})
        status, doc = self.raw_request('/api/documents', raw)
        self.assertEqual(status, 201)
        self.assertEqual(doc['title'], 'Fictional Unicode Ž test')
        self.assertIn('NaN and Infinity', doc['text'])
