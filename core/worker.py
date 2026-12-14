from loguru import logger

from core.screenshot import capture


async def process_url(browser_manager, url, semaphore):
    async with semaphore:
        page = None
        try:
            page = await browser_manager.new_page()
            await capture(page, url)
            return url, None

        except Exception as e:
            error_msg = str(e).split('\n')[0][:160]
            logger.error(f'{url} - 失败: {error_msg}')
            return url, error_msg

        finally:
            if page is not None:
                await page.context.close()
