"""Automated smoke and integration tests for the three-microservice stack behind Nginx."""
import json
import os
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request

BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1").rstrip("/")


def request(path, method="GET", form_data=None, headers=None):
    """Send an HTTP request and return (status_code, parsed_json_or_text)."""
    url = f"{BASE_URL}{path}"
    data = None
    req_headers = dict(headers or {})
    if form_data is not None:
        data = urllib.parse.urlencode(form_data).encode("utf-8")
        req_headers.setdefault("Content-Type", "application/x-www-form-urlencoded")

    req = urllib.request.Request(url, data=data, headers=req_headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            body = resp.read().decode("utf-8")
            try:
                return resp.status, json.loads(body)
            except json.JSONDecodeError:
                return resp.status, body
    except urllib.error.HTTPError as err:
        body = err.read().decode("utf-8")
        try:
            return err.code, json.loads(body)
        except json.JSONDecodeError:
            return err.code, body


class MicroservicesIntegrationTest(unittest.TestCase):
    """Validate Nginx routing, service endpoints, and inter-service order -> user flow."""

    def test_01_nginx_health(self):
        status, body = request("/health")
        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "ok")

    def test_02_list_endpoints_respond(self):
        for path in ("/api/users", "/api/products", "/api/orders"):
            status, _ = request(path)
            self.assertEqual(status, 200, f"Expected 200 for {path}, got {status}")

    def test_03_end_to_end_user_product_order_flow(self):
        suffix = str(int(time.time() * 1000))
        username = f"ciuser_{suffix}"
        password = "CiTestPassword!123"
        slug = f"ci-product-{suffix}"

        # 1. Create and login user via User Service
        status, user_res = request(
            "/api/user/create",
            method="POST",
            form_data={
                "first_name": "CI",
                "last_name": "Tester",
                "email": f"{username}@example.com",
                "username": username,
                "password": password,
            },
        )
        self.assertEqual(status, 200, f"User create failed: {user_res}")

        status, login_res = request(
            "/api/user/login",
            method="POST",
            form_data={"username": username, "password": password},
        )
        self.assertEqual(status, 200, f"User login failed: {login_res}")
        api_key = login_res["api_key"]

        # 2. Create product via Product Service
        status, prod_res = request(
            "/api/product/create",
            method="POST",
            form_data={
                "name": f"CI Product {suffix}",
                "slug": slug,
                "image": "product.png",
                "price": "49",
            },
        )
        self.assertEqual(status, 200, f"Product create failed: {prod_res}")
        product_id = prod_res["product"]["id"]

        # 3. Add item and checkout via Order Service (calls User Service internally)
        auth_headers = {"Authorization": f"Basic {api_key}"}
        status, add_res = request(
            "/api/order/add-item",
            method="POST",
            form_data={"product_id": str(product_id), "qty": "2"},
            headers=auth_headers,
        )
        self.assertEqual(status, 200, f"Order add-item failed: {add_res}")
        self.assertEqual(len(add_res["result"]["items"]), 1)

        status, checkout_res = request(
            "/api/order/checkout",
            method="POST",
            headers=auth_headers,
        )
        self.assertEqual(status, 200, f"Order checkout failed: {checkout_res}")
        self.assertEqual(checkout_res["result"]["is_open"], False)


if __name__ == "__main__":
    unittest.main()
