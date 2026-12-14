import asyncio

from loguru import logger

from config.settings import settings


async def auto_scroll(page, max_step=None, wait_seconds=None):
    max_step = settings.MAX_SCROLL_STEP if max_step is None else max_step
    wait_seconds = settings.SCROLL_WAIT_SECONDS if wait_seconds is None else wait_seconds

    steps = 0

    for _ in range(max_step):
        height = await page.evaluate('document.documentElement.scrollHeight')
        before = await page.evaluate('window.scrollY')

        await page.evaluate(
            'window.scrollBy(0, Math.max(window.innerHeight, 1000))'
        )
        steps += 1

        await asyncio.sleep(wait_seconds)

        after = await page.evaluate('window.scrollY')
        scrolled_to = await page.evaluate(
            'window.scrollY + window.innerHeight'
        )

        if scrolled_to >= height or after == before:
            break

    await page.evaluate('window.scrollTo(0, 0)')
    logger.debug(f'自动滚动完成（{steps} 步）')
