from urllib.parse import urlparse


def is_valid_url(url):
    url = url.strip()
    if not url or any(ch.isspace() or ord(ch) < 32 for ch in url):
        return False

    try:
        parsed = urlparse(url)
    except ValueError:
        return False

    if parsed.scheme not in ('http', 'https'):
        return False

    if not parsed.netloc or not parsed.hostname:
        return False

    return '\ufeff' not in url


def normalize_url(url):
    url = url.strip().lstrip('\ufeff').strip()
    if not url.startswith(('http://', 'https://')):
        return 'https://' + url
    return url
