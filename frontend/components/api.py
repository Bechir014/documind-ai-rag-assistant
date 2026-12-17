import os

import requests

API_URL = os.getenv("DOCUMIND_FRONTEND_API_URL", "http://localhost:8000").rstrip("/")


def api_get(path: str, **params):
    response = requests.get(f"{API_URL}/api{path}", params=params, timeout=30)
    response.raise_for_status()
    return response.json()


def api_post(path: str, *, json=None, files=None, timeout=120):
    response = requests.post(f"{API_URL}/api{path}", json=json, files=files, timeout=timeout)
    if not response.ok:
        raise requests.HTTPError(response.json().get("detail", response.text), response=response)
    return response.json() if response.content else None


def api_delete(path: str):
    response = requests.delete(f"{API_URL}/api{path}", timeout=30)
    response.raise_for_status()
