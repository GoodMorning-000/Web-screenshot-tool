from utils.file_utils import sanitize_filename
from utils.url_utils import is_valid_url, normalize_url


def test_normalize_url_adds_https():
    assert normalize_url('example.com') == 'https://example.com'
    assert normalize_url('  example.com/path  ') == 'https://example.com/path'
    assert normalize_url('\ufeffexample.com') == 'https://example.com'


def test_normalize_url_keeps_scheme():
    assert normalize_url('http://example.com') == 'http://example.com'
    assert normalize_url('https://example.com') == 'https://example.com'


def test_is_valid_url():
    assert is_valid_url('https://example.com')
    assert is_valid_url('http://localhost:8000/page')
    assert is_valid_url('https://example.com/path?q=1#top')
    assert not is_valid_url('https://')
    assert not is_valid_url('ftp://example.com')
    assert not is_valid_url('not a url')
    assert not is_valid_url('https://exa mple.com')
    assert not is_valid_url('https://\ufeff')


def test_sanitize_filename_replaces_illegal_chars():
    assert sanitize_filename('example.com/a?b=1') == 'example.com_a_b=1'
    assert sanitize_filename('a\\b*c:d') == 'a_b_c_d'


def test_sanitize_filename_handles_empty_and_long_names():
    assert sanitize_filename('???') == 'page'
    assert len(sanitize_filename('a' * 300)) == 180
