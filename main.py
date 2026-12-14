import argparse
import asyncio
import time
from pathlib import Path

from loguru import logger

from core.browser import BrowserManager
from core.worker import process_url
from config.settings import settings
from utils.file_utils import ensure_dir
from utils.url_utils import is_valid_url, normalize_url


def parse_args():
    parser = argparse.ArgumentParser(
        prog='web-screenshot-tool',
        description='基于 Playwright 的高并发网页截图工具',
    )
    parser.add_argument(
        '-f', '--file',
        default=settings.URLS_FILE,
        help=f'URL 列表文件路径（默认: {settings.URLS_FILE}）',
    )
    parser.add_argument(
        '-o', '--output',
        default=settings.OUTPUT_DIR,
        help=f'截图输出目录（默认: {settings.OUTPUT_DIR}）',
    )
    parser.add_argument(
        '-c', '--concurrency',
        type=int,
        default=settings.MAX_CONCURRENT,
        help=f'最大并发数（默认: {settings.MAX_CONCURRENT}）',
    )
    parser.add_argument(
        '-t', '--timeout',
        type=int,
        default=settings.PAGE_TIMEOUT,
        help=f'页面加载超时时间，毫秒（默认: {settings.PAGE_TIMEOUT}）',
    )
    parser.add_argument(
        '--retries',
        type=int,
        default=settings.MAX_RETRY,
        help=f'失败最大尝试次数（默认: {settings.MAX_RETRY}）',
    )
    parser.add_argument(
        '--headed',
        action='store_true',
        help='显示浏览器窗口（默认无头模式）',
    )
    parser.add_argument(
        '--version',
        action='version',
        version='Web-screenshot-tool 1.1.0',
    )
    return parser.parse_args()


def setup_logging():
    ensure_dir('logs')

    logger.remove()

    logger.level('INFO', color='<blue>')
    logger.level('SUCCESS', color='<green>')
    logger.level('ERROR', color='<red>')
    logger.level('WARNING', color='<yellow>')

    logger.add(
        settings.LOG_FILE,
        rotation=settings.LOG_ROTATION,
        retention=settings.LOG_RETENTION,
        format='{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}'
    )

    logger.add(
        sink=print,
        format='<green>{time:YYYY-MM-DD HH:mm:ss}</green> | {level: <8} | <cyan>{message}</cyan>',
        colorize=True
    )


def load_urls(urls_file):
    path = Path(urls_file)
    if not path.exists():
        raise FileNotFoundError(f'URL 列表文件不存在: {path}')

    urls = []
    seen = set()
    skipped = 0

    for line in path.read_text(encoding='utf-8-sig').splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue

        normalized = normalize_url(line)
        if not is_valid_url(normalized):
            skipped += 1
            logger.warning(f'跳过无效 URL: {line}')
            continue

        if normalized in seen:
            continue

        seen.add(normalized)
        urls.append(normalized)

    if skipped:
        logger.info(f'已跳过 {skipped} 个无效 URL')

    return urls


async def main():
    args = parse_args()

    settings.HEADLESS = not args.headed
    settings.OUTPUT_DIR = args.output
    settings.MAX_CONCURRENT = max(1, args.concurrency)
    settings.PAGE_TIMEOUT = max(1000, args.timeout)
    settings.MAX_RETRY = max(1, args.retries)

    setup_logging()

    logger.info('Web网页截图工具启动')

    try:
        urls = load_urls(args.file)
    except FileNotFoundError as e:
        logger.error(str(e))
        return 1

    if not urls:
        logger.warning('没有可截图的 URL，请检查 URL 列表文件')
        return 0

    ensure_dir(settings.OUTPUT_DIR)

    logger.info(f'共 {len(urls)} 个 URL，并发数 {settings.MAX_CONCURRENT}')

    browser_manager = BrowserManager()
    started_at = time.perf_counter()

    await browser_manager.start()

    semaphore = asyncio.Semaphore(settings.MAX_CONCURRENT)

    try:
        results = await asyncio.gather(
            *[
                process_url(browser_manager, url, semaphore)
                for url in urls
            ]
        )
    finally:
        await browser_manager.close()

    failed = [(url, error) for url, error in results if error is not None]
    success_count = len(urls) - len(failed)

    failed_file = Path(settings.FAILED_URLS_FILE)
    ensure_dir(str(failed_file.parent))
    failed_file.write_text(
        '\n'.join(url for url, _ in failed) + ('\n' if failed else ''),
        encoding='utf-8'
    )

    elapsed = time.perf_counter() - started_at
    logger.info(
        f'执行完成: 成功 {success_count}，失败 {len(failed)}，'
        f'耗时 {elapsed:.1f}s，截图保存在 {settings.OUTPUT_DIR}'
    )

    if failed:
        logger.warning(f'失败 URL 已记录到 {settings.FAILED_URLS_FILE}')

    return 0 if not failed else 1


if __name__ == '__main__':
    raise SystemExit(asyncio.run(main()))
