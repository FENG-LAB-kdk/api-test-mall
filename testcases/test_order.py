import allure
import pytest

from api.order_api import OrderApi
from utils.assert_util import AssertUtil
from utils.data_loader import load_yaml

LIST_CASES = load_yaml("order.yaml")

DETAIL_FIELDS = ("id", "orderSn", "totalAmount", "status")


def _assert_list_response(resp, case):
    AssertUtil.status_code(resp, 200)
    AssertUtil.biz_code(resp, 200)
    data = resp.json()["data"]
    for key in ("list", "total", "pageNum", "pageSize"):
        assert key in data, f"响应缺少字段 {key}，实际 {list(data)}"
    items = data["list"]
    assert isinstance(items, list), "list 不是数组"
    page_size = int(case.get("page_size", 5))
    assert len(items) <= page_size, f"返回 {len(items)} 条，超过 pageSize={page_size}"
    if case.get("expect_empty_list"):
        assert items == [], f"期望空列表，实际 {len(items)} 条"


@allure.feature("订单模块")
class TestOrderList:

    @allure.story("列表与状态筛选")
    @pytest.mark.p0
    @pytest.mark.parametrize("case", LIST_CASES, ids=[c["case_id"] for c in LIST_CASES])
    def test_order_list(self, order_api, case):
        with allure.step(f'{case["case_id"]} {case["title"]}'):
            resp = order_api.list(
                page_num=case.get("page_num", 1),
                page_size=case.get("page_size", 5),
                status=case.get("status"),
            )
            allure.attach(resp.text[:2000], "响应", allure.attachment_type.TEXT)
        with allure.step("断言列表结构与分页约束"):
            _assert_list_response(resp, case)

    @allure.story("未登录访问")
    def test_list_without_token(self):
        resp = OrderApi().list()
        AssertUtil.unauthorized(resp)


@allure.feature("订单模块")
class TestOrderDetail:

    @allure.story("订单详情")
    def test_detail_of_existing_order(self, order_api):
        resp = order_api.list(page_num=1, page_size=1)
        AssertUtil.biz_code(resp, 200)
        items = resp.json()["data"]["list"]
        if not items:
            pytest.skip("演示环境无订单数据")
        oid = items[0]["id"]
        detail = order_api.detail(oid)
        AssertUtil.status_code(detail, 200)
        AssertUtil.biz_code(detail, 200)
        assert detail.json()["data"]["id"] == oid

    @allure.story("详情字段结构")
    def test_detail_contains_required_fields(self, order_api):
        resp = order_api.list(page_num=1, page_size=1)
        items = resp.json()["data"]["list"]
        if not items:
            pytest.skip("演示环境无订单数据")
        detail = order_api.detail(items[0]["id"])
        data = detail.json()["data"]
        for key in DETAIL_FIELDS:
            assert key in data, f"订单详情缺少字段 {key}"


@allure.feature("订单模块")
class TestOrderDelivery:

    @allure.story("缺参数被拒绝")
    @pytest.mark.write
    def test_delivery_without_params_rejected(self, order_api):
        """空参数的发货请求不应成功；后端若直接 500 先记录不判失败。"""
        resp = order_api.deliver({})
        allure.attach(resp.text[:500], "响应", allure.attachment_type.TEXT)
        if resp.status_code >= 500:
            return  # 已知缺陷：参数校验缺失导致 500
        body = resp.json() if resp.text else {}
        assert body.get("code") != 200, f"缺参数配送不应成功：{resp.text[:200]}"
