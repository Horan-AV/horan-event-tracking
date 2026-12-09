"""End-to-end tests: start the real server on a throwaway data folder and use its API.

Run from the project folder with:  python3 -m unittest discover -s tests -v
Uses only the Python standard library, like the app itself.
"""
import datetime as dt
import hashlib
import http.client
import http.server
import json
import os
import re
import shutil
import socket
import sqlite3
import ssl
import stat
import subprocess
import sys
import zlib
import tempfile
import threading
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HDR = {"Content-Type": "application/json", "X-Requested-With": "horan-rms"}


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


class Client:
    """A browser-like client: keeps its sign-in cookie between requests."""

    def __init__(self, port):
        self.port = port
        self.cookie = ""

    def request(self, method, path, body=None, headers=None, raw=False):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        h = dict(HDR if headers is None else headers)
        if self.cookie:
            h["Cookie"] = self.cookie
        conn.request(method, path, json.dumps(body) if body is not None else None, h)
        r = conn.getresponse()
        data = r.read()
        sc = r.getheader("Set-Cookie")
        if sc:
            self.cookie = sc.split(";")[0]
        conn.close()
        if raw:
            return r.status, r, data
        try:
            return r.status, json.loads(data)
        except ValueError:
            return r.status, data

    def get(self, path):
        return self.request("GET", "/api" + path)

    def post(self, path, body=None):
        return self.request("POST", "/api" + path, body or {})

    def put(self, path, body=None):
        return self.request("PUT", "/api" + path, body or {})

    def delete(self, path):
        return self.request("DELETE", "/api" + path)


class ServerCase(unittest.TestCase):
    """Each test class gets its own server and its own empty data folder with the sample data."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.port = free_port()
        env = dict(os.environ, HORAN_RMS_GITHUB_API="http://127.0.0.1:9")  # never go online from tests
        cls.proc = subprocess.Popen([sys.executable, os.path.join(ROOT, "server.py"), "--port", str(cls.port),
                                     "--data", cls.tmp.name, "--demo"], env=env,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        cls.c = Client(cls.port)
        for _ in range(100):
            try:
                if cls.c.get("/meta")[0] == 200:
                    return
            except OSError:
                time.sleep(0.1)
        raise RuntimeError("server did not start")

    @classmethod
    def tearDownClass(cls):
        cls.proc.terminate()
        cls.proc.wait(timeout=10)
        cls.tmp.cleanup()

    def product(self, sku):
        return next(p for p in self.c.get("/products?flat=1")[1] if p["sku"] == sku)

    def new_job(self, **extra):
        body = dict({"name": "Test job", "start_date": "2030-01-10", "end_date": "2030-01-11"}, **extra)
        status, job = self.c.post("/jobs", body)
        self.assertEqual(status, 200, job)
        return job


class TestSecurity(ServerCase):
    def test_security_headers(self):
        status, r, _ = self.c.request("GET", "/", raw=True)
        self.assertEqual(status, 200)
        csp = r.getheader("Content-Security-Policy")
        self.assertIn("script-src 'self'", csp)
        self.assertNotIn("'unsafe-inline'", csp.split("script-src")[1].split(";")[0])
        self.assertIn("frame-ancestors 'none'", csp)
        self.assertEqual(r.getheader("X-Frame-Options"), "DENY")
        self.assertEqual(r.getheader("X-Content-Type-Options"), "nosniff")
        self.assertEqual(r.getheader("Referrer-Policy"), "no-referrer")

    def test_pages_have_no_inline_scripts(self):
        for name in ("index.html", "login.html"):
            with open(os.path.join(ROOT, "static", name), encoding="utf-8") as f:
                html = f.read()
            self.assertFalse(re.search(r"<script(?![^>]*\bsrc=)", html), f"{name} has an inline script")
            self.assertFalse(re.search(r"\son[a-z]+\s*=", html), f"{name} has an inline event handler")

    def test_page_addresses_have_no_hash(self):
        # /jobs, /job/12 … are served the app itself, so a reload or a bookmark on any page works.
        for path in ("/jobs", "/job/12", "/settings/company", "/print/3/quote"):
            status, r, data = self.c.request("GET", path, raw=True)
            self.assertEqual(status, 200, path)
            self.assertRegex(data, rb'<script src="/static/app\.js\?v=[0-9.]+">', path)
        self.assertEqual(self.c.request("GET", "/api/nonsense")[0], 404)
        for name in ("app.js", "index.html"):
            with open(os.path.join(ROOT, "static", name), encoding="utf-8") as f:
                self.assertNotIn('href="#/', f.read(), name)

    def test_changes_need_the_app_header(self):
        # A hostile web page can't add this header to a cross-site request.
        status, body = self.c.request("POST", "/api/jobs", {"name": "x"}, headers={"Content-Type": "application/json"})
        self.assertEqual(status, 403)

    def test_unknown_host_refused(self):
        # DNS rebinding: a request that names some other website as the host is refused.
        status, _ = self.c.request("GET", "/api/meta", headers={"Host": "evil.example.com"})
        self.assertEqual(status, 403)

    def test_bad_content_length(self):
        status, _ = self.c.request("POST", "/api/jobs", headers=dict(HDR, **{"Content-Length": "-5"}))
        self.assertEqual(status, 400)

    def test_static_cannot_escape(self):
        for path in ("/static/../server.py", "/static/%2e%2e/server.py", "/static/..%2fserver.py"):
            status, _, data = self.c.request("GET", path, raw=True)
            self.assertNotIn(b"Horan Event Tracking - a local", data, path)

    @unittest.skipUnless(os.name == "posix", "file modes are POSIX only")
    def test_data_folder_is_private(self):
        self.assertEqual(stat.S_IMODE(os.stat(self.tmp.name).st_mode), 0o700)
        self.assertEqual(stat.S_IMODE(os.stat(os.path.join(self.tmp.name, "rms.db")).st_mode), 0o600)

    def test_csv_formula_cells_are_text(self):
        self.c.post("/contacts", {"name": "=HYPERLINK(\"http://evil\")", "company": "+44 1234"})
        status, _, data = self.c.request("GET", "/api/export/contacts.csv", raw=True)
        text = data.decode("utf-8-sig")
        self.assertIn("'=HYPERLINK", text)
        self.assertIn("'+44 1234", text)


class TestPermissions(ServerCase):
    """With users: what someone who isn't an admin can't do."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        admin = cls.c
        assert admin.post("/users", {"name": "Admin", "password": "correct horse"})[0] == 200
        assert admin.post("/login", {"username": "admin", "password": "correct horse"})[0] == 200
        status, sam = admin.post("/users", {"name": "Sam", "password": "battery staple", "is_admin": False})
        assert status == 200, sam
        cls.sam = Client(cls.port)
        assert cls.sam.post("/login", {"username": "sam", "password": "battery staple"})[0] == 200

    def test_signed_out_gets_nothing(self):
        anon = Client(self.port)
        for path in ("/jobs", "/products", "/settings", "/backup.db", "/users"):
            self.assertEqual(anon.get(path)[0], 401, path)
        self.assertEqual(anon.get("/meta")[1], {"version": anon.get("/meta")[1]["version"], "signed_in": False})

    def test_non_admin_is_refused(self):
        sam = self.sam
        refused = [
            sam.put("/settings", {"company_name": "Hacked"}),
            sam.get("/backup.db"),
            sam.get("/export.json"),
            sam.put("/icons", {"target": "nav:jobs", "lib": "star"}),
            sam.put("/sounds", {"kind": "ok"}),
            sam.delete("/network/devices"),
            sam.get("/zoho"),
            sam.get("/zoho/options"),
            sam.get("/tailscale"),
            sam.post("/tailscale/install"),
            sam.post("/tailscale/start"),
            sam.post("/users", {"name": "Eve", "password": "a long password", "is_admin": True}),
            sam.put("/users/1", {"password": "another long one"}),
            sam.put("/update/auto", {"mode": "install", "time": "03:00"}),
            sam.post("/update/github", {}),
            sam.post("/invoices/pdf", {"ids": [1], "doc": "quote", "layout": {"title": "x"}}),
        ]
        for status, body in refused:
            self.assertEqual(status, 403, body)
        self.assertEqual(self.c.get("/settings")[1]["company_name"], "Horan AV")

    def test_non_admin_sees_no_server_details(self):
        meta = self.sam.get("/meta")[1]
        self.assertEqual(meta["data_dir"], "")
        self.assertEqual(meta["app_backups"], [])
        self.assertNotIn("db_path", meta)
        net = self.sam.get("/network")[1]
        self.assertTrue(all(d["current"] for d in net["devices"]))

    def test_non_admin_can_still_work(self):
        self.assertEqual(self.sam.get("/jobs")[0], 200)
        self.assertEqual(self.sam.post("/jobs", {"name": "Sam's job", "start_date": "2030-02-01", "end_date": "2030-02-01"})[0], 200)

    def test_secrets_never_in_settings(self):
        keys = self.c.get("/settings")[1].keys()
        self.assertFalse([k for k in keys if k.startswith(("secret_", "zoho_")) and k != "zoho_connected"])
        users = self.c.get("/users")[1]
        self.assertFalse([u for u in users if "pin_hash" in u])


class TestSignInLimit(ServerCase):
    def test_wrong_pins_are_limited(self):
        self.assertEqual(self.c.post("/users", {"name": "Admin", "password": "correct horse"})[0], 200)
        guesser = Client(self.port)
        seen = [guesser.post("/login", {"username": "admin", "password": f"wrong guess {i}"})[0] for i in range(7)]
        self.assertEqual(seen[:5], [401] * 5)
        self.assertEqual(seen[5:], [429, 429])
        # even the right PIN is refused while locked out
        self.assertEqual(guesser.post("/login", {"username": "admin", "password": "correct horse"})[0], 429)


class TestUsernames(ServerCase):
    def test_sign_in_with_a_username(self):
        c = self.c
        status, me = c.post("/users", {"name": "Alex Smith", "password": "correct horse"})
        self.assertEqual((status, me["username"]), (200, "alex.smith"))      # made from the name
        # the sign-in page no longer lists anybody
        opts = Client(self.port).get("/login-options")[1]
        self.assertEqual(opts["mode"], "users")
        self.assertNotIn("users", opts)
        self.assertNotIn("Alex", json.dumps(opts))
        # sign in with the username, in any case
        self.assertEqual(Client(self.port).post("/login", {"username": "Alex.Smith", "password": "correct horse"})[0], 200)
        # a wrong password and an unknown username get the same answer
        a = Client(self.port).post("/login", {"username": "alex.smith", "password": "wrong password"})
        b = Client(self.port).post("/login", {"username": "nobody.here", "password": "wrong password"})
        self.assertEqual((a[0], b[0]), (401, 401))
        self.assertEqual(a[1]["error"], b[1]["error"])
        # choose one, change one, and they can't clash
        c.post("/login", {"username": "alex.smith", "password": "correct horse"})
        status, sam = c.post("/users", {"name": "Sam", "username": "SoundSam", "password": "battery staple"})
        self.assertEqual((status, sam["username"]), (200, "soundsam"))
        self.assertEqual(c.post("/users", {"name": "Sam Two", "username": "soundsam", "password": "battery staple"})[0], 400)
        self.assertEqual(c.post("/users", {"name": "Bad", "username": "has space", "password": "battery staple"})[0], 400)
        self.assertEqual(c.put(f"/users/{sam['id']}", {"username": "alex.smith"})[0], 400)
        status, sam = c.put(f"/users/{sam['id']}", {"username": "sam.audio"})
        self.assertEqual((status, sam["username"]), (200, "sam.audio"))
        self.assertEqual(Client(self.port).post("/login", {"username": "sam.audio", "password": "battery staple"})[0], 200)
        self.assertEqual(Client(self.port).post("/login", {"username": "soundsam", "password": "battery staple"})[0], 401)
        # two people with the same first name get different usernames
        _, s2 = c.post("/users", {"name": "Alex Smith Jr", "password": "battery staple"})
        _, s3 = c.post("/users", {"name": "alex  smith!", "password": "battery staple"})
        self.assertEqual((s2["username"], s3["username"]), ("alex.smith.jr", "alex.smith2"))
        self.assertEqual(c.get("/meta")[1]["user"]["username"], "alex.smith")

    def test_users_from_before_get_a_username(self):
        self.c.post("/users", {"name": "Jo Bloggs", "password": "correct horse"})
        self.c.post("/users", {"name": "Jo Bloggs Two", "password": "correct horse"})
        db = sqlite3.connect(os.path.join(self.tmp.name, "rms.db"))
        db.execute("DROP INDEX idx_users_username")
        db.execute("UPDATE users SET username = NULL")   # as an older version left them
        db.commit()
        db.close()
        # starting the app again fills them in
        env = dict(os.environ, HORAN_RMS_GITHUB_API="http://127.0.0.1:9")
        out = subprocess.run([sys.executable, os.path.join(ROOT, "server.py"), "--data", self.tmp.name, "--list-users"],
                             env=env, capture_output=True, text=True, timeout=60)
        self.assertIn("jo.bloggs ", out.stdout)
        self.assertIn("jo.bloggs.two", out.stdout)


class TestChooseUsername(ServerCase):
    def test_people_from_before_choose_their_username(self):
        _, jo = self.c.post("/users", {"name": "Jo Bloggs", "password": "correct horse"})
        self.assertTrue(jo["username_chosen"])               # someone added now is told theirs
        db = sqlite3.connect(os.path.join(self.tmp.name, "rms.db"))
        db.execute("UPDATE users SET username_chosen = 0")   # as everyone from before usernames is
        db.commit()
        db.close()
        self.assertTrue(Client(self.port).get("/login-options")[1]["name_hint"])
        # they sign in with their name, as before, and are asked to choose a username
        jo_c = Client(self.port)
        status, r = jo_c.post("/login", {"username": "jo bloggs", "password": "correct horse"})
        self.assertEqual((status, r["choose_username"], r["username"]), (200, True, "jo.bloggs"))
        self.assertFalse(jo_c.get("/meta")[1]["user"]["username_chosen"])
        self.assertEqual(jo_c.put("/me/username", {"username": "no spaces allowed"})[0], 400)
        status, r = jo_c.put("/me/username", {"username": "JoB"})
        self.assertEqual((status, r["username"]), (200, "job"))
        self.assertTrue(jo_c.get("/meta")[1]["user"]["username_chosen"])
        self.assertIn("Chose the username job", jo_c.get("/activity")[1][0]["summary"])
        # from then on it's the username; the name no longer works, and the hint has gone
        self.assertEqual(Client(self.port).post("/login", {"username": "Jo Bloggs", "password": "correct horse"})[0], 401)
        status, r = Client(self.port).post("/login", {"username": "job", "password": "correct horse"})
        self.assertEqual((status, r["choose_username"]), (200, False))
        self.assertFalse(Client(self.port).get("/login-options")[1]["name_hint"])


class TestPasswords(ServerCase):
    def db(self):
        return sqlite3.connect(os.path.join(self.tmp.name, "rms.db"), timeout=15)

    def stored(self, uid):
        conn = self.db()
        try:
            return conn.execute("SELECT pin_hash FROM users WHERE id = ?", (uid,)).fetchone()[0]
        finally:
            conn.close()

    def test_passwords(self):
        c = self.c
        # rules for new passwords
        self.assertEqual(c.post("/users", {"name": "Admin", "password": "short"})[0], 400)
        self.assertEqual(c.post("/users", {"name": "Admin", "password": "password123"})[0], 400)
        self.assertEqual(c.post("/users", {"name": "Admin", "password": "aaaaaaaaaa"})[0], 400)
        self.assertEqual(c.post("/users", {"name": "Admin", "password": "x" * 500})[0], 400)
        self.assertEqual(c.post("/users", {"name": "Admin", "password": "correct horse"})[0], 200)
        r = c.post("/login", {"username": "admin", "password": "correct horse"})[1]
        self.assertEqual((r["ok"], r["weak"]), (True, False))

        # only a salted hash is stored, never the password, and two people with the same password differ
        h = self.stored(1)
        self.assertRegex(h, r"^pbkdf2_sha256\$600000\$[0-9a-f]{32}\$[0-9a-f]{64}$")
        self.assertNotIn("correct horse", h)
        _, sam = c.post("/users", {"name": "Sam", "password": "correct horse"})
        self.assertNotEqual(self.stored(sam["id"]), h)
        with open(os.path.join(self.tmp.name, "rms.db"), "rb") as f:
            self.assertNotIn(b"correct horse", f.read())

        # a short PIN from an older version still signs in, is re-hashed, and is flagged as weak
        salt = "00112233445566778899aabbccddeeff"
        old = salt + "$" + hashlib.pbkdf2_hmac("sha256", b"4321", bytes.fromhex(salt), 200_000).hex()
        conn = self.db()
        conn.execute("UPDATE users SET pin_hash = ? WHERE id = ?", (old, sam["id"]))
        conn.commit()
        conn.close()
        s = Client(self.port)
        r = s.post("/login", {"username": "Sam", "pin": "4321"})[1]
        self.assertEqual((r["ok"], r["weak"]), (True, True))
        self.assertTrue(self.stored(sam["id"]).startswith("pbkdf2_sha256$600000$"))

        # changing your own password needs the current one, and signs out your other devices
        other = Client(self.port)
        self.assertEqual(other.post("/login", {"username": "sam", "password": "4321"})[0], 200)
        self.assertEqual(s.put("/me/password", {"current": "wrong", "new": "battery staple"})[0], 400)
        self.assertEqual(s.put("/me/password", {"current": "4321", "new": "tiny"})[0], 400)
        self.assertEqual(s.put("/me/password", {"current": "4321", "new": "battery staple"})[0], 200)
        self.assertEqual(s.get("/jobs")[0], 200)
        self.assertEqual(other.get("/jobs")[0], 401)
        fresh = Client(self.port)
        self.assertEqual(fresh.post("/login", {"username": "sam", "password": "4321"})[0], 401)
        self.assertEqual(fresh.post("/login", {"username": "sam", "password": "battery staple"})[0], 200)
        # an admin can't read a password, only replace it
        self.assertFalse([u for u in c.get("/users")[1] if "pin_hash" in u or "password" in u])


def lan_ip():
    """An address of this machine that isn't the loopback one, if it has one."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sk:
            sk.connect(("10.255.255.255", 1))
            ip = sk.getsockname()[0]
        return None if ip.startswith("127.") else ip
    except OSError:
        return None


@unittest.skipUnless(shutil.which("openssl"), "needs the openssl tool")
class TestHttps(unittest.TestCase):
    """HTTPS with the app's own certificate."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.port = free_port()
        base = [sys.executable, os.path.join(ROOT, "server.py"), "--port", str(cls.port), "--data", cls.tmp.name]
        out = subprocess.run(base + ["--https", "on"], capture_output=True, text=True, timeout=120)
        assert out.returncode == 0, out.stderr
        cls.cli_output = out.stdout
        env = dict(os.environ, HORAN_RMS_GITHUB_API="http://127.0.0.1:9")
        cls.proc = subprocess.Popen(base + ["--host", "0.0.0.0", "--demo"], env=env,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        cls.tls = os.path.join(cls.tmp.name, "tls")
        cls.ctx = ssl.create_default_context(cafile=os.path.join(cls.tls, "ca.pem"))
        for _ in range(100):
            try:
                if cls.https("GET", "/api/meta")[0] == 200:
                    return
            except OSError:
                time.sleep(0.1)
        raise RuntimeError("https server did not start")

    @classmethod
    def tearDownClass(cls):
        cls.proc.terminate()
        cls.proc.wait(timeout=10)
        cls.tmp.cleanup()

    @classmethod
    def https(cls, method, path, body=None, host="localhost", ctx=None):
        conn = http.client.HTTPSConnection(host, cls.port, context=ctx or cls.ctx, timeout=30)
        conn.request(method, path, json.dumps(body) if body is not None else None, HDR)
        r = conn.getresponse()
        data = r.read()
        conn.close()
        return r.status, r, data

    def test_trusted_once_the_certificate_is_installed(self):
        for host in ("localhost", "127.0.0.1"):
            self.assertEqual(self.https("GET", "/api/meta", host=host)[0], 200)

    def test_not_trusted_without_it(self):
        with self.assertRaises(ssl.SSLCertVerificationError):
            self.https("GET", "/api/meta", ctx=ssl.create_default_context())

    def test_this_computer_can_still_use_plain_http(self):
        # The launchers and the browser on the computer running the app use http://127.0.0.1.
        self.assertEqual(Client(self.port).get("/meta")[0], 200)

    def test_other_devices_are_sent_to_https(self):
        ip = lan_ip()
        if not ip:
            self.skipTest("this machine has no network address")
        conn = http.client.HTTPConnection(ip, self.port, timeout=30)
        conn.request("GET", "/jobs?x=1", headers=HDR)
        r = conn.getresponse()
        r.read()
        self.assertEqual(r.status, 301)
        self.assertEqual(r.getheader("Location"), f"https://{ip}:{self.port}/jobs?x=1")
        # and a sign-in is never accepted over plain http from another device
        conn = http.client.HTTPConnection(ip, self.port, timeout=30)
        conn.request("POST", "/api/login", json.dumps({"passcode": "x"}), HDR)
        self.assertEqual(conn.getresponse().status, 400)

    def test_keys_are_private_and_never_served(self):
        if os.name == "posix":
            for name in ("ca-key.pem", "key.pem"):
                self.assertEqual(stat.S_IMODE(os.stat(os.path.join(self.tls, name)).st_mode), 0o600, name)
            self.assertEqual(stat.S_IMODE(os.stat(self.tls).st_mode), 0o700)
        status, r, data = self.https("GET", "/ca.crt")
        self.assertEqual(status, 200)
        self.assertTrue(data.startswith(b"-----BEGIN CERTIFICATE-----"))
        self.assertNotIn(b"PRIVATE KEY", data)

    def test_the_authority_cannot_vouch_for_internet_sites(self):
        # Even with the authority's key, a certificate for a real website is refused by anything that trusts it.
        d = self.tls
        key, csr, crt, cnf = (os.path.join(self.tmp.name, n) for n in ("evil.key", "evil.csr", "evil.crt", "evil.cnf"))
        with open(cnf, "w") as f:
            f.write("[req]\ndistinguished_name=dn\nprompt=no\n[dn]\nCN=www.example.com\n[v3]\nsubjectAltName=DNS:www.example.com\n")
        run = lambda *a: subprocess.run(["openssl"] + list(a), capture_output=True, text=True)
        self.assertEqual(run("ecparam", "-name", "prime256v1", "-genkey", "-noout", "-out", key).returncode, 0)
        self.assertEqual(run("req", "-new", "-key", key, "-config", cnf, "-out", csr).returncode, 0)
        self.assertEqual(run("x509", "-req", "-in", csr, "-CA", os.path.join(d, "ca.pem"), "-CAkey", os.path.join(d, "ca-key.pem"),
                             "-set_serial", "7", "-days", "5", "-extfile", cnf, "-extensions", "v3", "-out", crt).returncode, 0)
        bad = run("verify", "-CAfile", os.path.join(d, "ca.pem"), crt)
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("permitted subtree violation", bad.stdout + bad.stderr)
        good = run("verify", "-CAfile", os.path.join(d, "ca.pem"), os.path.join(d, "cert.pem"))
        self.assertEqual(good.returncode, 0, good.stderr)

    def test_settings_show_the_fingerprint(self):
        status, r, data = self.https("GET", "/api/network")
        h = json.loads(data)["https"]
        self.assertTrue(h["enabled"] and h["active"] and h["has_ca"])
        self.assertRegex(h["fingerprint"], r"^([0-9A-F]{2}:){31}[0-9A-F]{2}$")
        self.assertIn(h["fingerprint"], self.cli_output)
        self.assertIn("localhost", h["names"])

    def test_sign_in_cookie_is_https_only_over_https(self):
        status, r, data = self.https("POST", "/api/users", {"name": "Admin", "password": "correct horse"})
        self.assertEqual(status, 200, data)
        self.assertIn("Secure", r.getheader("Set-Cookie"))
        plain = Client(self.port)
        status, r, _ = plain.request("POST", "/api/login", {"username": "admin", "password": "correct horse"}, raw=True)
        self.assertEqual(status, 200)
        self.assertNotIn("Secure", r.getheader("Set-Cookie"))


class TestTailscale(unittest.TestCase):
    """The guided Tailscale setup, against stand-ins for the `tailscale` and `pkexec` programs."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.port = free_port()
        d = cls.tmp.name
        cls.bin, cls.state, cls.log = os.path.join(d, "bin"), os.path.join(d, "state.json"), os.path.join(d, "calls.log")
        os.mkdir(cls.bin)
        cls.write_state({"BackendState": "Stopped"})
        scripts = {
            "tailscale": '#!/bin/sh\ncase "$1" in status) cat "$TS_STATE";; *) echo "tailscale $*" >> "$TS_LOG";; esac\n',
            # the stand-in for the password prompt: note what would run as admin, and "start" the service
            "pkexec": '#!/bin/sh\necho "pkexec $*" >> "$TS_LOG"\n'
                      'echo \'{"BackendState": "NeedsLogin", "AuthURL": "https://login.tailscale.com/a/abc123"}\' > "$TS_STATE"\n',
        }
        for name, body in scripts.items():
            path = os.path.join(cls.bin, name)
            with open(path, "w") as f:
                f.write(body)
            os.chmod(path, 0o755)
        env = dict(os.environ, PATH=cls.bin + os.pathsep + os.environ.get("PATH", ""), TS_STATE=cls.state, TS_LOG=cls.log,
                   HORAN_RMS_GITHUB_API="http://127.0.0.1:9")
        cls.proc = subprocess.Popen([sys.executable, os.path.join(ROOT, "server.py"), "--port", str(cls.port),
                                     "--data", os.path.join(d, "data"), "--host", "0.0.0.0"], env=env,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        cls.c = Client(cls.port)
        for _ in range(100):
            try:
                if cls.c.get("/meta")[0] == 200:
                    return
            except OSError:
                time.sleep(0.1)
        raise RuntimeError("server did not start")

    @classmethod
    def tearDownClass(cls):
        cls.proc.terminate()
        cls.proc.wait(timeout=10)
        cls.tmp.cleanup()

    @classmethod
    def write_state(cls, state):
        with open(cls.state, "w") as f:
            json.dump(state, f)

    def status(self):
        return self.c.get("/tailscale?fresh=1")[1]

    @unittest.skipIf(sys.platform == "darwin", "the Mac path opens the Tailscale app instead")
    def test_setup_steps(self):
        # 1. installed but off
        t = self.status()
        self.assertEqual((t["installed"], t["state"], t["is_local"]), (True, "stopped", True))

        # 2. "Turn on": the system's password prompt is asked to start the service, then sign-in begins
        self.assertEqual(self.c.post("/tailscale/start")[0], 200)
        for _ in range(100):
            t = self.status()
            if not t["busy"]:
                break
            time.sleep(0.2)
        self.assertEqual(t["error"], "")
        self.assertEqual((t["state"], t["auth_url"]), ("needs_login", "https://login.tailscale.com/a/abc123"))
        with open(self.log) as f:
            calls = f.read()
        self.assertIn("pkexec /bin/sh -c", calls)
        self.assertIn("systemctl start tailscaled", calls)
        self.assertIn("tailscaled.sock", calls)   # waits for the service to be ready, not a fixed time
        self.assertIn("tailscale up", calls)

        # a sign-in link that isn't Tailscale's is never passed on
        self.write_state({"BackendState": "NeedsLogin", "AuthURL": "https://evil.example.com/login"})
        self.assertEqual(self.status()["auth_url"], "")

        # 3. signed in: this computer's Tailscale address is offered to other devices
        self.write_state({"BackendState": "Running",
                          "Self": {"TailscaleIPs": ["100.101.102.103", "fd7a:115c:a1e0::1"], "DNSName": "office-pc.tail1234.ts.net."}})
        t = self.status()
        self.assertEqual((t["state"], t["ips"], t["name"]), ("connected", ["100.101.102.103"], "office-pc.tail1234.ts.net"))
        self.assertIn(f"http://100.101.102.103:{self.port}/", self.c.get("/network")[1]["urls"])

        # its own Tailscale name is accepted as an address; anyone else's isn't
        self.assertEqual(self.c.request("GET", "/api/meta", headers={"Host": f"office-pc.tail1234.ts.net:{self.port}"})[0], 200)
        self.assertEqual(self.c.request("GET", "/api/meta", headers={"Host": f"evil.tail9999.ts.net:{self.port}"})[0], 403)

    def test_only_the_two_official_downloads(self):
        with open(os.path.join(ROOT, "server.py"), encoding="utf-8") as f:
            src = f.read()
        self.assertEqual(sorted(set(re.findall(r'TAILSCALE_\w+ = "(https://[^"]+)"', src))),
                         ["https://pkgs.tailscale.com/stable/Tailscale-latest-macos.pkg", "https://tailscale.com/install.sh"])


@unittest.skipUnless(sys.platform.startswith("linux") and shutil.which("openssl"), "server mode is Linux only; needs openssl")
class TestPagesAfterAnUpdate(ServerCase):
    def test_script_and_style_links_carry_the_version(self):
        # so a browser can't keep an old cached app.js with a new page after an update
        version = self.c.get("/meta")[1]["version"]
        for path in ("/", "/jobs"):
            data = self.c.request("GET", path, raw=True)[2].decode()
            for f in ("theme.js", "style.css", "app.js"):
                self.assertIn(f'/static/{f}?v={version}"', data, (path, f))
        status, r, data = self.c.request("GET", "/static/app.js?v=" + version, raw=True)
        self.assertEqual(status, 200)
        self.assertEqual(r.getheader("Cache-Control"), "no-cache")
        self.assertFalse(os.path.exists(os.path.join(ROOT, "fix_frontend_cache.py")))


@unittest.skipUnless(shutil.which("openssl"), "needs the openssl tool")
class TestHttpsFromAnotherDevice(unittest.TestCase):
    """An admin turns HTTPS on from another device (a server often has no screen), and a certificate that can't
    be used is reported in Settings instead of HTTPS quietly staying off."""

    PASSCODE = "network-passcode"

    def setUp(self):  # each test gets a fresh data folder
        self.setup_server()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self.stop)

    @classmethod
    def setup_server(cls):
        cls.ip = lan_ip()
        if not cls.ip:
            raise unittest.SkipTest("this machine has no network address")
        cls.tmp = tempfile.TemporaryDirectory()
        cls.port = free_port()
        cls.env = dict(os.environ, HORAN_RMS_GITHUB_API="http://127.0.0.1:9", HORAN_RMS_PASSCODE=cls.PASSCODE)
        cls.base = [sys.executable, os.path.join(ROOT, "server.py"), "--port", str(cls.port), "--data", cls.tmp.name]
        for args in (["--set-passcode"], ["--network", "on"]):
            out = subprocess.run(cls.base + args, env=cls.env, capture_output=True, text=True, timeout=120)
            assert out.returncode == 0, out.stderr
        cls.proc = None
        cls.cookie = ""

    def sign_in_as_admin(self):
        self.assertEqual(self.call("POST", "/api/login", {"passcode": self.PASSCODE})[0], 200)
        self.assertEqual(self.call("POST", "/api/users", {"name": "Admin", "password": "correct horse"})[0], 200)

    @classmethod
    def start(cls):
        cls.proc = subprocess.Popen(cls.base, env=cls.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        cls.wait_for("http")

    @classmethod
    def stop(cls):
        if cls.proc:
            cls.proc.terminate()
            cls.proc.wait(timeout=10)
            cls.proc = None

    @classmethod
    def wait_for(cls, scheme):
        for _ in range(150):
            try:
                if cls.call("GET", "/api/meta", scheme=scheme)[0] == 200:
                    return
            except OSError:
                pass
            time.sleep(0.1)
        raise RuntimeError(f"server did not answer over {scheme}")

    @classmethod
    def call(cls, method, path, body=None, scheme="http"):
        """A request from "another device", to the machine's network address."""
        if scheme == "https":
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE   # like a device that clicked through the warning
            conn = http.client.HTTPSConnection(cls.ip, cls.port, context=ctx, timeout=30)
        else:
            conn = http.client.HTTPConnection(cls.ip, cls.port, timeout=30)
        h = dict(HDR)
        if cls.cookie:
            h["Cookie"] = cls.cookie
        conn.request(method, path, json.dumps(body) if body is not None else None, h)
        r = conn.getresponse()
        data = r.read()
        if r.getheader("Set-Cookie"):
            cls.cookie = r.getheader("Set-Cookie").split(";")[0]
        conn.close()
        try:
            return r.status, json.loads(data)
        except ValueError:
            return r.status, data

    def test_turn_on_from_another_device(self):
        self.start()
        self.sign_in_as_admin()
        n = self.call("GET", "/api/network")[1]
        self.assertEqual((n["is_local"], n["https"]["active"]), (False, False))

        status, n = self.call("PUT", "/api/network/https", {"enabled": True})
        self.assertEqual(status, 200, n)
        self.assertTrue(n["restarting"])
        time.sleep(1.5)
        self.wait_for("https")
        n = self.call("GET", "/api/network", scheme="https")[1]
        self.assertEqual((n["https"]["enabled"], n["https"]["active"], n["https"]["error"]), (True, True, ""))
        self.assertEqual(self.call("GET", "/jobs")[0], 301)   # plain http is sent to https
        # ...except setting a device up to trust the certificate, which holds no secret
        status, page = self.call("GET", "/trust")
        self.assertEqual(status, 200)
        self.assertIn(b"Install in Firefox", page)
        self.assertEqual(self.call("GET", "/ca.crt")[0], 200)
        self.assertEqual(self.call("GET", "/static/trust.css")[0], 200)
        self.assertEqual(self.call("POST", "/api/login", {"passcode": self.PASSCODE})[0], 400)   # never a sign-in

        # and back off again, over https
        status, n = self.call("PUT", "/api/network/https", {"enabled": False}, scheme="https")
        self.assertEqual(status, 200, n)
        time.sleep(1.5)
        self.wait_for("http")
        self.assertFalse(self.call("GET", "/api/network")[1]["https"]["active"])

    def test_a_certificate_that_cant_be_used_is_reported(self):
        out = subprocess.run(self.base + ["--https", "on"], env=self.env, capture_output=True, text=True, timeout=120)
        self.assertEqual(out.returncode, 0, out.stderr)
        # later, a certificate of your own that can't be used is put in the data folder
        tls = os.path.join(self.tmp.name, "tls")
        for name in ("own-cert.pem", "own-key.pem"):
            with open(os.path.join(tls, name), "w") as f:
                f.write("not a certificate\n")
        # the app still starts, on plain http, and Settings says why
        self.start()
        self.sign_in_as_admin()
        h = self.call("GET", "/api/network")[1]["https"]
        self.assertEqual((h["enabled"], h["active"]), (True, False))
        self.assertTrue(h["error"])
        # trying again from Settings says what's wrong instead of restarting into the same problem
        status, body = self.call("PUT", "/api/network/https", {"enabled": True})
        self.assertEqual(status, 400, body)
        self.assertIn("certificate", body["error"])
        # and the command line refuses too
        out = subprocess.run(self.base + ["--https", "on"], env=self.env, capture_output=True, text=True, timeout=120)
        self.assertEqual(out.returncode, 1)


class TestTailscaleFromAnotherDevice(unittest.TestCase):
    """On a server with no screen, an admin sets Tailscale up from another device: over HTTPS, as a named admin,
    with the server's admin password (stand-ins for `sudo` and `tailscale` here)."""

    PASSCODE, SUDO = "network-passcode", "server-secret"

    @classmethod
    def setUpClass(cls):
        cls.ip = lan_ip()
        if not cls.ip:
            raise unittest.SkipTest("this machine has no network address")
        cls.tmp = tempfile.TemporaryDirectory()
        cls.port = free_port()
        d = cls.tmp.name
        cls.data = os.path.join(d, "data")
        cls.bin, cls.state, cls.log = os.path.join(d, "bin"), os.path.join(d, "state.json"), os.path.join(d, "calls.log")
        os.mkdir(cls.bin)
        with open(cls.state, "w") as f:
            json.dump({"BackendState": "Stopped"}, f)
        scripts = {
            "tailscale": '#!/bin/sh\ncase "$1" in status) cat "$TS_STATE";; *) echo "tailscale $*" >> "$TS_LOG";; esac\n',
            "sudo": '#!/bin/sh\n[ "$1" = "-k" ] && [ $# -eq 1 ] && exit 0\nread pw\n'
                    'if [ "$pw" != "server-secret" ]; then echo "Sorry, try again." >&2; exit 1; fi\n'
                    'shift 5\necho "sudo $*" >> "$TS_LOG"\n[ "$1" = "true" ] && exit 0\n'
                    'echo \'{"BackendState": "NeedsLogin", "AuthURL": "https://login.tailscale.com/a/xyz"}\' > "$TS_STATE"\n',
        }
        for name, body in scripts.items():
            path = os.path.join(cls.bin, name)
            with open(path, "w") as f:
                f.write(body)
            os.chmod(path, 0o755)
        env = dict(os.environ, PATH=cls.bin + os.pathsep + os.environ.get("PATH", ""), TS_STATE=cls.state, TS_LOG=cls.log,
                   HORAN_RMS_GITHUB_API="http://127.0.0.1:9", HORAN_RMS_PASSCODE=cls.PASSCODE)
        base = [sys.executable, os.path.join(ROOT, "server.py"), "--port", str(cls.port), "--data", cls.data]
        for args in (["--set-passcode"], ["--network", "on"], ["--https", "on"]):
            out = subprocess.run(base + args, env=env, capture_output=True, text=True, timeout=120)
            assert out.returncode == 0, out.stderr
        cls.proc = subprocess.Popen(base + ["--headless"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        cls.cookie = ""
        for _ in range(100):
            try:
                if cls.call("GET", "/api/meta")[0] == 200:
                    return
            except OSError:
                time.sleep(0.1)
        raise RuntimeError("server did not start")

    @classmethod
    def tearDownClass(cls):
        cls.proc.terminate()
        cls.proc.wait(timeout=10)
        cls.tmp.cleanup()

    @classmethod
    def call(cls, method, path, body=None):
        """A request from "another device": to the machine's network address, over https."""
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE   # like a device that clicked through the warning
        conn = http.client.HTTPSConnection(cls.ip, cls.port, context=ctx, timeout=30)
        h = dict(HDR)
        if cls.cookie:
            h["Cookie"] = cls.cookie
        conn.request(method, path, json.dumps(body) if body is not None else None, h)
        r = conn.getresponse()
        data = r.read()
        if r.getheader("Set-Cookie"):
            cls.cookie = r.getheader("Set-Cookie").split(";")[0]
        conn.close()
        try:
            return r.status, json.loads(data)
        except ValueError:
            return r.status, data

    def test_setup_from_another_device(self):
        call = self.call
        # signed in with only the shared passcode: not enough
        self.assertEqual(call("POST", "/api/login", {"passcode": self.PASSCODE})[0], 200)
        t = call("GET", "/api/tailscale?fresh=1")[1]
        self.assertEqual((t["is_local"], t["remote_ok"]), (False, False))
        self.assertIn("named admin", t["remote_why"])
        self.assertEqual(call("POST", "/api/tailscale/start", {"password": self.SUDO})[0], 403)

        # as a named admin, over https: allowed, with the server's admin password
        self.assertEqual(call("POST", "/api/users", {"name": "Admin", "password": "correct horse"})[0], 200)
        self.assertTrue(call("GET", "/api/tailscale?fresh=1")[1]["remote_ok"])
        self.assertEqual(call("POST", "/api/tailscale/start", {})[0], 400)
        status, body = call("POST", "/api/tailscale/start", {"password": "wrong"})
        self.assertEqual((status, body["error"]), (400, "That isn't the server's admin password"))
        self.assertFalse(os.path.exists(self.log))   # nothing was run

        self.assertEqual(call("POST", "/api/tailscale/start", {"password": self.SUDO})[0], 200)
        for _ in range(100):
            t = call("GET", "/api/tailscale?fresh=1")[1]
            if not t["busy"]:
                break
            time.sleep(0.2)
        self.assertEqual(t["error"], "")
        self.assertEqual((t["state"], t["auth_url"]), ("needs_login", "https://login.tailscale.com/a/xyz"))
        with open(self.log) as f:
            calls = f.read()
        self.assertIn("sudo /bin/sh -c", calls)
        self.assertIn("systemctl start tailscaled", calls)

        # the server's admin password is used once and kept nowhere
        self.assertNotIn(self.SUDO, calls)
        for base, _dirs, files in os.walk(self.data):
            for fn in files:
                with open(os.path.join(base, fn), "rb") as f:
                    self.assertNotIn(self.SUDO.encode(), f.read(), fn)
        self.assertNotIn(self.SUDO, json.dumps(call("GET", "/api/activity?limit=100")[1]))

        # and it can't be guessed through the app: five wrong tries, then a 15 minute wait
        seen = [call("POST", "/api/tailscale/start", {"password": f"guess{i}"})[0] for i in range(6)]
        self.assertEqual(seen[-1], 429)
        self.assertEqual(call("POST", "/api/tailscale/start", {"password": self.SUDO})[0], 429)


class TestJobs(ServerCase):
    def test_totals_with_and_without_vat(self):
        job = self.new_job()
        spk = self.product("AUD-LA12")
        self.c.post(f"/jobs/{job['id']}/items", {"product_id": spk["id"], "quantity": 2})
        t = self.c.get(f"/jobs/{job['id']}")[1]["totals"]
        self.assertEqual(t["net"], 2 * spk["day_rate"] * 2)
        self.assertAlmostEqual(t["vat"], round(t["net"] * 0.2, 2))
        self.assertAlmostEqual(t["total"], t["net"] + t["vat"])
        self.assertEqual(self.c.put("/settings", {"vat_registered": "0"})[0], 200)
        try:
            t = self.c.get(f"/jobs/{job['id']}")[1]["totals"]
            self.assertEqual((t["vat"], t["total"], t["vat_registered"]), (0, t["net"], False))
            status, _, data = self.c.request("POST", "/api/invoices/export", {"ids": [job["id"]], "format": "generic"}, raw=True)
            row = data.decode("utf-8-sig").splitlines()[1]
            self.assertIn(",0.00,", row)
        finally:
            self.c.put("/settings", {"vat_registered": "1"})
        self.assertGreater(self.c.get(f"/jobs/{job['id']}")[1]["totals"]["vat"], 0)

    def test_client_job_numbers(self):
        _, c = self.c.post("/contacts", {"name": "Acme", "job_prefix": "ACME-"})
        a = self.new_job(contact_id=c["id"])["number"]
        b = self.new_job(contact_id=c["id"])["number"]
        other = self.new_job()["number"]
        self.assertEqual((a, b), ("ACME-1", "ACME-2"))
        self.assertTrue(other.startswith("HAV-"))
        self.assertEqual(self.c.put(f"/contacts/{c['id']}", {"job_prefix": "A B"})[0], 400)

    def test_flight_case_packing(self):
        spk = self.product("AUD-LA12")
        _, trunk = self.c.post("/products", {"name": "Trunk", "item_type": "case", "sku": "TRUNK-T", "weight_kg": 12})
        job = self.new_job()
        jid = job["id"]
        self.c.post(f"/jobs/{jid}/items", {"product_id": spk["id"], "quantity": 2})
        _, r = self.c.post(f"/jobs/{jid}/check/scan", {"code": "TRUNK-T", "dir": "out"})
        self.assertEqual(r["result"], "case")
        _, r = self.c.post(f"/jobs/{jid}/cases", {"code": "TRUNK-T"})
        cid = r["open_case"]["id"]
        for _ in range(2):
            _, r = self.c.post(f"/jobs/{jid}/check/scan", {"code": "AUD-LA12", "dir": "out", "case_id": cid})
            self.assertEqual(r["result"], "ok")
        self.assertEqual(r["open_case"]["total_kg"], 12 + 2 * spk["weight_kg"])
        _, r = self.c.post(f"/jobs/{jid}/check/scan", {"code": "close-case", "dir": "out", "case_id": cid})
        self.assertEqual(r["result"], "case_closed")
        cases = self.c.get(f"/jobs/{jid}")[1]["cases"]
        self.assertEqual(len(cases), 1)
        self.assertEqual(cases[0]["items"][0]["quantity"], 2)
        # the close code can't also be an item's barcode
        self.assertEqual(self.c.post("/products", {"name": "x", "sku": "CLOSE-CASE"})[0], 400)

    def test_history_is_per_job(self):
        a, b = self.new_job(name="History A"), self.new_job(name="History B")
        self.c.put(f"/jobs/{a['id']}", {"notes": "only on A"})
        self.c.put(f"/jobs/{b['id']}", {"notes": "only on B"})
        entries = self.c.get(f"/activity?job={a['id']}&limit=100")[1]
        self.assertTrue(entries)
        self.assertTrue(all(e["job_id"] == a["id"] for e in entries))

    def test_roi_history(self):
        spk = self.product("AUD-SUB18")
        job = self.new_job(start_date="2020-06-01", end_date="2020-06-03", discount_pct=10)
        self.c.post(f"/jobs/{job['id']}/items", {"product_id": spk["id"], "quantity": 4})
        self.c.put(f"/jobs/{job['id']}", {"status": "returned"})
        h = self.c.get(f"/products/{spk['id']}/roi")[1]["history"]
        self.assertEqual(h["all"]["unit_days"], 12)
        self.assertAlmostEqual(h["all"]["revenue"], 4 * 3 * spk["day_rate"] * 0.9)


class TestDiscountsAndTimes(ServerCase):
    def priced_job(self, **extra):
        job = self.new_job(**extra)
        _, job = self.c.post(f"/jobs/{job['id']}/items", {"product_id": self.product("AUD-LA12")["id"], "quantity": 2})
        self.assertGreater(job["totals"]["gross"], 0)
        return job

    def test_percentage_discount_on_the_whole_job(self):
        job = self.priced_job()
        gross = job["totals"]["gross"]
        status, job = self.c.put(f"/jobs/{job['id']}", {"discount_pct": 10, "discount_amount": 0})
        self.assertEqual(status, 200, job)
        t = job["totals"]
        self.assertEqual((t["discount"], t["discount_label"]), (round(gross * 0.1, 2), "10%"))
        self.assertEqual(t["net"], round(gross * 0.9, 2))

    def test_fixed_amount_discount_replaces_a_percentage(self):
        job = self.priced_job()
        gross = job["totals"]["gross"]
        self.c.put(f"/jobs/{job['id']}", {"discount_pct": 10})
        status, job = self.c.put(f"/jobs/{job['id']}", {"discount_amount": 25, "discount_pct": 0})
        self.assertEqual(status, 200, job)
        self.assertEqual((job["discount_pct"], job["discount_amount"]), (0, 25))
        t = job["totals"]
        self.assertEqual((t["discount"], t["discount_label"], t["net"]), (25, "", round(gross - 25, 2)))
        self.assertAlmostEqual(t["discount_share_pct"], 100 * 25 / gross, places=3)
        # never more than the job itself
        job = self.c.put(f"/jobs/{job['id']}", {"discount_amount": 10 ** 6})[1]
        self.assertEqual((job["totals"]["discount"], job["totals"]["net"]), (gross, 0))
        # and setting a percentage again clears the amount
        job = self.c.put(f"/jobs/{job['id']}", {"discount_pct": 5})[1]
        self.assertEqual((job["discount_pct"], job["discount_amount"]), (5, 0))
        # it's on the printed quote
        status, r, data = self.c.request("POST", "/api/invoices/pdf", {"ids": [job["id"]], "doc": "quote"}, raw=True)
        self.assertEqual(status, 200)
        text = b"".join(zlib.decompress(m) for m in re.findall(rb"stream\n(.*?)\nendstream", data, re.S))
        self.assertIn(rb"Discount \(5%\)", text)   # brackets are escaped in PDF text

    def test_discounts_are_checked(self):
        job = self.priced_job()
        for body in ({"discount_pct": 120}, {"discount_pct": -1}, {"discount_amount": -5},
                     {"discount_pct": 5, "discount_amount": 5}):
            self.assertEqual(self.c.put(f"/jobs/{job['id']}", body)[0], 400, body)

    def test_start_and_end_times(self):
        job = self.new_job(start_time="9:00", end_time="18:30")
        self.assertEqual((job["start_time"], job["end_time"]), ("09:00", "18:30"))
        job = self.c.put(f"/jobs/{job['id']}", {"end_time": ""})[1]
        self.assertEqual((job["start_time"], job["end_time"]), ("09:00", ""))
        self.assertEqual(self.c.put(f"/jobs/{job['id']}", {"start_time": "25:00"})[0], 400)
        # a one-day job can't end before it starts; over several days it can
        one = self.new_job(start_date="2030-02-01", end_date="2030-02-01")
        self.assertEqual(self.c.put(f"/jobs/{one['id']}", {"start_time": "19:00", "end_time": "08:00"})[0], 400)
        self.assertEqual(self.c.put(f"/jobs/{job['id']}", {"start_time": "19:00", "end_time": "08:00"})[0], 200)
        # a copy keeps the times
        status, copy = self.c.post(f"/jobs/{job['id']}/duplicate", {})
        self.assertEqual(status, 200, copy)
        self.assertEqual((copy["start_time"], copy["end_time"]), ("19:00", "08:00"))


class TestCategories(ServerCase):
    def add(self, name, category, subcategory=""):
        status, p = self.c.post("/products", {"name": name, "category": category, "subcategory": subcategory})
        self.assertEqual(status, 200, p)
        return p

    def cat_of(self, p):
        p = self.c.get(f"/products/{p['id']}")[1]
        p = p.get("product", p)
        return p["category"], p["subcategory"]

    def move(self, src, dst):
        return self.c.put("/categories", {"from": src, "to": dst})

    def test_rename_a_category_and_a_subcategory(self):
        a = self.add("Par can", "Test lights")
        b = self.add("Moving head", "Test lights", "Movers")
        status, r = self.move({"category": "test LIGHTS"}, {"category": "Test lighting"})   # any case finds it
        self.assertEqual((status, r["changed"]), (200, 2), r)
        self.assertEqual((self.cat_of(a), self.cat_of(b)), (("Test lighting", ""), ("Test lighting", "Movers")))
        self.move({"category": "Test lighting", "subcategory": "Movers"}, {"category": "Test lighting", "subcategory": "Moving heads"})
        self.assertEqual(self.cat_of(b), ("Test lighting", "Moving heads"))
        names = {c["name"]: c for c in self.c.get("/categories")[1]}
        self.assertEqual(names["Test lighting"]["count"], 2)
        self.assertEqual([s["name"] for s in names["Test lighting"]["subcategories"]], ["Moving heads"])
        self.assertIn("Renamed subcategory", self.c.get("/activity")[1][0]["summary"])

    def test_put_a_category_inside_another(self):
        a = self.add("Hazer", "Effects")
        b = self.add("Confetti cannon", "Effects", "Pyro")
        self.add("Strobe", "Lamps")
        self.assertEqual(self.move({"category": "Effects"}, {"category": "Lamps", "subcategory": "Effects"})[0], 200)
        self.assertEqual((self.cat_of(a), self.cat_of(b)), (("Lamps", "Effects"), ("Lamps", "Effects - Pyro")))
        self.assertNotIn("Effects", [c["name"] for c in self.c.get("/categories")[1]])
        # and back out: a subcategory made a main category of its own
        self.move({"category": "Lamps", "subcategory": "Effects"}, {"category": "Effects"})
        self.assertEqual(self.cat_of(a), ("Effects", ""))
        # move a subcategory to another category
        self.move({"category": "Lamps", "subcategory": "Effects - Pyro"}, {"category": "Effects", "subcategory": "Pyro"})
        self.assertEqual(self.cat_of(b), ("Effects", "Pyro"))

    def test_moves_are_checked(self):
        self.add("Thing", "Bits")
        self.assertEqual(self.move({"category": "Bits"}, {"category": ""})[0], 400)
        self.assertEqual(self.move({"category": "Bits"}, {"category": "Bits", "subcategory": "Bits"})[0], 400)
        self.assertEqual(self.move({"category": "No such category"}, {"category": "X"})[0], 404)
        self.assertEqual(self.move({"category": "Bits"}, {"category": "x" * 81})[0], 400)

    def test_the_icon_goes_with_a_renamed_category(self):
        self.add("Widget", "Gadgets")
        self.assertEqual(self.c.put("/icons", {"target": "cat:Gadgets", "lib": "star"})[0], 200)
        self.move({"category": "Gadgets"}, {"category": "Gizmos"})
        icons = self.c.get("/settings")[1]["custom_icons"]
        self.assertIn("cat:gizmos", icons)
        self.assertNotIn("cat:gadgets", icons)


class FakeZoho:
    """A stand-in for Zoho's sign-in and Books API, recording what the app sends."""

    def __init__(self):
        self.calls = []
        fake = self

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _reply(self, obj):
                body = json.dumps(obj).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                fake.calls.append(("GET", self.path, None))
                if self.path.startswith("/books/v3/contacts"):
                    return self._reply({"code": 0, "contacts": [{"contact_id": "C1", "contact_name": "Zed Events",
                                                                 "company_name": "Zed Events"}]})
                self._reply({"code": 0})

            def do_POST(self):
                n = int(self.headers.get("Content-Length") or 0)
                raw = self.rfile.read(n).decode() if n else ""
                if self.path.startswith("/oauth/v2/token"):
                    return self._reply({"access_token": "tok", "expires_in": 3600})
                body = json.loads(raw) if raw else {}
                fake.calls.append(("POST", self.path, body))
                if self.path.startswith("/books/v3/invoices"):
                    return self._reply({"code": 0, "invoice": {"invoice_id": "I1", "total": 1,
                                                               "invoice_number": body.get("invoice_number") or "INV-000009"}})
                if self.path.startswith("/books/v3/estimates"):
                    return self._reply({"code": 0, "estimate": {"estimate_id": "E1", "total": 1,
                                                                "estimate_number": body.get("estimate_number") or "EST-1"}})
                self._reply({"code": 0})
            do_PUT = do_POST

        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def last(self, prefix):
        return next(c for c in reversed(self.calls) if c[0] == "POST" and c[1].startswith(prefix))


class TestInvoicingAndZoho(ServerCase):
    def connect_zoho(self):
        self.zoho = FakeZoho()
        self.addCleanup(self.zoho.server.shutdown)
        db = sqlite3.connect(os.path.join(self.tmp.name, "rms.db"))
        for k, v in {"zoho_accounts_url": self.zoho.url, "zoho_api_domain": self.zoho.url, "zoho_client_id": "id",
                     "zoho_client_secret": "secret", "zoho_refresh_token": "refresh", "zoho_org_id": "42"}.items():
            db.execute("INSERT INTO settings(key, value) VALUES(?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value", (k, v))
        db.commit()
        db.close()
        self.c.put("/zoho", {"numbering": "app"})   # the default: Zoho takes the app's numbers

    def zed_job(self, **extra):
        status, c = self.c.post("/contacts", {"name": "Zed Events", "company": "Zed Events", **extra.pop("client", {})})
        self.assertEqual(status, 200, c)
        job = self.new_job(contact_id=c["id"], reference="PO-778", **extra)
        _, job = self.c.post(f"/jobs/{job['id']}/items", {"product_id": self.product("AUD-LA12")["id"], "quantity": 1})
        return job

    def test_client_invoice_prefix_and_payment_terms(self):
        job = self.zed_job(client={"invoice_prefix": "ZED-", "payment_terms": "0"})
        inv = self.c.get(f"/jobs/{job['id']}")[1]["invoice"]
        self.assertEqual((inv["number"], inv["terms"], inv["due"]), (f"ZED-{job['number']}", "Due on receipt", inv["date"]))
        cid = job["contact_id"]
        self.c.put(f"/contacts/{cid}", {"name": "Zed Events", "payment_terms": "eom", "invoice_prefix": ""})
        inv = self.c.get(f"/jobs/{job['id']}")[1]["invoice"]
        d = dt.date.fromisoformat(inv["date"])
        nxt = (d.replace(day=1) + dt.timedelta(days=32)).replace(day=1)
        self.assertEqual(inv["due"], ((nxt + dt.timedelta(days=32)).replace(day=1) - dt.timedelta(days=1)).isoformat())
        self.assertEqual(inv["terms"], "Due end of next month")
        self.assertFalse(inv["number"].startswith("ZED-"))
        self.assertEqual(self.c.put(f"/contacts/{cid}", {"name": "Zed Events", "payment_terms": "net-ish"})[0], 400)
        self.assertEqual(self.c.put(f"/contacts/{cid}", {"name": "Zed Events", "invoice_prefix": "has space"})[0], 400)

    def test_an_issued_invoice_keeps_its_due_date(self):
        job = self.zed_job(client={"payment_terms": "30"})
        self.assertEqual(self.c.post("/invoices/issue", {"ids": [job["id"]]})[0], 200)
        before = self.c.get(f"/jobs/{job['id']}")[1]["invoice"]
        self.assertTrue(before["issued"])
        # the client's terms change afterwards: the invoice already sent doesn't
        self.c.put(f"/contacts/{job['contact_id']}", {"name": "Zed Events", "payment_terms": "0"})
        after = self.c.get(f"/jobs/{job['id']}")[1]["invoice"]
        self.assertEqual((after["due"], after["terms"]), (before["due"], "Net 30"))

    def test_zoho_invoice_uses_the_job_number_and_the_client_po(self):
        self.connect_zoho()
        job = self.zed_job(start_date="2030-05-01", end_date="2030-05-02", status="confirmed")
        status, out = self.c.post(f"/jobs/{job['id']}/zoho", {})
        self.assertEqual(status, 200, out)
        method, path, body = self.zoho.last("/books/v3/invoices")
        self.assertIn("ignore_auto_number_generation=true", path)
        self.assertEqual(body["invoice_number"], job["number"])        # the same number in both places
        self.assertEqual(body["reference_number"], "PO-778")           # Zoho's Order Number is the client's PO
        self.assertEqual((body["payment_terms"], body["payment_terms_label"]), (30, "Net 30"))
        # sending it doesn't mark the job Invoiced (or hide it, or free its kit) unless you ask
        self.assertEqual((out["status"], out["zoho_invoice_number"]), ("confirmed", job["number"]))
        self.assertEqual(self.c.get("/jobs?status=confirmed")[0], 200)
        self.assertIn(job["id"], [j["id"] for j in self.c.get("/jobs?status=confirmed")[1]])
        out = self.c.post(f"/jobs/{job['id']}/zoho", {"mark_invoiced": True})[1]
        self.assertEqual(out["status"], "invoiced")
        # or let Zoho number its own invoices
        self.c.put("/zoho", {"numbering": "zoho"})
        self.c.post(f"/jobs/{job['id']}/zoho", {})
        self.assertNotIn("invoice_number", self.zoho.last("/books/v3/invoices")[2])

    def test_zoho_quote(self):
        self.connect_zoho()
        job = self.zed_job()
        status, out = self.c.post(f"/jobs/{job['id']}/zoho/estimate", {})
        self.assertEqual(status, 200, out)
        _, path, body = self.zoho.last("/books/v3/estimates")
        self.assertEqual((body["estimate_number"], body["reference_number"]), (job["number"], "PO-778"))
        self.assertIn("expiry_date", body)
        self.assertNotIn("due_date", body)
        self.assertEqual((out["zoho_estimate_number"], out["status"]), (job["number"], "quote"))  # an enquiry is now quoted
        self.c.post(f"/jobs/{job['id']}/zoho/estimate", {})
        self.assertTrue(self.zoho.last("/books/v3/estimates/E1"))   # the second time updates it
        out = self.c.post(f"/jobs/{job['id']}/zoho/estimate/unlink", {})[1]
        self.assertIsNone(out["zoho_estimate_id"])

    def test_invoicing_ahead_keeps_the_job_and_its_kit(self):
        job = self.zed_job(start_date="2031-01-10", end_date="2031-01-11", status="confirmed")
        status, r, _ = self.c.request("POST", "/api/invoices/pdf", {"ids": [job["id"]], "doc": "invoice", "mark_invoiced": True}, raw=True)
        self.assertEqual(status, 200)
        self.assertEqual(self.c.get(f"/jobs/{job['id']}")[1]["status"], "confirmed")   # still to happen
        old = self.zed_job(start_date="2020-01-10", end_date="2020-01-11", status="returned")
        self.c.request("POST", "/api/invoices/pdf", {"ids": [old["id"]], "doc": "invoice", "mark_invoiced": True}, raw=True)
        self.assertEqual(self.c.get(f"/jobs/{old['id']}")[1]["status"], "invoiced")


class TestPatch(ServerCase):
    def test_lights_frequencies_and_audio(self):
        c = self.c
        _, light = c.post("/products", {"name": "Wash Light", "sku": "LX-T-WASH", "quantity": 8, "patch_kind": "lighting",
                                        "dmx_modes": [{"name": "Standard", "channels": 16}, {"name": "Extended", "channels": 24}]})
        self.assertEqual((light["patch_kind"], light["dmx_channels"]), ("lighting", 16))   # the first mode is its footprint
        self.assertEqual(c.put(f"/products/{light['id']}", {"dmx_modes": [{"name": "Huge", "channels": 600}]})[0], 400)
        _, spot = c.post("/products", {"name": "Spot", "sku": "LX-T-SPOT", "quantity": 4, "dmx_channels": 12})   # an older light: no modes
        _, mic = c.post("/products", {"name": "Radio Mic", "sku": "RF-T-MIC", "quantity": 4, "wireless": 1, "patch_kind": "audio",
                                      "rf_band": "G50 470–534 MHz"})
        job = self.new_job()
        c.post(f"/jobs/{job['id']}/items", {"product_id": light["id"], "quantity": 2})
        job = c.post(f"/jobs/{job['id']}/items", {"product_id": mic["id"], "quantity": 2})[1]
        status, p = c.get(f"/jobs/{job['id']}/patch")
        self.assertEqual(status, 200, p)
        fx = {f["id"]: f for f in p["fixtures"]}
        self.assertEqual([m["channels"] for m in fx[light["id"]]["modes"]], [16, 24])
        self.assertEqual(fx[spot["id"]]["modes"], [{"name": "12 ch", "channels": 12}])
        self.assertEqual(len(p["lights"]), 2)                          # what's on the job, before anything is saved
        self.assertEqual(p["on_job"], [{"product_id": light["id"], "name": "Wash Light", "count": 2}])
        self.assertEqual(p["rf"][0]["range"], [470.0, 534.0])
        ri = p["rf"][0]["item_id"]
        lights = [{"id": "L1", "product_id": light["id"], "mode": 0, "u": 1, "a": 1, "n": "FOH 1"},
                  {"id": "L2", "product_id": light["id"], "mode": 1, "u": 1, "a": 17},
                  {"id": "L3", "product_id": light["id"], "mode": 0, "u": 2, "a": 1},
                  {"id": "L4", "product_id": spot["id"], "u": 2, "a": 17}]
        status, p = c.put(f"/jobs/{job['id']}/patch", {
            "lights": lights,
            "rf": [{"item_id": ri, "units": [{"f": "606.5", "n": "Presenter"}, {"f": ""}]}],
            "audio": {"inputs": [{"ch": "1", "source": "Kick", "mic": "Beta 91", "phantom": "Y"}, {"ch": "", "source": ""}],
                      "outputs": [{"out": "1", "dest": "Wedge 1"}]}})
        self.assertEqual(status, 200, p)
        self.assertEqual([(x["u"], x["a"], x["mode"]) for x in p["lights"]], [(1, 1, 0), (1, 17, 1), (2, 1, 0), (2, 17, 0)])
        self.assertEqual(p["lights"][0]["n"], "FOH 1")
        self.assertEqual(p["rf"][0]["units"][0]["f"], "606.500")
        self.assertEqual(len(p["audio"]["inputs"]), 1)                 # empty lines are dropped
        self.assertEqual(p["audio"]["outputs"][0]["dest"], "Wedge 1")
        # lights the job didn't have go on it (and so the prep list), on lines that follow the patch
        def patch_lines():
            return {it["product_id"]: it["quantity"] for it in c.get(f"/jobs/{job['id']}")[1]["items"]
                    if json.loads(it.get("meta") or "{}").get("role") == "patch-light"}
        self.assertEqual(patch_lines(), {light["id"]: 1, spot["id"]: 1})
        c.put(f"/jobs/{job['id']}/patch", {"lights": lights[:2]})
        self.assertEqual(patch_lines(), {})
        for bad in ({"lights": [{"product_id": light["id"], "mode": 1, "u": 1, "a": 500}]},   # 24 channels from 500 runs past 512
                    {"lights": [{"product_id": light["id"], "u": 1, "a": 0}]},
                    {"lights": [{"product_id": 999999}]},
                    {"rf": [{"item_id": ri, "units": [{"f": "loud"}]}]}):
            self.assertEqual(c.put(f"/jobs/{job['id']}/patch", bad)[0], 400, bad)

    def test_barcodes_list(self):
        c = self.c
        _, p = c.post("/products", {"name": "Barcode Speaker", "sku": "BC-SPK", "quantity": 0})
        c.post(f"/products/{p['id']}/assets", {"asset_number": "BC-SPK-001"})
        codes = {x["code"]: x for x in c.get("/barcodes/all")[1]}
        self.assertEqual((codes["BC-SPK"]["kind"], codes["BC-SPK"]["product_id"]), ("item", p["id"]))
        self.assertEqual((codes["BC-SPK-001"]["kind"], codes["BC-SPK-001"]["name"]), ("unit", "Barcode Speaker"))


class TestPackageDocs(ServerCase):
    def test_chosen_package_items_are_listed_on_quotes(self):
        c = self.c
        _, desk = c.post("/products", {"name": "Doc SQ5 Desk", "sku": "DOC-SQ5", "quantity": 2, "day_rate": 50})
        _, box = c.post("/products", {"name": "Doc AR2412", "sku": "DOC-AR", "quantity": 2, "day_rate": 30})
        _, lead = c.post("/products", {"name": "Doc IEC Lead", "sku": "DOC-IEC", "quantity": 20, "day_rate": 1})
        _, pkg = c.post("/products", {"name": "Doc SQ5 Package", "sku": "DOC-PKG", "item_type": "package", "day_rate": 60})
        for pid, q in ((desk["id"], 1), (box["id"], 1), (lead["id"], 2)):
            pkg = c.post(f"/products/{pkg['id']}/components", {"product_id": pid, "quantity": q})[1]
        comp = {x["product_id"]: x for x in pkg["components"]}
        self.assertEqual(comp[desk["id"]]["show_on_docs"], 0)
        c.put(f"/components/{comp[desk['id']]['id']}", {"show_on_docs": True})
        pkg = c.put(f"/components/{comp[lead['id']]['id']}", {"show_on_docs": True})[1]
        self.assertEqual(sorted(x["product_id"] for x in pkg["components"] if x["show_on_docs"]), sorted([desk["id"], lead["id"]]))
        job = self.new_job()
        job = c.post(f"/jobs/{job['id']}/items", {"product_id": pkg["id"], "quantity": 2})[1]
        line = next(i for i in job["items"] if i["product_id"] == pkg["id"])
        self.assertEqual(line["pkg_contents"], [{"qty": 1, "name": "Doc SQ5 Desk"}, {"qty": 2, "name": "Doc IEC Lead"}])
        hidden = {i["product_id"] for i in job["items"] if i.get("hide_on_docs")}
        self.assertEqual(hidden, {desk["id"], box["id"], lead["id"]})   # not lines of their own on documents
        # the PDF lists them under the package
        status, r, data = c.request("POST", "/api/invoices/pdf", {"ids": [job["id"]], "doc": "quote"}, raw=True)
        self.assertEqual(status, 200)
        text = b"".join(zlib.decompress(m) for m in re.findall(rb"stream\n(.*?)\nendstream", data, re.S))
        self.assertIn(b"1 x Doc SQ5 Desk", text)
        self.assertIn(b"2 x Doc IEC Lead", text)
        self.assertNotIn(b"Doc AR2412", text)
        # untick: it's gone from documents straight away, on jobs it's already on too
        c.put(f"/components/{comp[lead['id']]['id']}", {"show_on_docs": False})
        line = next(i for i in c.get(f"/jobs/{job['id']}")[1]["items"] if i["product_id"] == pkg["id"])
        self.assertEqual(line["pkg_contents"], [{"qty": 1, "name": "Doc SQ5 Desk"}])


class TestJobRenumber(ServerCase):
    def test_numbers_in_date_order_but_invoiced_keep_theirs(self):
        c = self.c
        _, cl = c.post("/contacts", {"name": "Rosie", "job_prefix": "rosiebirthdayparty-", "next_job_number": 1})
        def job(name, start):
            return c.post("/jobs", {"name": name, "contact_id": cl["id"], "start_date": start, "end_date": start})[1]
        jan, may = job("January party", "2031-01-10"), job("May party", "2031-05-10")
        apr = job("April party", "2031-04-10")
        self.assertEqual([jan["number"], may["number"], apr["number"]], ["rosiebirthdayparty-1", "rosiebirthdayparty-2", "rosiebirthdayparty-3"])
        plan = c.post("/jobs/renumber", {})[1]["series"]
        s = next(x for x in plan if x["prefix"] == "rosiebirthdayparty-")
        self.assertEqual({(x["old"], x["new"]) for x in s["changes"]}, {("rosiebirthdayparty-2", "rosiebirthdayparty-3"), ("rosiebirthdayparty-3", "rosiebirthdayparty-2")})
        self.assertEqual(c.get(f"/jobs/{may['id']}")[1]["number"], "rosiebirthdayparty-2")      # nothing changes until it's applied
        r = c.post("/jobs/renumber", {"apply": True, "prefixes": ["rosiebirthdayparty-"]})[1]
        self.assertEqual(r["changed"], 2)
        num = lambda j: c.get(f"/jobs/{j['id']}")[1]["number"]
        self.assertEqual([num(jan), num(apr), num(may)], ["rosiebirthdayparty-1", "rosiebirthdayparty-2", "rosiebirthdayparty-3"])
        # the next new job carries on as before
        self.assertEqual(job("June party", "2031-06-10")["number"], "rosiebirthdayparty-4")
        # an invoiced job keeps its number; the rest share the others
        c.request("POST", "/api/invoices/pdf", {"ids": [jan["id"]], "doc": "invoice"}, raw=True)
        feb = job("February party", "2031-02-10")     # -5, but earlier than April (-2)
        c.post("/jobs/renumber", {"apply": True})
        self.assertEqual([num(jan), num(feb), num(apr), num(may)], ["rosiebirthdayparty-1", "rosiebirthdayparty-2", "rosiebirthdayparty-3", "rosiebirthdayparty-4"])
        self.assertFalse([x for x in c.post("/jobs/renumber", {})[1]["series"] if x["prefix"] == "rosiebirthdayparty-"])   # all in order now
        self.assertIn("job numbers in date order", c.get("/activity")[1][0]["summary"])


class TestNoCharge(ServerCase):
    def test_line_on_quote_but_not_charged(self):
        c = self.c
        _, iem = c.post("/products", {"name": "NC In-Ear Monitors", "sku": "NC-IEM", "quantity": 4, "day_rate": 25})
        _, desk = c.post("/products", {"name": "NC Desk", "sku": "NC-DESK", "quantity": 1, "day_rate": 100})
        job = self.new_job()
        c.post(f"/jobs/{job['id']}/items", {"product_id": desk["id"], "quantity": 1})
        job = c.post(f"/jobs/{job['id']}/items", {"product_id": iem["id"], "quantity": 2})[1]
        line = next(i for i in job["items"] if i["product_id"] == iem["id"])
        before = job["totals"]["rental"]
        job = c.put(f"/items/{line['id']}", {"no_charge": 1})[1]
        line = next(i for i in job["items"] if i["product_id"] == iem["id"])
        self.assertEqual((line["no_charge"], line["unit_price"], line["line_total"]), (1, 25, 0))   # its rate is kept
        self.assertEqual(job["totals"]["rental"], before - 2 * 25 * job["totals"]["charge_days"])
        # on the quote as Included, not on invoice exports
        status, r, data = c.request("POST", "/api/invoices/pdf", {"ids": [job["id"]], "doc": "quote"}, raw=True)
        text = b"".join(zlib.decompress(m) for m in re.findall(rb"stream\n(.*?)\nendstream", data, re.S))
        self.assertIn(b"NC In-Ear Monitors", text)
        self.assertIn(b"Included", text)
        self.assertIn("no charge", c.get("/activity")[1][0]["summary"])
        # charged again
        job = c.put(f"/items/{line['id']}", {"no_charge": 0})[1]
        self.assertEqual(job["totals"]["rental"], before)


class TestDayRates(ServerCase):
    def test_rules_usual_client_job_and_invoiced(self):
        c = self.c
        _, p = c.post("/products", {"name": "Rate Speaker", "sku": "RATE-SPK", "quantity": 4, "day_rate": 100})
        rules = [{"from": 3, "to": 3, "type": "factor", "value": 0.75}, {"from": 7, "to": None, "type": "weekly", "value": 3},
                 {"from": 4, "to": 6, "type": "days", "value": 3}]
        self.assertEqual(c.put("/settings", {"rate_rules": json.dumps(rules)})[0], 200)
        self.assertEqual(c.put("/settings", {"rate_rules": json.dumps([{"from": 1, "type": "factor", "value": 50}])})[0], 400)
        def job(start, end, **kw):
            j = self.new_job(start_date=start, end_date=end, **kw)
            return c.post(f"/jobs/{j['id']}/items", {"product_id": p["id"], "quantity": 1})[1]
        three = job("2030-03-01", "2030-03-03")                    # 3 days at 0.75 each
        self.assertEqual((three["totals"]["charge_days"], three["totals"]["hire_days"], three["totals"]["rental"]), (2.25, 3, 225))
        self.assertIn("0.75", three["totals"]["rate_note"])
        week = job("2030-03-01", "2030-03-07")
        self.assertEqual(week["totals"]["charge_days"], 3)
        ten = job("2030-03-01", "2030-03-10")                      # a week (3) + 3 days at 0.75 (2.25)
        self.assertEqual(ten["totals"]["charge_days"], 5.25)
        one = job("2030-03-01", "2030-03-01")                      # no rule: every day
        self.assertEqual(one["totals"]["charge_days"], 1)
        # a client's own rules, and a job's own, win
        _, cl = c.post("/contacts", {"name": "Rate Client"})
        c.put(f"/contacts/{cl['id']}", {"rate_rules": [{"from": 7, "type": "days", "value": 2}]})
        cw = job("2030-03-01", "2030-03-07", contact_id=cl["id"])
        self.assertEqual((cw["totals"]["charge_days"], cw["totals"]["rate_from"]), (2, "client"))
        cw = c.put(f"/jobs/{cw['id']}", {"rate_rules": []})[1]       # this job: every day
        self.assertEqual((cw["totals"]["charge_days"], cw["totals"]["rate_from"]), (7, "job"))
        cw = c.put(f"/jobs/{cw['id']}", {"rate_rules": "", "charge_days": 4})[1]   # set by hand beats any rule
        self.assertEqual(cw["totals"]["charge_days"], 4)
        # once invoiced, a job keeps the rules it was charged under
        c.request("POST", "/api/invoices/pdf", {"ids": [week["id"]], "doc": "invoice"}, raw=True)
        c.put("/settings", {"rate_rules": "[]"})
        self.assertEqual(c.get(f"/jobs/{week['id']}")[1]["totals"]["charge_days"], 3)
        self.assertEqual(c.get(f"/jobs/{three['id']}")[1]["totals"]["charge_days"], 3)   # not invoiced: follows Settings

    def test_unit_barcodes_in_availability(self):
        c = self.c
        _, p = c.post("/products", {"name": "Scan Light", "sku": "SCAN-LX", "quantity": 0})
        c.post(f"/products/{p['id']}/assets", {"asset_number": "SCAN-LX-007"})
        av = c.get("/availability?start=2030-01-01&end=2030-01-02")[1]
        self.assertEqual(next(x["codes"] for x in av if x["product_id"] == p["id"]), ["SCAN-LX-007"])


class TestInvoiceNumbers(ServerCase):
    def test_change_by_hand_and_by_rule(self):
        c = self.c
        c.put("/settings", {"invoice_prefix": "INV-"})
        a, b = self.new_job(), self.new_job()
        c.request("POST", "/api/invoices/pdf", {"ids": [a["id"], b["id"]], "doc": "invoice"}, raw=True)
        num_a = c.get(f"/jobs/{a['id']}")[1]["invoice"]["number"]
        self.assertEqual(num_a, f"INV-{a['number']}")
        # by hand
        status, j = c.put(f"/jobs/{a['id']}/invoice-number", {"number": "OLD-0042"})
        self.assertEqual((status, j["invoice"]["number"], j["old_invoice_number"]), (200, "OLD-0042", num_a))
        self.assertEqual(c.put(f"/jobs/{b['id']}/invoice-number", {"number": "old-0042"})[0], 400)   # taken (any case)
        self.assertEqual(c.put(f"/jobs/{b['id']}/invoice-number", {"number": " "})[0], 400)
        # the prefix changes: renumber them all to the rule (see the changes first)
        c.put("/settings", {"invoice_prefix": "HAV-INV-"})
        pre = c.post("/invoices/renumber", {})[1]
        self.assertEqual(sorted(x["new"] for x in pre["changes"]), sorted([f"HAV-INV-{a['number']}", f"HAV-INV-{b['number']}"]))
        self.assertEqual(c.get(f"/jobs/{a['id']}")[1]["invoice"]["number"], "OLD-0042")   # nothing changed yet
        c.post("/invoices/renumber", {"apply": True})
        self.assertEqual(c.get(f"/jobs/{a['id']}")[1]["invoice"]["number"], f"HAV-INV-{a['number']}")
        # one job back to the rule; a job not issued yet keeps following the rule
        c.put(f"/jobs/{b['id']}/invoice-number", {"number": "X-1"})
        self.assertEqual(c.put(f"/jobs/{b['id']}/invoice-number", {"rule": True})[1]["invoice"]["number"], f"HAV-INV-{b['number']}")
        n = self.new_job()
        c.put(f"/jobs/{n['id']}/invoice-number", {"rule": True})
        c.put("/settings", {"invoice_prefix": "Z-"})
        self.assertEqual(c.get(f"/jobs/{n['id']}")[1]["invoice"]["number"], f"Z-{n['number']}")
        # a number given by hand before it's issued stays when it is
        c.put(f"/jobs/{n['id']}/invoice-number", {"number": "MANUAL-9"})
        c.request("POST", "/api/invoices/pdf", {"ids": [n["id"]], "doc": "invoice"}, raw=True)
        self.assertEqual(c.get(f"/jobs/{n['id']}")[1]["invoice"]["number"], "MANUAL-9")


class TestAudioPatch(ServerCase):
    def test_desk_stage_boxes_and_mics_from_stock(self):
        c = self.c
        sq5 = {"role": "desk", "channels": 48, "scribble": 6, "buses": {"aux": 12, "group": 0, "matrix": 3, "fx": 8},
               "ports": [{"name": "Local", "dir": "in", "type": "XLR", "count": 16}, {"name": "ST", "dir": "in", "type": "Stereo line", "count": 2},
                         {"name": "Local out", "dir": "out", "type": "XLR", "count": 12}, {"name": "AES out", "dir": "out", "type": "AES", "count": 1}]}
        _, desk = c.post("/products", {"name": "Test SQ5", "sku": "T-SQ5", "quantity": 1, "console": sq5})
        _, box = c.post("/products", {"name": "Test AR2412", "sku": "T-AR2412", "quantity": 2,
                                      "console": {"role": "stagebox", "ports": [{"name": "In", "dir": "in", "count": 24}, {"name": "Out", "dir": "out", "count": 12}]}})
        _, mic = c.post("/products", {"name": "Test SM58", "sku": "T-SM58", "quantity": 20, "day_rate": 5})
        saved = json.loads(desk["console"])
        self.assertEqual((saved["channels"], saved["scribble"], saved["buses"]["matrix"], len(saved["ports"])), (48, 6, 3, 4))
        self.assertEqual(c.put(f"/products/{desk['id']}", {"console": dict(sq5, scribble=99)})[0], 400)
        # checked: a socket count out of range, and an item that isn't a desk or box
        self.assertEqual(c.put(f"/products/{desk['id']}", {"console": {"role": "desk", "ports": [{"name": "x", "count": 999}]}})[0], 400)
        self.assertEqual(c.put(f"/products/{mic['id']}", {"console": {"role": "toaster"}})[1]["console"], "")
        job = self.new_job()
        for pid, q in ((desk["id"], 1), (box["id"], 1), (mic["id"], 2)):   # the job already has 2 SM58s
            job = c.post(f"/jobs/{job['id']}/items", {"product_id": pid, "quantity": q})[1]
        line = {it["product_id"]: it["id"] for it in job["items"]}
        p = c.get(f"/jobs/{job['id']}/patch")[1]
        self.assertEqual(sorted(x["console"]["role"] for x in p["consoles"]), ["desk", "stagebox"])
        audio = {"desk": line[desk["id"]], "boxes": [{"id": "b1", "item_id": line[box["id"]], "label": "SB1"}],
                 "analogue": [{"id": "a1", "name": "Stage box A", "label": "Drum sub", "ins": 8, "outs": 4,
                               "map": {"i1": "b1:0:12", "i3": "b1:0:14", "o1": "b1:1:1", "i99": "d:0:1"}}],
                 "inputs": [{"ch": str(n), "source": f"Vox {n}", "mic": "Test SM58", "mic_pid": mic["id"], "phys": f"d:0:{n}"} for n in range(1, 6)]
                 + [{"ch": "6", "source": "Kick drum inside", "scribble": "Kick In", "mic": "Beta 91", "abox": "a1:i:3", "phys": "b1:0:14"}],
                 "outputs": [{"out": "aux:1", "phys": "d:2:1", "dest": "Wedge 1"}]}
        status, p = c.put(f"/jobs/{job['id']}/patch", {"audio": audio})
        self.assertEqual(status, 200, p)
        an = p["audio"]["analogue"][0]
        self.assertEqual((p["audio"]["desk"], p["audio"]["boxes"][0]["label"], an["label"], an["ins"], an["outs"]), (line[desk["id"]], "SB1", "Drum sub", 8, 4))
        self.assertEqual(an["map"], {"i1": "b1:0:12", "i3": "b1:0:14", "o1": "b1:1:1"})   # i99: no such input
        self.assertEqual(p["audio"]["inputs"][0]["mic_pid"], mic["id"])
        self.assertNotIn("mic_pid", p["audio"]["inputs"][5])          # typed, not from stock
        self.assertEqual({k: p["audio"]["inputs"][5][k] for k in ("scribble", "abox", "phys")}, {"scribble": "Kick In", "abox": "a1:i:3", "phys": "b1:0:14"})
        # a patch saved by an older version: one run of channels from "1 into", channels a1:0:n
        old = {"analogue": [{"id": "a2", "name": "Old box", "channels": 4, "into": "d:0:5"}], "inputs": [{"ch": "1", "phys": "a2:0:2"}]}
        conn = sqlite3.connect(os.path.join(self.tmp.name, "rms.db"), timeout=15)
        try:
            conn.execute("UPDATE job_audio_patch SET data = ? WHERE job_id = ?", (json.dumps(old), job["id"])); conn.commit()
        finally:
            conn.close()
        p = c.get(f"/jobs/{job['id']}/patch")[1]["audio"]
        self.assertEqual((p["analogue"][0]["ins"], p["analogue"][0]["map"]["i1"], p["analogue"][0]["map"]["i4"]), (4, "d:0:5", "d:0:8"))
        self.assertEqual((p["inputs"][0]["abox"], p["inputs"][0]["phys"]), ("a2:i:2", ""))
        # 5 SM58s in the patch, 2 already on the job: 3 more go on the job (and so the prep list)
        def patch_line():
            items = c.get(f"/jobs/{job['id']}")[1]["items"]
            return [it for it in items if it["product_id"] == mic["id"] and json.loads(it.get("meta") or "{}").get("role") == "patch-mic"]
        self.assertEqual([it["quantity"] for it in patch_line()], [3])
        self.assertEqual(patch_line()[0]["unit_price"], 5)
        picks = c.get(f"/jobs/{job['id']}/check?dir=out")[1]["lines"]
        self.assertEqual(next(l["needed"] for l in picks if l["product_id"] == mic["id"]), 5)
        # it follows the patch: fewer mics, then none beyond what the job has
        audio["inputs"] = audio["inputs"][:3] + audio["inputs"][5:]
        c.put(f"/jobs/{job['id']}/patch", {"audio": audio})
        self.assertEqual([it["quantity"] for it in patch_line()], [1])
        audio["inputs"] = audio["inputs"][:2]
        c.put(f"/jobs/{job['id']}/patch", {"audio": audio})
        self.assertEqual(patch_line(), [])
        # a stage box that isn't on the job is dropped
        audio["boxes"].append({"id": "b2", "item_id": 999999})
        p = c.put(f"/jobs/{job['id']}/patch", {"audio": audio})[1]
        self.assertEqual([b["id"] for b in p["audio"]["boxes"]], ["b1"])


class TestRemoveUser(ServerCase):
    def test_remove_a_user(self):
        c = self.c
        _, admin = c.post("/users", {"name": "Admin", "password": "correct horse"})
        _, sam = c.post("/users", {"name": "Sam", "password": "battery staple"})
        s = Client(self.port)
        self.assertEqual(s.post("/login", {"username": "sam", "password": "battery staple"})[0], 200)
        s.post("/jobs", {"name": "Sam's job", "start_date": "2030-03-01", "end_date": "2030-03-02"})
        self.assertEqual(s.delete(f"/users/{admin['id']}")[0], 403)          # only admins
        self.assertEqual(c.delete(f"/users/{admin['id']}")[0], 400)          # not yourself
        status, r = c.delete(f"/users/{sam['id']}")
        self.assertEqual((status, r["name"]), (200, "Sam"))
        self.assertEqual(s.get("/jobs")[0], 401)                             # signed out everywhere
        self.assertNotIn("Sam", [u["name"] for u in c.get("/users")[1]])
        self.assertEqual(Client(self.port).post("/login", {"username": "sam", "password": "battery staple"})[0], 401)
        # their name stays on what they did, and nothing points at the old account
        jobs = c.get("/jobs")[1]
        mine = next(j for j in jobs if j["name"] == "Sam's job")
        self.assertEqual((mine["created_by"], mine["created_by_id"]), ("Sam", None))
        self.assertTrue(any(a["user_name"] == "Sam" and a["user_id"] is None for a in c.get("/activity")[1]))
        self.assertIn("Removed user Sam", c.get("/activity")[1][0]["summary"])
        self.assertEqual(c.delete(f"/users/{sam['id']}")[0], 404)


class TestStageBolts(ServerCase):
    def test_bolted_decks(self):
        decks = self.c.get("/stage-decks")[1]
        self.assertTrue(decks)
        _, bolt = self.c.post("/products", {"name": "M10 Deck Bolt", "sku": "BOLT-M10", "quantity": 400})
        _, nut = self.c.post("/products", {"name": "M10 Nut", "sku": "NUT-M10", "quantity": 400})
        fixings = [f["id"] for f in self.c.get("/stage-extras")[1]["fixings"]]
        self.assertIn(bolt["id"], fixings)
        job = self.new_job()
        status, out = self.c.post(f"/jobs/{job['id']}/stage", {
            "width": 4, "depth": 2, "count": 1, "deck_ids": [d["id"] for d in decks], "join": "bolts",
            "bolt_product_id": bolt["id"], "nut_product_id": nut["id"], "bolts_per_joint": 2, "clamp_all": True})
        self.assertEqual(status, 200, out)
        joints = out["stage_plan"]["joints"]
        self.assertGreater(joints, 0)
        kids = {i["product_id"]: i["quantity"] for i in out["items"] if i["parent_item_id"]}
        self.assertEqual((kids.get(bolt["id"]), kids.get(nut["id"])), (joints * 2, joints * 2))
        stage = next(i for i in out["items"] if i["product_id"] is None and not i["parent_item_id"])
        # switch it to clamps: the bolts and nuts go
        clamp = self.c.get("/stage-extras")[1]["clamps"][0]["id"]
        meta = json.loads(stage["meta"])
        out = self.c.put(f"/stages/{stage['id']}", {"join": "clamps", "clamp_product_id": clamp,
                                                     "clamp_points": meta["clamps"]["points"]})[1]
        kids = {i["product_id"]: i["quantity"] for i in out["items"] if i["parent_item_id"]}
        self.assertNotIn(bolt["id"], kids)
        self.assertEqual(kids.get(clamp), joints)


class TestCalendarFeed(ServerCase):
    def test_feed(self):
        job = self.new_job(name="Gala, dinner", start_time="09:00", end_time="18:00", status="confirmed", venue="Hall; East")
        status, c = self.c.put("/calendar", {"on": True})
        self.assertEqual(status, 200, c)
        url = c["urls"][0]
        token = url.rsplit("/", 1)[1][:-4]
        status, r, data = self.c.request("GET", f"/cal/{token}.ics", headers={}, raw=True)
        self.assertEqual(status, 200)
        self.assertTrue(r.getheader("Content-Type").startswith("text/calendar"))
        text = data.decode()
        self.assertTrue(text.startswith("BEGIN:VCALENDAR\r\n") and text.endswith("END:VCALENDAR\r\n"))
        self.assertIn(f"SUMMARY:{job['number']} Gala\\, dinner", text)
        self.assertIn("DTSTART:20300110T090000", text)
        self.assertIn("LOCATION:Hall\\; East", text)
        self.assertTrue(all(len(line.encode()) <= 75 for line in text.split("\r\n")))
        # only the kinds of job you choose
        self.c.put("/calendar", {"statuses": ["provisional"]})
        self.assertNotIn(job["number"], self.c.request("GET", f"/cal/{token}.ics", headers={}, raw=True)[2].decode())
        # a new link stops the old one; a wrong one never works
        new = self.c.put("/calendar", {"reset": True})[1]["urls"][0].rsplit("/", 1)[1][:-4]
        self.assertNotEqual(new, token)
        self.assertEqual(self.c.request("GET", f"/cal/{token}.ics", headers={}, raw=True)[0], 404)
        self.assertEqual(self.c.request("GET", f"/cal/{new}.ics", headers={}, raw=True)[0], 200)
        self.c.put("/calendar", {"on": False})
        self.assertEqual(self.c.request("GET", f"/cal/{new}.ics", headers={}, raw=True)[0], 404)


class TestCheckLinkedView(ServerCase):
    def test_lines_know_which_item_they_go_with(self):
        job = self.new_job(status="confirmed")
        k12 = self.product("AUD-K12")
        self.c.post(f"/jobs/{job['id']}/items", {"product_id": k12["id"], "quantity": 2})   # brings its accessories
        lines = self.c.get(f"/jobs/{job['id']}/check?dir=out")[1]["lines"]
        by = {l["sku"]: l for l in lines}
        self.assertIsNone(by["AUD-K12"]["parent"])
        accessories = [l for l in lines if l["parent"] and l["parent"].get("product_id") == k12["id"]]
        self.assertTrue(accessories, lines)
        self.assertTrue(all(l["order"] > by["AUD-K12"]["order"] for l in accessories))
        # an accessory that's also on the job in its own right first stays a line of its own
        stand = accessories[0]
        job2 = self.new_job(status="confirmed")
        self.c.post(f"/jobs/{job2['id']}/items", {"product_id": stand["product_id"], "quantity": 1})
        self.c.post(f"/jobs/{job2['id']}/items", {"product_id": k12["id"], "quantity": 1})
        lines2 = {l["product_id"]: l for l in self.c.get(f"/jobs/{job2['id']}/check?dir=out")[1]["lines"]}
        self.assertIsNone(lines2[stand["product_id"]]["parent"])


class TestSettings(ServerCase):
    def test_layout_is_checked(self):
        bad = json.dumps({"logo_position": "sideways", "colour": "red;}", "title": "Estimate", "evil": 1, "show_rate": 0})
        self.assertEqual(self.c.put("/settings", {"doc_layout_quote": bad})[0], 200)
        saved = json.loads(self.c.get("/settings")[1]["doc_layout_quote"])
        self.assertEqual(saved, {"title": "Estimate", "show_rate": False})
        self.assertEqual(self.c.put("/settings", {"doc_layout_quote": "{not json"})[0], 400)

    def test_pdf_downloads(self):
        job = self.new_job()
        self.c.post(f"/jobs/{job['id']}/items", {"product_id": self.product("AUD-LA12")["id"], "quantity": 1})
        status, r, data = self.c.request("POST", "/api/invoices/pdf", {"ids": [job["id"]], "doc": "quote"}, raw=True)
        self.assertEqual(status, 200)
        self.assertTrue(data.startswith(b"%PDF-"))

    def test_uploads_are_checked(self):
        self.assertEqual(self.c.put("/sounds", {"kind": "ok", "data_url": "data:text/html;base64,PGI+"})[0], 400)
        self.assertEqual(self.c.put("/icons", {"target": "../../etc", "lib": "star"})[0], 400)
        self.assertEqual(self.c.put("/settings", {"brand_primary": "red"})[0], 400)

    def test_auto_update_setting(self):
        self.assertEqual(self.c.put("/update/auto", {"mode": "check", "time": "25:00"})[0], 400)
        self.assertEqual(self.c.put("/update/auto", {"mode": "sometimes"})[0], 400)
        self.assertEqual(self.c.put("/update/auto", {"mode": "check", "time": "04:30"})[1]["time"], "04:30")


class TestRelease(unittest.TestCase):
    """The things the release workflow relies on."""

    def test_version_has_a_changelog_entry(self):
        with open(os.path.join(ROOT, "server.py"), encoding="utf-8") as f:
            version = re.search(r'^VERSION = "([^"]+)"', f.read(), re.M).group(1)
        with open(os.path.join(ROOT, "static", "changelog.json"), encoding="utf-8") as f:
            log = json.load(f)
        self.assertEqual(log["versions"][0]["version"], version)
        with open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8") as f:
            self.assertIn(f"## {version} ", f.read())


if __name__ == "__main__":
    unittest.main()
