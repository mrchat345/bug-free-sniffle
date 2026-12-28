"""Read-only HTTP checks against a running local prototype."""
import json
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

BASE = 'http://127.0.0.1:8766'


class HttpBoundaries(unittest.TestCase):
    def test_home_is_application(self):
        with urlopen(BASE) as response:
            self.assertIn(b'Hermes Workstation', response.read())
            self.assertEqual(response.headers['X-Content-Type-Options'], 'nosniff')

    def test_post_requires_token(self):
        with self.assertRaises(HTTPError) as raised:
            urlopen(Request(BASE + '/api/run', data=b'{"prompt":"must not run"}',
                            headers={'Content-Type': 'application/json'}))
        self.assertEqual(raised.exception.code, 403)
        raised.exception.close()

    def test_host_is_checked(self):
        with self.assertRaises(HTTPError) as raised:
            urlopen(Request(BASE + '/api/status', headers={'Host': 'untrusted.invalid'}))
        self.assertEqual(raised.exception.code, 403)
        raised.exception.close()

    def test_artifacts_cannot_escape_workspace(self):
        data = json.load(urlopen(BASE + '/api/status'))
        self.assertTrue(data['tasks'])
        task = data['tasks'][0]
        path = '/artifacts/' + task['id'] + '/..%2F..%2F..%2Fsettings.json'
        with self.assertRaises(HTTPError) as raised:
            urlopen(BASE + path)
        self.assertEqual(raised.exception.code, 404)
        raised.exception.close()

    def test_artifact_download_matches_manifest(self):
        import hashlib
        data = json.load(urlopen(BASE + '/api/status'))
        task = next(t for t in data['tasks'] if t['state'] == 'completed' and t.get('artifacts'))
        artifact = next(a for a in task['artifacts'] if a['path'].startswith('outputs/'))
        with urlopen(BASE + '/artifacts/' + task['id'] + '/' + artifact['path']) as response:
            self.assertEqual(hashlib.sha256(response.read()).hexdigest(), artifact['sha256'])


if __name__ == '__main__':
    unittest.main()
