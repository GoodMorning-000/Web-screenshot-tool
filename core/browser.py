import os
import platform
from pathlib import Path

from playwright.async_api import async_playwright

from config.settings import settings

BASE_DIR = Path(__file__).resolve().parent.parent
STEALTH_SCRIPT = BASE_DIR / 'config' / 'browser.js'

USER_AGENT = (
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
    'AppleWebKit/537.36 '
    '(KHTML, like Gecko) '
    'Chrome/123.0.0.0 Safari/537.36'
)


class BrowserManager:

    def __init__(self):
        self.playwright = None
        self.browser = None

    def _get_browser_path(self):
        system = platform.system()

        if system == 'Windows':
            candidates = [
                r'C:\Program Files\Google\Chrome\Application\chrome.exe',
                r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
                r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
                r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
            ]
        elif system == 'Darwin':
            candidates = [
                '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
                '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
                '/Applications/Chromium.app/Contents/MacOS/Chromium',
            ]
        else:
            candidates = [
                '/usr/bin/google-chrome',
                '/usr/bin/google-chrome-stable',
                '/usr/bin/chromium',
                '/usr/bin/chromium-browser',
                '/usr/bin/microsoft-edge',
            ]

        for path in candidates:
            if os.path.exists(path):
                return path
        return None

    async def start(self):
        self.playwright = await async_playwright().start()

        browser_path = self._get_browser_path()

        launch_kwargs = {
            'headless': settings.HEADLESS,
            'args': [
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox',
            ]
        }

        if browser_path:
            launch_kwargs['executable_path'] = browser_path

        self.browser = await self.playwright.chromium.launch(**launch_kwargs)

    async def new_page(self):
        context = await self.browser.new_context(
            viewport={
                'width': settings.WINDOW_WIDTH,
                'height': settings.WINDOW_HEIGHT,
            },
            user_agent=USER_AGENT,
            locale='zh-CN',
            timezone_id='Asia/Shanghai'
        )

        try:
            if STEALTH_SCRIPT.exists():
                await context.add_init_script(path=str(STEALTH_SCRIPT))
            return await context.new_page()
        except Exception:
            await context.close()
            raise

    async def close(self):
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
