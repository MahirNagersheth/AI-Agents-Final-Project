"""Optional HTTP contract checks: install FastAPI and httpx to run these."""
import importlib.util
import unittest
from unittest.mock import patch, AsyncMock


@unittest.skipUnless(importlib.util.find_spec('fastapi') and importlib.util.find_spec('httpx'),
                     'requires FastAPI and httpx')
class GatewayTests(unittest.TestCase):
    def setUp(self):
        from fastapi.testclient import TestClient
        from scripts.modal_gateway import create_app
        self.client = TestClient(create_app('test-only-key'))
        self.headers = {'Authorization': 'Bearer test-only-key'}

    def test_all_routes_require_auth_and_admin_is_closed(self):
        for path in ['/v1/models', '/v1/chat/completions', '/invocations', '/health', '/docs']:
            for headers in [{}, {'Authorization': 'Bearer wrong'}]:
                self.assertEqual(self.client.get(path, headers=headers).status_code, 401)
        self.assertEqual(self.client.get('/invocations', headers=self.headers).status_code, 404)

    def test_forwarding_and_backend_unavailable(self):
        import httpx
        backend = AsyncMock()
        backend.__aenter__.return_value = backend
        backend.request.return_value = httpx.Response(200, json={'data': [{'id': 'model'}]})
        with patch('httpx.AsyncClient', return_value=backend):
            response = self.client.get('/v1/models', headers=self.headers)
            self.assertEqual(response.json(), {'data': [{'id': 'model'}]})
            self.assertEqual(backend.request.call_args.args[:2], ('GET', 'http://127.0.0.1:8001/v1/models'))
            backend.request.side_effect = httpx.ConnectError('not ready')
            self.assertEqual(self.client.get('/v1/models', headers=self.headers).status_code, 503)

    def test_invalid_and_streaming_requests_rejected(self):
        for body in ['not-json', '[]', '{"stream": true}']:
            response = self.client.post('/v1/chat/completions', content=body, headers=self.headers)
            self.assertEqual(response.status_code, 400)
        self.assertEqual(self.client.post('/v1/models', headers=self.headers).status_code, 404)


if __name__ == '__main__':
    unittest.main()
