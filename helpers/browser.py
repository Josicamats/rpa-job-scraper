import logging
from playwright.sync_api import sync_playwright, Page, Browser

logger = logging.getLogger(__name__)


class BrowserError(Exception):
    pass


class BrowserHelper:

    def __init__(self, headless: bool = False):
        self.headless = headless
        self._playwright = None
        self._browser: Browser = None
        self.page: Page = None

    def abrir(self, url: str):
        try:
            self._playwright = sync_playwright().start()
            self._browser = self._playwright.chromium.launch(headless=self.headless)
            self.page = self._browser.new_page()
            self.page.goto(url)
            logger.info(f"Browser abierto en: {url}")
        except Exception as e:
            raise BrowserError(f"Error al abrir browser: {e}")

    def cerrar(self):
        try:
            if self._browser:
                self._browser.close()
            if self._playwright:
                self._playwright.stop()
            logger.info("Browser cerrado")
        except Exception as e:
            raise BrowserError(f"Error al cerrar browser: {e}")