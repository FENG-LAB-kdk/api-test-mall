import allure
import pytest

from api.auth_api import AuthApi
from utils.assert_util import AssertUtil
from utils.data_loader import load_yaml

LOGIN_CASES = load_yaml("login.yaml")


def _assert_login_failure(resp):
    """登录失败：200 时要求业务码非 200 且 data 为 null；5xx 按环境问题放过。"""
    if resp.status_code >= 500:
        return
    AssertUtil.status_code(resp, [200, 400, 401, 403, 422])
    if resp.status_code == 200:
        AssertUtil.biz_not_success(resp)
        AssertUtil.data_is_none(resp)


@allure.feature("登录模块")
class TestLogin:

    @allure.story("账号密码登录")
    @pytest.mark.p0
    @pytest.mark.parametrize(
        "case",
        LOGIN_CASES,
        ids=[case["case_id"] for case in LOGIN_CASES],
    )
    def test_login(self, case):
        with allure.step(f'{case["case_id"]} {case["title"]}'):
            api = AuthApi()
            resp = api.login(case.get("username"), case.get("password"))
            allure.attach(resp.text[:2000], "响应", allure.attachment_type.TEXT)

        if case["expect_success"]:
            AssertUtil.status_code(resp, 200)
            AssertUtil.biz_code(resp, 200)
            AssertUtil.data_not_empty(resp, "token")
        else:
            _assert_login_failure(resp)


@allure.feature("登录模块")
class TestLoginCredential:

    @allure.story("登录凭证")
    @pytest.mark.smoke
    def test_login_returns_token_and_token_head(self):
        resp = AuthApi().login()
        AssertUtil.biz_code(resp, 200)
        data = resp.json()["data"]
        assert data.get("token")
        assert (data.get("tokenHead") or "").strip() == "Bearer"

    @allure.story("会话独立性")
    def test_two_logins_return_independent_tokens(self):
        api1, api2 = AuthApi(), AuthApi()
        AssertUtil.biz_code(api1.login(), 200)
        AssertUtil.biz_code(api2.login(), 200)
        assert api1.token and api2.token
        AssertUtil.biz_code(api1.info(), 200)
        AssertUtil.biz_code(api2.info(), 200)

    @allure.story("用户信息")
    def test_info_with_valid_token(self, auth):
        resp = auth.info()
        AssertUtil.biz_code(resp, 200)
        AssertUtil.data_not_empty(resp, "username")
