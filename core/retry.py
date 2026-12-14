from loguru import logger
from tenacity import AsyncRetrying
from tenacity import stop_after_attempt
from tenacity import wait_fixed

from config.settings import settings


def _log_retry(retry_state):
    exc = retry_state.outcome.exception()
    error_msg = str(exc).split('\n')[0][:120] if exc else '未知错误'
    logger.warning(
        f'第 {retry_state.attempt_number} 次尝试失败，准备重试: {error_msg}'
    )


def retrying():
    return AsyncRetrying(
        stop=stop_after_attempt(max(1, settings.MAX_RETRY)),
        wait=wait_fixed(settings.RETRY_WAIT_SECONDS),
        reraise=True,
        before_sleep=_log_retry,
    )
