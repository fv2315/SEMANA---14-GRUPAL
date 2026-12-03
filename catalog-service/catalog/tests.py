from django.test import TestCase

class CatalogApiTests(TestCase):
    def test_catalog_requires_bearer(self):
        response = self.client.get("/api/catalog/products/")
        self.assertEqual(response.status_code, 401)
