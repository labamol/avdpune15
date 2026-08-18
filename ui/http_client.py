import os

import requests


def request(method: str, path: str, token: str | None = None, **kwargs):
    headers = kwargs.pop("headers", {})
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return requests.request(method, f"{os.getenv('API_BASE_URL', 'http://127.0.0.1:8000')}{path}", headers=headers, **kwargs)
