"""Hostile file and folder names must render as text in every view (no script runs).

Builds a synthetic tree, runs the pipeline, then swaps a marker in the generated data.json for HTML payloads
(Windows forbids < and > in file names, but macOS and Linux allow them, and data.json is the app's input).
Needs Python Playwright with Chromium; skipped otherwise.
"""
import functools, http.server, json, os, shutil, subprocess, sys, tempfile, threading, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..")
VIEWS = ["overview", "atlas", "explorer", "knowledge", "projects", "collections", "relations", "storage",
         "review", "dups", "timeline", "ask", "sources", "scans", "selftest"]
PAYLOADS = ['<img src=x onerror="window.__xss=1">', '"><svg onload=window.__xss=1>', "'><script>window.__xss=1</script>"]

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None


@unittest.skipIf(sync_playwright is None, "playwright not installed")
class HostileNames(unittest.TestCase):
    def test_no_script_runs_from_names(self):
        with tempfile.TemporaryDirectory() as t:
            root, out, site = (os.path.join(t, n) for n in ("root", "out", "site"))
            for i in range(3):
                d = os.path.join(root, f"XSSMARK{i} project", f"XSSMARK{i} sub")
                os.makedirs(d)
                for j in range(3):
                    with open(os.path.join(d, f"XSSMARK{i} file{j}.pdf"), "wb") as f:
                        f.write(b"x" * (100 + j))
            for s in ("scan_universe.py", "analyze_universe.py"):
                args = [out, root] if s.startswith("scan") else [out]
                subprocess.run([sys.executable, "-I", os.path.join(REPO, "scanner", s), *args], check=True, capture_output=True)
            raw = open(os.path.join(out, "universe_data.json"), encoding="utf-8").read()
            self.assertIn("XSSMARK0", raw)
            for i, p in enumerate(PAYLOADS):
                raw = raw.replace(f"XSSMARK{i}", json.dumps(p)[1:-1])
            shutil.copytree(os.path.join(REPO, "app"), site)
            with open(os.path.join(site, "data.json"), "w", encoding="utf-8") as f:
                f.write(raw)
            handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=site)
            handler.log_message = lambda *a: None
            srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            base = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
            try:
                with sync_playwright() as pw:
                    b = pw.chromium.launch()
                    pg = b.new_page()
                    dialogs, errors = [], []
                    pg.on("dialog", lambda d: (dialogs.append(d.message), d.dismiss()))
                    pg.on("pageerror", lambda e: errors.append(str(e)))
                    pg.goto(base)
                    pg.wait_for_timeout(1500)
                    shown = ""
                    for v in VIEWS:
                        pg.evaluate(f"location.hash='{v}'")
                        pg.wait_for_timeout(700)
                        self.assertIsNone(pg.evaluate("window.__xss"), f"script ran in view {v}")
                        shown += pg.evaluate("document.body.innerText")
                    b.close()
            finally:
                srv.shutdown()
            self.assertEqual(dialogs, [])
            self.assertEqual(errors, [])
            self.assertTrue(any(p in shown for p in PAYLOADS), "payloads should appear as plain text somewhere")


if __name__ == "__main__":
    unittest.main()
