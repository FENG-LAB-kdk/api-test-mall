from api.base_api import BaseApi
from config.settings import settings

_DEFAULT = object()


class AuthApi(BaseApi):
    """登录和用户信息接口。"""

    def login(self, username=_DEFAULT, password=_DEFAULT):
        payload = {
            "username": settings.username if username is _DEFAULT else username,
            "password": settings.password if password is _DEFAULT else password,
        }
        resp = self.post("/admin/login", json=payload)
        # 登录失败时 data 是 null，先判空再取 token
        if resp.status_code == 200:
            data = resp.json().get("data") or {}
            if data.get("token"):
                self.set_token(data["token"])
        return resp

    def info(self):
        return self.get("/admin/info")

    def relogin(self):
        resp = self.post(
            "/admin/login",
            json={"username": settings.username, "password": settings.password},
            allow_relogin=False,
        )
        if resp.status_code == 200:
            data = resp.json().get("data") or {}
            if data.get("token"):
                self.set_token(data["token"])
                return True
        return False
