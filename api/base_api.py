import time

import requests

from config.settings import settings
from utils.logger import get_logger

logger = get_logger()


class BaseApi:
    """接口基类：统一 session、超时、token、日志，401 时重登一次。"""

    def __init__(self):
        self.base_url = settings.base_url.rstrip("/")
        self.timeout = settings.timeout
        self.session = requests.Session()
        self.token = None

    def set_token(self, token):
        self.token = token

    def _headers(self, extra=None):
        headers = {"Content-Type": "application/json"}
        if extra:
            headers.update(extra)
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def request(self, method, path, allow_relogin=True, **kwargs):
        url = self.base_url + path
        kwargs.setdefault("timeout", self.timeout)
        kwargs["headers"] = self._headers(kwargs.get("headers"))

        start = time.time()
        resp = self.session.request(method, url, **kwargs)
        cost = (time.time() - start) * 1000
        logger.info("%-6s %s -> %s (%.0fms)", method, path, resp.status_code, cost)

        # token 失效时重登并重试一次；allow_relogin=False 防止重登请求再触发
        if allow_relogin and resp.status_code == 401 and self.token:
            logger.warning("token 失效，尝试重新登录")
            if self.relogin():
                kwargs["headers"] = self._headers(kwargs.get("headers"))
                resp = self.session.request(method, url, **kwargs)

        return resp

    def get(self, path, **kwargs):
        return self.request("GET", path, **kwargs)

    def post(self, path, **kwargs):
        return self.request("POST", path, **kwargs)

    def relogin(self):
        return False
