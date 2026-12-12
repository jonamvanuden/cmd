import http.client
import os
import threading
import time
import unittest
from urllib.parse import urlencode

os.environ.update(CMD_USER="jonam", CMD_PASSWORD="power", CMD_SECRET="x" * 32)

from app import auth, server  # noqa: E402


class AuthTest(unittest.TestCase):
    def test_credentials(self):
        self.assertTrue(auth.check_credentials("jonam", "power"))
        self.assertFalse(auth.check_credentials("jonam", "Power"))
        self.assertFalse(auth.check_credentials("admin", "power"))
        self.assertFalse(auth.check_credentials("", ""))

    def test_session_roundtrip_tamper_expiry(self):
        s = auth.make_session("jonam")
        self.assertEqual(auth.session_user(s), "jonam")
        user, exp, sig = s.split("|")
        self.assertIsNone(auth.session_user(f"{user}|{int(exp) + 999}|{sig}"))  # extended expiry
        self.assertIsNone(auth.session_user(f"admin|{exp}|{sig}"))              # other user
        self.assertIsNone(auth.session_user(s, now=int(exp) + 1))              # expired
        self.assertIsNone(auth.session_user("garbage"))
        self.assertIsNone(auth.session_user(None))

    def test_limiter(self):
        lim = auth.Limiter(max_fails=3, window=60)
        for _ in range(3):
            self.assertFalse(lim.blocked("1.2.3.4", now=100))
            lim.fail("1.2.3.4", now=100)
        self.assertTrue(lim.blocked("1.2.3.4", now=100))
        self.assertFalse(lim.blocked("5.6.7.8", now=100))      # per IP
        self.assertFalse(lim.blocked("1.2.3.4", now=161))      # window passed

    def test_env_file(self):
        p = "/tmp/cmd_test.env"
        with open(p, "w") as f:
            f.write("# comment\nCMD_TEST_A=one\nCMD_TEST_B='two'\n\n")
        auth.load_env_file(p)
        self.assertEqual((os.environ["CMD_TEST_A"], os.environ["CMD_TEST_B"]), ("one", "two"))
        auth.load_env_file("/tmp/does-not-exist.env")  # no error


class HttpTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = server.make_server("127.0.0.1", 0)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def setUp(self):
        server.limiter = auth.Limiter()

    def req(self, method, path, body=None, headers=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        h = dict(headers or {})
        if body is not None:
            body = urlencode(body)
            h["Content-Type"] = "application/x-www-form-urlencoded"
        c.request(method, path, body, h)
        r = c.getresponse()
        return r.status, dict(r.getheaders()), r.read().decode()

    def login(self, user="jonam", pw="power", ip=None):
        h = {"X-Real-IP": ip} if ip else {}
        return self.req("POST", "/login", {"username": user, "password": pw}, h)

    def test_health_is_public(self):
        self.assertEqual(self.req("GET", "/healthz")[0], 200)

    def test_dashboard_requires_login(self):
        code, h, _ = self.req("GET", "/")
        self.assertEqual((code, h["Location"]), (303, "/login"))

    def test_good_login_then_dashboard_then_logout(self):
        code, h, _ = self.login()
        self.assertEqual((code, h["Location"]), (303, "/"))
        cookie = h["Set-Cookie"]
        self.assertIn("HttpOnly", cookie)
        self.assertIn("SameSite=Strict", cookie)
        session = cookie.split(";")[0]
        code, _, body = self.req("GET", "/", headers={"Cookie": session})
        self.assertEqual(code, 200)
        self.assertIn("Video pipeline", body)
        self.assertIn("jonam", body)
        code, h, _ = self.req("POST", "/logout", headers={"Cookie": session})
        self.assertEqual(code, 303)
        self.assertIn("Max-Age=0", h["Set-Cookie"])

    def test_secure_cookie_behind_https_proxy(self):
        _, h, _ = self.req("POST", "/login", {"username": "jonam", "password": "power"},
                           {"X-Forwarded-Proto": "https"})
        self.assertIn("Secure", h["Set-Cookie"])

    def test_wrong_password(self):
        code, h, body = self.login(pw="wrong")
        self.assertEqual(code, 401)
        self.assertNotIn("Set-Cookie", h)
        self.assertIn("Wrong username or password", body)

    def test_lockout_after_5_fails_per_ip(self):
        for _ in range(5):
            self.assertEqual(self.login(pw="nope", ip="9.9.9.9")[0], 401)
        self.assertEqual(self.login(ip="9.9.9.9")[0], 429)          # even the right password
        self.assertEqual(self.login(ip="8.8.8.8")[0], 303)          # other IPs unaffected

    def test_cross_origin_post_rejected(self):
        code, _, _ = self.req("POST", "/login", {"username": "jonam", "password": "power"},
                              {"Origin": "https://evil.example"})
        self.assertEqual(code, 403)

    def test_forged_cookie_rejected(self):
        exp = int(time.time()) + 3600
        code, _, _ = self.req("GET", "/", headers={"Cookie": f"{auth.COOKIE}=jonam|{exp}|deadbeef"})
        self.assertEqual(code, 303)

    def test_static_bundle_is_public_and_cached(self):
        code, h, body = self.req("GET", "/static/scene.min.js")
        self.assertEqual(code, 200)
        self.assertTrue(h["Content-Type"].startswith("text/javascript"))
        self.assertIn("max-age", h["Cache-Control"])
        self.assertGreater(len(body), 1000)

    def test_static_rejects_traversal_and_unknown_types(self):
        for path in ("/static/../auth.py", "/static/..%2Fauth.py", "/static/x/../../server.py",
                     "/static/.hidden.js", "/static/server.py", "/static/missing.js"):
            self.assertEqual(self.req("GET", path)[0], 404, path)

    def test_pages_load_the_scene(self):
        self.assertIn("/static/scene.min.js", self.req("GET", "/login")[2])

    def test_security_headers(self):
        _, h, _ = self.req("GET", "/login")
        self.assertEqual(h["X-Frame-Options"], "DENY")
        self.assertIn("noindex", h["X-Robots-Tag"])


if __name__ == "__main__":
    unittest.main()
