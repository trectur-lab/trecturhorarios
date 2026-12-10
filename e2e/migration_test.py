"""Regression checks for the retired application's permanent notice."""
import unittest
from pathlib import Path
from playwright.sync_api import sync_playwright

DESTINATION = "https://horarios.trectur.com.br/?migrated=1"


class MigrationTest(unittest.TestCase):
    def setUp(self):
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=True)

    def tearDown(self):
        self.browser.close()
        self.playwright.stop()

    def open_notice(self, path="/", width=390):
        context = self.browser.new_context(viewport={"width": width, "height": 844})
        page = context.new_page()
        page.add_init_script("""
            window.cleanupCalls = [];
            Object.defineProperty(navigator.serviceWorker, 'getRegistrations', {
              value: async () => [1, 2].map(id => ({
                unregister: async () => { window.cleanupCalls.push('sw-' + id); return true; }
              }))
            });
            Object.defineProperty(window, 'caches', { value: {
              keys: async () => ['old-app', 'old-data'],
              delete: async key => { window.cleanupCalls.push(key); return true; }
            }});
        """)
        page.clock.install()
        page.goto("http://localhost:8080" + path)
        page.get_by_role("link", name="Acessar horarios.trectur.com.br").wait_for()
        return context, page

    def test_every_path_stays_on_the_notice_without_automatic_navigation(self):
        for path in ["/", "/admin/login", "/instalar", "/unknown/path"]:
            with self.subTest(path=path):
                context, page = self.open_notice(path)
                page.clock.run_for(60000)
                self.assertEqual(page.url, "http://localhost:8080" + path)
                context.close()

    def test_loading_unregisters_workers_and_clears_caches(self):
        context, page = self.open_notice()
        page.wait_for_function("window.cleanupCalls.length === 4")
        self.assertEqual(sorted(page.evaluate("window.cleanupCalls")),
                         ['old-app', 'old-data', 'sw-1', 'sw-2'])
        context.close()

    def test_manual_link_opens_official_destination_in_a_new_tab(self):
        context, page = self.open_notice()
        context.route("https://horarios.trectur.com.br/**", lambda route: route.fulfill(
            status=200, content_type="text/html", body="<h1>Destino de teste</h1>"))
        link = page.get_by_role("link", name="Acessar horarios.trectur.com.br")
        self.assertEqual(link.get_attribute("href"), DESTINATION)
        self.assertEqual(link.get_attribute("target"), "_blank")
        self.assertEqual(set(link.get_attribute("rel").split()), {"noopener", "noreferrer"})
        output = Path("/tmp/browser/migration")
        output.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(output / "permanent-mobile.png"))
        self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), 390)
        with page.expect_popup() as popup_info:
            link.click()
        popup = popup_info.value
        popup.wait_for_load_state()
        self.assertEqual(popup.url, DESTINATION)
        self.assertEqual(page.url, "http://localhost:8080/")
        context.close()


if __name__ == "__main__":
    unittest.main()