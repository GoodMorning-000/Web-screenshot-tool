import os
import re


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)


def sanitize_filename(name, max_length=180):
    cleaned = re.sub(r'[\\/*?:"<>|]', '_', name)
    cleaned = cleaned.strip('._ ')
    cleaned = re.sub(r'_+', '_', cleaned)

    if not cleaned:
        cleaned = 'page'

    return cleaned[:max_length]
