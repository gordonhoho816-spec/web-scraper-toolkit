"""Polite HTTP fetching: rotating user-agents, automatic retries with
exponential backoff, and a configurable delay so you don't hammer a server."""
from __future__ import annotations

import random
import time

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# A few realistic desktop user-agents to rotate through.
DEFAULT_USER_AGENTS = [
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64; rv:125.0) Gecko/20100101 Firefox/125.0",
]


class Fetcher:
    """A thin, well-behaved wrapper around requests.Session.

    Parameters
    ----------
    delay : float
        Base seconds to sleep before every request (rate limiting).
    jitter : float
        Extra random seconds in [0, jitter) added to each delay.
    timeout : int
        Per-request timeout in seconds.
    max_retries : int
        Retry count for transient errors (429/5xx) with exponential backoff.
    user_agents : list[str] | None
        Pool of UA strings to rotate. Defaults to DEFAULT_USER_AGENTS.
    headers : dict | None
        Extra headers merged into every request.
    proxies : dict | None
        Optional requests-style proxy mapping, e.g. {"https": "http://ip:port"}.
    """

    def __init__(
        self,
        delay: float = 1.0,
        jitter: float = 0.5,
        timeout: int = 20,
        max_retries: int = 3,
        user_agents: list[str] | None = None,
        headers: dict | None = None,
        proxies: dict | None = None,
    ) -> None:
        self.delay = delay
        self.jitter = jitter
        self.timeout = timeout
        self.user_agents = user_agents or DEFAULT_USER_AGENTS
        self.extra_headers = headers or {}
        self.proxies = proxies

        self.session = requests.Session()
        retry = Retry(
            total=max_retries,
            backoff_factor=0.8,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "HEAD"],
            respect_retry_after_header=True,
        )
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

    def get(self, url: str, **kwargs) -> str:
        """Fetch a URL and return response text. Raises on HTTP errors."""
        time.sleep(self.delay + random.uniform(0, self.jitter))
        headers = {
            "User-Agent": random.choice(self.user_agents),
            "Accept-Language": "en-US,en;q=0.9,zh-CN;q=0.8",
        }
        headers.update(self.extra_headers)
        resp = self.session.get(
            url, headers=headers, timeout=self.timeout, proxies=self.proxies, **kwargs
        )
        resp.raise_for_status()
        # requests defaults to ISO-8859-1 for text/* when the server omits a
        # charset, which mangles UTF-8 pages (e.g. "£" -> "Â£", garbled Chinese).
        # Trust an explicit header charset; otherwise sniff the real encoding.
        content_type = resp.headers.get("Content-Type", "").lower()
        if "charset=" not in content_type:
            resp.encoding = resp.apparent_encoding or resp.encoding
        return resp.text

    def close(self) -> None:
        self.session.close()

    def __enter__(self) -> "Fetcher":
        return self

    def __exit__(self, *exc) -> None:
        self.close()
