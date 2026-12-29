import unittest

from app import create_app


class HealthEndpointTests(unittest.TestCase):
    def setUp(self) -> None:
        self.client = create_app().test_client()

    def test_health_returns_healthy_status(self) -> None:
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"status": "healthy"})

    def test_metrics_exposes_health_request_count(self) -> None:
        self.client.get("/health")

        response = self.client.get("/metrics")
        body = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn("releaseguard_http_requests_total", body)
        self.assertIn('endpoint="health"', body)


if __name__ == "__main__":
    unittest.main()
