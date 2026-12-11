"""Explorer UI in headless Chromium against a synthetic folder tree.

Covers navigation, keyboard use, rename, copy/paste with a name conflict, undo, search, Unicode names, empty and
error states, the command palette, a narrow (phone) layout, reduced motion and console errors.
Set ATLASSPACE_SCREENSHOTS=<folder> to save screenshots. Needs Python Playwright with Chromium; skipped otherwise.
"""
import os, time, sys, tempfile, threading, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
from atlasspace import server  # noqa: E402
import fixture_tree  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None

SHOTS = os.environ.get("ATLASSPACE_SCREENSHOTS")


@unittest.skipIf(sync_playwright is None, "playwright not installed")
class ExplorerUI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.home = os.path.join(cls.tmp.name, "Home")
        cls.work = os.path.join(cls.tmp.name, "Work")
        os.makedirs(cls.work)
        fixture_tree.build(cls.home)
        box, ev = {}, threading.Event()

        def ready(app, url, httpd):
            box.update(url=url, httpd=httpd)
            ev.set()
        threading.Thread(target=server.serve, args=([cls.home, cls.work], os.path.join(cls.tmp.name, "state"), 0, False, ready), daemon=True).start()
        ev.wait(10)
        cls.url, cls.httpd = box["url"], box["httpd"]
        from atlasspace import fs
        cls.launched, cls._launch, fs.LAUNCH = [], fs.LAUNCH, None
        fs.LAUNCH = cls.launched.append  # never start a real app from tests
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        from atlasspace import fs
        fs.LAUNCH = cls._launch
        cls.browser.close()
        cls.pw.stop()
        cls.httpd.shutdown()
        cls.tmp.cleanup()

    def open(self, width=1440, height=860, reduced=False):
        ctx = self.browser.new_context(viewport={"width": width, "height": height}, reduced_motion="reduce" if reduced else "no-preference")
        pg = ctx.new_page()
        self.errors = []
        pg.on("console", lambda m: m.type in ("error", "warning") and self.errors.append(m.text))
        pg.on("pageerror", lambda e: self.errors.append(str(e)))
        pg.goto(self.url)
        pg.wait_for_function("() => window.__atlasspace?.ready", timeout=10000)
        self.addCleanup(ctx.close)
        return pg

    def shot(self, pg, name):
        if SHOTS:
            os.makedirs(SHOTS, exist_ok=True)
            pg.wait_for_timeout(250)
            pg.screenshot(path=os.path.join(SHOTS, name))

    def rows(self, pg):
        return pg.eval_on_selector_all("#files [data-i]", "els => els.map(e => e.title)")

    def crumbs(self, pg):
        return pg.eval_on_selector("#crumbs", "e => [...e.querySelectorAll('button')].map(b => b.textContent)")

    def test_keyboard_navigation_and_preview(self):
        pg = self.open()
        self.assertEqual(self.rows(pg), ["Archive", "Documents", "Downloads", "Photos", "Projects", "todo.txt"])
        pg.focus("#files")
        pg.keyboard.press("End")
        pg.wait_for_timeout(300)
        self.assertIn("buy milk", pg.inner_text("#insp pre"))  # text preview via textContent
        pg.keyboard.type("proj")
        pg.keyboard.press("Enter")
        pg.wait_for_function("() => document.querySelector('#crumbs').innerText.includes('Projects')")
        pg.keyboard.press("Enter")  # cursor on first folder: AtlasSpace
        pg.wait_for_function("() => document.querySelector('#crumbs').innerText.includes('AtlasSpace')")
        pg.keyboard.press("ArrowDown")
        pg.keyboard.press("ArrowDown")
        pg.wait_for_timeout(300)
        self.assertEqual(pg.inner_text("#insp .title"), "README.md")
        self.assertIn("# AtlasSpace", pg.inner_text("#insp pre"))
        self.shot(pg, "explorer-list.png")
        pg.keyboard.press("Backspace")
        pg.wait_for_function("() => !document.querySelector('#crumbs').innerText.includes('AtlasSpace')")
        pg.keyboard.press("Alt+ArrowLeft")
        pg.wait_for_function("() => document.querySelector('#crumbs').innerText.includes('AtlasSpace')")
        self.assertEqual(self.errors, [])

    def test_rename_copy_conflict_and_undo(self):
        pg = self.open()
        pg.locator("#files .row", has_text="Documents").dblclick()
        pg.wait_for_function("() => document.querySelector('#crumbs').innerText.includes('Documents')")
        pg.locator("#files .row", has_text="Budget 2026.csv").click()
        pg.keyboard.press("F2")
        pg.fill(".dialog input", "Budget 2026 übersicht.csv")
        pg.keyboard.press("Enter")
        pg.wait_for_function("() => [...document.querySelectorAll('#files [data-i]')].some(e => e.title === 'Budget 2026 übersicht.csv')")
        self.assertTrue(os.path.exists(os.path.join(self.home, "Documents", "Budget 2026 übersicht.csv")))
        # copy + paste in the same folder -> conflict dialog -> keep both
        pg.keyboard.press("Control+c")
        pg.keyboard.press("Control+v")
        pg.wait_for_selector(".dialog button:text-is('Keep both')")
        self.shot(pg, "explorer-conflict.png")
        pg.click(".dialog button:text-is('Keep both')")
        pg.wait_for_function("() => [...document.querySelectorAll('#files [data-i]')].some(e => e.title === 'Budget 2026 übersicht (2).csv')")
        with open(os.path.join(self.home, "Documents", "Budget 2026 übersicht (2).csv"), "rb") as f:
            self.assertTrue(f.read().startswith(b"month,amount"))
        # undo the rename from the activity panel's history
        pg.keyboard.press("Control+j")
        pg.wait_for_selector("#journal li >> text=rename")
        self.shot(pg, "explorer-activity.png")
        pg.locator("#journal li", has_text="rename").locator("button").click()
        pg.wait_for_function("() => [...document.querySelectorAll('#files [data-i]')].some(e => e.title === 'Budget 2026.csv')")
        self.assertTrue(os.path.exists(os.path.join(self.home, "Documents", "Budget 2026.csv")))
        self.assertEqual(self.errors, [])

    def test_search_unicode_grid_and_palette(self):
        pg = self.open()
        pg.fill("#q", "日本")
        pg.press("#q", "Enter")
        pg.wait_for_function("() => document.querySelectorAll('#files [data-i]').length === 1")
        self.assertEqual(self.rows(pg), ["café 日本.png"])
        pg.press("#q", "Escape")
        pg.keyboard.press("Control+k")
        pg.keyboard.type("grid view")
        self.shot(pg, "explorer-palette.png")
        pg.keyboard.press("Enter")
        pg.locator("#tree .tnode", has_text="Photos").click()
        pg.wait_for_function("() => document.querySelector('#crumbs').innerText.includes('Photos')")
        pg.locator("#files .card", has_text="2026").dblclick()
        pg.wait_for_selector("#files .card img.thumb")
        pg.locator("#files .card", has_text="harbour").click()
        pg.wait_for_selector("#insp .hero img")
        self.shot(pg, "explorer-grid.png")
        pg.locator("#files .card", has_text="harbour").click(button="right")
        self.assertTrue(pg.is_visible("#menu"))
        self.shot(pg, "explorer-menu.png")
        pg.keyboard.press("Escape")
        pg.keyboard.press("Control+1")
        self.assertEqual(self.errors, [])

    def test_empty_error_and_sensitive_states(self):
        pg = self.open()
        pg.locator("#files .row", has_text="Archive").dblclick()
        pg.locator("#files .row", has_text="empty").dblclick()
        pg.wait_for_selector("#files .state >> text=Empty folder")
        gone = os.path.join(self.home, "Archive", "empty")
        os.rmdir(gone)
        pg.keyboard.press("F5")
        pg.wait_for_selector("#files .state >> text=Could not open this folder")
        os.makedirs(gone)
        pg.click("#files .state >> text=Try again")
        pg.wait_for_selector("#files .state >> text=Empty folder")
        pg.click("#crumbs >> text=Home")
        pg.locator("#files .row", has_text="Documents").dblclick()
        pg.locator("#files .row", has_text="Invoices").dblclick()
        pg.locator("#files .row", has_text="bank statement").click()
        pg.wait_for_selector("#insp .note >> text=preview is off")
        self.assertEqual([e for e in self.errors if "404" not in e], [])  # the 404 is the deliberate missing folder

    def test_measure_folder(self):
        pg = self.open()
        pg.click("#insp >> text=Measure size")
        pg.wait_for_selector("#measure .barrow")
        self.assertIn("Downloads", pg.inner_text("#measure"))
        self.shot(pg, "explorer-measure.png")

    def test_insights_storage_and_duplicates(self):
        photo = fixture_tree.png("dup")
        for rel, data in {"Camera/IMG_0101.png": photo, "Backup/IMG_0101.png": photo, "Backup/old/IMG_0101 copy.png": photo,
                          "Camera/notes.txt": b"trip notes", "Backup/notes.txt": b"trip notes", "Camera/other.txt": b"trip notez"}.items():
            p = os.path.join(self.work, *rel.split("/"))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "wb") as f:
                f.write(data)
        pg = self.open()
        pg.keyboard.press("Control+Shift+S")
        pg.click("button:text-is('Index now')")
        pg.wait_for_selector(".insights .kpis", timeout=15000)
        text = pg.inner_text(".insights").lower()
        for want in ("where the space goes", "largest files", "lecture-04.mp4", "downloads"):
            self.assertIn(want, text)
        self.assertNotIn("\n0 b\n", text)  # every kind has a size
        self.shot(pg, "explorer-storage.png")
        pg.click(".insights [role=tab]:has-text('Duplicates')")
        pg.wait_for_selector(".insights .dgroup")
        # the synthetic fixture really has one identical pair of generated PNGs
        self.assertEqual(pg.locator(".dgroup .drow").count(), 2)
        self.assertNotIn("false", pg.inner_text(".insights"))
        pg.keyboard.press("Escape")
        pg.click("#side >> text=Work")
        pg.wait_for_function("() => document.querySelector('#crumbs').textContent.includes('Work')")
        pg.keyboard.press("Control+Shift+D")
        pg.click("button:text-is('Index now')")
        pg.wait_for_selector(".insights .dgroup", timeout=15000)
        groups = pg.eval_on_selector_all(".dgroup", "els => els.map(e => e.querySelectorAll('.drow').length)")
        self.assertEqual(sorted(groups), [2, 3])  # other.txt has the same size but different contents
        btn = pg.locator(".dgroup", has_text="3 ×").locator("button.btn.danger")
        self.assertIn("Recycle 2 copies", btn.inner_text())
        btn.click()  # first click only arms it
        self.assertIn("Confirm", btn.inner_text())
        self.assertTrue(os.path.exists(os.path.join(self.work, "Backup", "IMG_0101.png")))
        self.shot(pg, "explorer-duplicates.png")
        if os.environ.get("ATLASSPACE_TEST_TRASH") == "1":
            btn.click()
            pg.wait_for_function("() => document.querySelectorAll('.dgroup').length === 1", timeout=15000)
            self.assertEqual(sum(os.path.exists(os.path.join(self.work, *r.split("/"))) for r in
                                 ("Camera/IMG_0101.png", "Backup/IMG_0101.png", "Backup/old/IMG_0101 copy.png")), 1)
        self.assertEqual(self.errors, [])

    def test_big_folder_scrolls_virtually(self):
        big = os.path.join(self.work, "Big")
        os.makedirs(big, exist_ok=True)
        for i in range(6000):
            open(os.path.join(big, f"log-{i:05d}.txt"), "wb").close()
        pg = self.open()
        pg.click("#side >> text=Work")
        pg.wait_for_function("() => document.querySelector('#crumbs').textContent.includes('Work')")
        t0 = time.time()
        pg.dblclick("#files [title='Big']")
        pg.wait_for_selector("#files .vrow")
        load_ms = (time.time() - t0) * 1000
        drawn = pg.locator("#files [data-i]").count()
        self.assertLess(drawn, 120)  # only the rows on screen exist
        self.assertEqual(pg.eval_on_selector(".vpad", "e => e.offsetHeight"), 6000 * 32)
        pg.focus("#files")
        pg.keyboard.press("End")
        pg.wait_for_selector("#files [title='log-05999.txt'][aria-selected=true]")
        pg.keyboard.press("Home")
        pg.wait_for_selector("#files [title='log-00000.txt'][aria-selected=true]")
        pg.eval_on_selector("#files", "e => { e.scrollTop = 3000 * 32 }")
        pg.wait_for_selector("#files [title='log-03000.txt']")
        pg.keyboard.press("Control+a")
        self.assertIn("6000 selected", pg.inner_text("#status"))
        pg.keyboard.type("log-04")  # type-ahead jumps to a row that was not drawn
        pg.wait_for_selector("#files [title='log-04000.txt'][aria-selected=true]")
        self.assertLess(pg.locator("#files [data-i]").count(), 120)
        print(f"\n  6000-item folder opened in {load_ms:.0f} ms (includes server listing)")
        self.assertEqual(self.errors, [])

    def test_open_file_in_its_app(self):
        with open(os.path.join(self.work, "setup.exe"), "wb") as f:
            f.write(b"MZ")
        pg = self.open()
        pg.dblclick("#files [title='todo.txt']")
        pg.wait_for_selector(".dialog >> text=Open “todo.txt”?")
        self.assertIn("never programs", pg.inner_text(".dialog"))
        pg.click(".dialog button:text-is('Cancel')")
        self.assertEqual(self.launched, [])
        pg.keyboard.press("Enter")  # cursor is still on todo.txt
        pg.check("#openagain")
        pg.click(".dialog button:text-is('Open')")
        pg.wait_for_selector(".toast >> text=Opened todo.txt")
        pg.dblclick("#files [title='todo.txt']")  # .txt is now trusted for this tab: no dialog
        pg.wait_for_function("() => document.querySelectorAll('.toast').length >= 2")
        self.assertEqual(pg.locator(".dialog").count(), 0)
        self.assertEqual([os.path.basename(p) for p in self.launched], ["todo.txt", "todo.txt"])
        pg.click("#side >> text=Work")
        pg.wait_for_selector("#files [title='setup.exe']")
        pg.dblclick("#files [title='setup.exe']")
        pg.wait_for_selector(".toast >> text=never starts programs")
        self.assertEqual(len(self.launched), 2)
        os.remove(os.path.join(self.work, "setup.exe"))
        self.assertEqual(self.errors, [])

    def test_spatial_view_live_and_back_to_explorer(self):
        pg = self.open()
        pg.click("#spatialBtn")
        pg.click(".dialog button:text-is('Build')")
        pg.wait_for_url("**/index.html?live=1", timeout=30000)
        pg.wait_for_function("() => !document.querySelector('#load')", timeout=30000)
        pg.evaluate("location.hash = 'explorer'")
        pg.wait_for_function("() => document.querySelector('#v-explorer')?.innerText.includes('todo.txt')", timeout=10000)
        self.assertNotIn("bank statement march.pdf", pg.inner_text("#v-explorer"))  # sensitive names stay hidden, as in the scanner
        pg.evaluate("location.hash = 'atlas'")
        pg.wait_for_timeout(1500)
        self.shot(pg, "spatial-live.png")
        pg.keyboard.press("Control+k")
        pg.fill("#pq", "Budget 2026")
        pg.wait_for_selector("#pres >> text=Budget 2026.csv")
        pg.keyboard.press("Enter")
        pg.wait_for_selector("#iBody [data-reveal]")
        pg.click("#iBody [data-reveal]")
        pg.wait_for_url("**/explorer.html")
        pg.wait_for_function("() => window.__atlasspace?.ready", timeout=10000)
        pg.wait_for_selector("#files [title='Budget 2026.csv'][aria-selected=true]")
        self.assertIn("Documents", self.crumbs(pg))
        pg.click("#spatialBtn")
        self.assertIn("Built just now", pg.inner_text(".dialog"))
        self.assertEqual([e for e in self.errors if "WebGL" not in e and "GPU" not in e], [])

    def test_narrow_layout(self):
        pg = self.open(390, 844)
        self.assertFalse(pg.is_visible("#side"))
        overflow = pg.evaluate("document.documentElement.scrollWidth - innerWidth")
        self.assertLessEqual(overflow, 0)
        pg.click("#sideBtn")
        self.assertTrue(pg.is_visible("#side"))
        self.shot(pg, "explorer-narrow.png")
        self.assertEqual(self.errors, [])

    def test_reduced_motion(self):
        pg = self.open(reduced=True)
        d = pg.eval_on_selector(".row", "e => getComputedStyle(e).transitionDuration")
        self.assertTrue(all(float(x.rstrip("s")) <= 0.001 for x in d.split(",")), d)


if __name__ == "__main__":
    unittest.main()
