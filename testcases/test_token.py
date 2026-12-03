import allure
import pytest

from api.auth_api import AuthApi
from utils.assert_util import AssertUtil


@allure.feature("鉴权模块")
class TestTokenAuth:

    @allure.story("无 token 访问")
    def test_without_token(self):
        resp = AuthApi().info()
        AssertUtil.unauthorized(resp)

    @allure.story("错误 token")
    def test_with_wrong_token(self):
        api = AuthApi()
        api.set_token("abc123")
        AssertUtil.unauthorized(api.info())

    @allure.story("篡改 token")
    def test_with_tampered_token(self, auth):
        parts = auth.token.split(".")
        assert len(parts) == 3, "token 不是标准 JWT 格式"
        tampered = f"{parts[0]}.{parts[1][::-1]}.{parts[2]}"
        api = AuthApi()
        api.set_token(tampered)
        AssertUtil.unauthorized(api.info())

    @allure.story("空 token")
    def test_with_empty_token(self):
        api = AuthApi()
        api.set_token("")
        AssertUtil.unauthorized(api.info())

    @allure.story("非法格式 token")
    def test_with_malformed_token(self):
        api = AuthApi()
        api.set_token("not-a-jwt-token")
        AssertUtil.unauthorized(api.info())

    @allure.story("Bearer 前缀重复")
    def test_with_duplicated_bearer_prefix(self, auth):
        api = AuthApi()
        api.set_token(f"Bearer {auth.token}")
        AssertUtil.unauthorized(api.info())

    @allure.story("有效 token")
    @pytest.mark.smoke
    def test_with_valid_token(self, auth):
        resp = auth.info()
        AssertUtil.status_code(resp, 200)
        AssertUtil.biz_code(resp, 200)
        AssertUtil.data_not_empty(resp, "username")
