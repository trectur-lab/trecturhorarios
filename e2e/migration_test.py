"""Regression checks for the retired application's automatic migration."""
import unittest
from pathlib import Path
from playwright.sync_api import sync_playwright

DESTINATION = "https://horarios.trectur.com.br/?migrated=1"


class MigrationTest(unittest.TestCase):
    def test_all_paths_cleanup_and_redirect_after_1200_ms(self):
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            for path in ["/", "/admin/login", "/instalar", "/unknown/path"]:
                with self.subTest(path=path):
                    context = browser.new_context(viewport={"width": 685, "height": 900})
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
                    # Avoid contacting or testing the new server: this check owns only the old app.
                    page.route("https://horarios.trectur.com.br/**", lambda route: route.fulfill(
                        status=200, content_type="text/html", body="<h1>Destino de teste</h1>"))
                    page.clock.install()
                    page.goto("http://localhost:8080" + path)
                    page.get_by_role("link", name="Abrir novo aplicativo").wait_for()
                    self.assertEqual(page.get_by_role("link", name="Abrir novo aplicativo").get_attribute("href"), DESTINATION)
                    page.wait_for_function("window.cleanupCalls.length === 4")
                    self.assertEqual(sorted(page.evaluate("window.cleanupCalls")), ['old-app', 'old-data', 'sw-1', 'sw-2'])
                    if path == "/":
                        output = Path("/tmp/browser/migration")
                        output.mkdir(parents=True, exist_ok=True)
                        page.screenshot(path=str(output / "screen.png"))
                    page.clock.run_for(1199)
                    self.assertTrue(page.url.startswith("http://localhost:8080"))
                    page.clock.run_for(1)
                    page.wait_for_url(DESTINATION)
                    self.assertEqual(page.url, DESTINATION)
                    context.close()
            browser.close()


if __name__ == "__main__":
    unittest.main()