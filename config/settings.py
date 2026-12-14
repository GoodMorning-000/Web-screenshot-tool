from pydantic import BaseModel


class Settings(BaseModel):
    HEADLESS: bool = True

    WINDOW_WIDTH: int = 1920
    WINDOW_HEIGHT: int = 1080

    PAGE_TIMEOUT: int = 60000
    NETWORK_IDLE_TIMEOUT: int = 10000

    MAX_CONCURRENT: int = 5
    MAX_RETRY: int = 3
    RETRY_WAIT_SECONDS: float = 2.0

    MAX_SCROLL_STEP: int = 10
    SCROLL_WAIT_SECONDS: float = 0.5

    URLS_FILE: str = 'data/urls.txt'
    FAILED_URLS_FILE: str = 'data/failed_urls.txt'
    OUTPUT_DIR: str = 'screenshots'
    LOG_FILE: str = 'logs/runtime.log'
    LOG_ROTATION: str = '50 MB'
    LOG_RETENTION: str = '7 days'


settings = Settings()
