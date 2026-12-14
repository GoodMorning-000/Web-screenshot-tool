import asyncio
from pathlib import Path

from loguru import logger
from playwright.async_api import TimeoutError as PlaywrightTimeoutError

from config.settings import settings
from core.retry import retrying
from utils.file_utils import sanitize_filename
from utils.scroll import auto_scroll
from utils.url_utils import normalize_url


async def _load_page(page, url):
    normalized_url = normalize_url(url)
    logger.info(f'{url} - 开始访问')

    await page.goto(
        normalized_url,
        timeout=settings.PAGE_TIMEOUT,
        wait_until='domcontentloaded'
    )

    try:
        await page.wait_for_load_state(
            'networkidle',
            timeout=min(settings.NETWORK_IDLE_TIMEOUT, settings.PAGE_TIMEOUT)
        )
    except PlaywrightTimeoutError:
        logger.debug(f'{url} - 等待 networkidle 超时，继续执行')


async def _capture_once(page, url):
    await _load_page(page, url)

    await auto_scroll(page)

    await asyncio.sleep(1)

    title = await page.title()

    title_text = title[:50] + '...' if len(title) > 50 else title
    logger.info(f'{url} - 页面标题: {title_text}')

    filename = sanitize_filename(
        url.replace('https://', '')
           .replace('http://', '')
    )

    output_dir = Path(settings.OUTPUT_DIR)
    output_dir.mkdir(parents=True, exist_ok=True)

    output = output_dir / f'{filename}.png'

    await page.screenshot(
        path=str(output),
        full_page=True
    )

    logger.success(f'{url} - 截图完成 -> {output}')
    return output


async def capture(page, url):
    async for attempt in retrying():
        with attempt:
            return await _capture_once(page, url)
