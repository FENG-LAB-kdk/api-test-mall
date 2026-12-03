import time

import pytest

from api.auth_api import AuthApi
from api.order_api import OrderApi
from api.product_api import ProductApi


@pytest.fixture(scope="session")
def auth():
    """整个测试只登录一次，所有用例共用 token。"""
    api = AuthApi()
    resp = api.login()
    assert resp.status_code == 200 and resp.json().get("code") == 200, f"登录失败：{resp.text}"
    assert api.token
    return api


@pytest.fixture(scope="session")
def token(auth):
    return auth.token


@pytest.fixture()
def product_api(token):
    api = ProductApi()
    api.set_token(token)
    return api


@pytest.fixture()
def order_api(token):
    api = OrderApi()
    api.set_token(token)
    return api


@pytest.fixture()
def created_product(product_api):
    """新建一条商品，用例结束后删掉，返回 {id, name}。

    演示环境是只读的（返回“演示环境暂无修改权限”），写用例自动跳过。
    """
    name = f"自动化商品_{int(time.time() * 1000)}"
    resp = product_api.create({"name": name, "price": 99.9, "stock": 10})
    body = resp.json() if resp.text else {}
    if "暂无修改权限" in (body.get("message") or ""):
        pytest.skip("演示环境禁止写操作，写操作用例需在本地环境执行")
    assert resp.status_code == 200 and body.get("code") == 200, f"创建商品失败：{resp.text}"
    pid = (body.get("data") or {}).get("id")
    assert pid, f"创建商品失败：{resp.text}"
    yield {"id": pid, "name": name}
    product_api.delete(pid)
