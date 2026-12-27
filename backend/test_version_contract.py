"""Malformed version claims cannot mutate records or start inference."""
import copy
import unittest
from unittest.mock import patch
import test_server as base
from server import ConflictError


def invalid_versions(expected):
    return (True, False, float(expected), str(expected), None, [], {}, 0, -1)


def snapshot(store):
    return (store.all(), store.audit(), store.db.execute(
        'SELECT document_id,version,payload FROM revisions ORDER BY document_id,version').fetchall())


class StoreVersionTests(unittest.TestCase):
    setUp = base.StoreTests.setUp
    tearDown = base.StoreTests.tearDown

    def test_update_rejects_noninteger_versions_without_writes(self):
        before = snapshot(self.store)
        for version in invalid_versions(self.doc['version']):
            with self.subTest(version=version):
                data = dict(copy.deepcopy(self.doc), version=version, notes='Must not persist')
                with self.assertRaises(ConflictError):
                    self.store.update(self.doc['id'], data)
                self.assertEqual(snapshot(self.store), before)

    def test_reopen_rejects_float_and_other_invalid_versions_without_writes(self):
        approved = self.store.update(self.doc['id'], dict(self.doc, category='N',
            reviewer='Fictional reviewer', reviewConfirmed=True, approve=True))
        before = snapshot(self.store)
        for version in invalid_versions(approved['version']):
            with self.subTest(version=version):
                with self.assertRaises(ConflictError):
                    self.store.reopen(approved['id'], version)
                self.assertEqual(snapshot(self.store), before)

    def test_analysis_commit_rejects_noninteger_versions_without_writes(self):
        before = snapshot(self.store)
        for version in invalid_versions(self.doc['version']):
            with self.subTest(version=version):
                with self.assertRaises(ConflictError):
                    self.store.apply_analysis(self.doc['id'], version,
                        {'category':'N', 'fields':{}}, 'medgemma')
                self.assertEqual(snapshot(self.store), before)


class APIVersionTests(unittest.TestCase):
    setUp = base.APItests.setUp
    tearDown = base.APItests.tearDown
    request = base.APItests.request

    def create_document(self):
        status, doc = self.request('/api/documents', 'POST', {
            'title':'Fictional version contract',
            'text':'An invented source for an isolated version precondition test.'})
        self.assertEqual(status, 201)
        return doc

    def test_http_update_reopen_and_pilot_reject_invalid_claims_without_writes(self):
        doc = self.create_document()
        path = '/api/documents/' + doc['id']
        before = snapshot(self.http.store)
        for version in invalid_versions(doc['version']):
            for method, suffix in [('PUT',''), ('POST','/reopen'), ('POST','/pilot')]:
                with self.subTest(version=version, suffix=suffix):
                    data = dict(copy.deepcopy(doc), version=version, type='submit', slot='A',
                        reviewer='Fictional reviewer', category='N',
                        notes='Fictional assessment rationale.', confirmed=True)
                    self.assertEqual(self.request(path + suffix, method, data)[0], 409)
                    self.assertEqual(snapshot(self.http.store), before)

    def test_http_analysis_rejects_invalid_version_before_calling_model(self):
        doc = self.create_document()
        before = snapshot(self.http.store)
        with patch('server.model_request', return_value={'category':'N','fields':{}}) as model:
            for version in invalid_versions(doc['version']):
                with self.subTest(version=version):
                    self.assertEqual(self.request('/api/documents/' + doc['id'] + '/analyze',
                        'POST', {'version':version})[0], 409)
                    self.assertEqual(snapshot(self.http.store), before)
            model.assert_not_called()
