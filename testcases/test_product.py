import allure
import pytest

from api.product_api import ProductApi
from utils.assert_util import AssertUtil
from utils.data_loader import load_yaml

LIST_CASES = load_yaml("product.yaml")

DETAIL_FIELDS = ("id", "name", "price", "stock")


def _first_page(product_api):
    resp = product_api.list(page_num=1, page_size=1)
    AssertUtil.biz_code(resp, 200)
    return resp.json()["data"]["list"]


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


@allure.feature("商品模块")
class TestProductList:

    @allure.story("列表与筛选")
    @pytest.mark.p0
    @pytest.mark.parametrize("case", LIST_CASES, ids=[c["case_id"] for c in LIST_CASES])
    def test_product_list(self, product_api, case):
        with allure.step(f'{case["case_id"]} {case["title"]}'):
            resp = product_api.list(
                page_num=case.get("page_num", 1),
                page_size=case.get("page_size", 5),
                keyword=case.get("keyword"),
            )
            allure.attach(resp.text[:2000], "响应", allure.attachment_type.TEXT)
        with allure.step("断言列表结构与分页约束"):
            _assert_list_response(resp, case)

    @allure.story("分页正确性")
    def test_pages_do_not_overlap(self, product_api):
        page1 = product_api.list(page_num=1, page_size=5)
        page2 = product_api.list(page_num=2, page_size=5)
        AssertUtil.biz_code(page1, 200)
        AssertUtil.biz_code(page2, 200)
        ids1 = {item["id"] for item in page1.json()["data"]["list"]}
        ids2 = {item["id"] for item in page2.json()["data"]["list"]}
        if len(ids1) == 5 and ids2:
            assert ids1.isdisjoint(ids2), f"第 1、2 页数据重叠：{ids1 & ids2}"

    @allure.story("未登录访问")
    def test_list_without_token(self):
        resp = ProductApi().list()
        AssertUtil.unauthorized(resp)


@allure.feature("商品模块")
class TestProductDetail:

    @allure.story("商品详情")
    def test_detail_of_existing_product(self, product_api):
        items = _first_page(product_api)
        if not items:
            pytest.skip("演示环境无商品数据")
        pid = items[0]["id"]
        resp = product_api.detail(pid)
        AssertUtil.status_code(resp, 200)
        AssertUtil.biz_code(resp, 200)
        assert resp.json()["data"]["id"] == pid, "详情返回的商品 id 与请求不一致"

    @allure.story("详情字段结构")
    def test_detail_contains_required_fields(self, product_api):
        items = _first_page(product_api)
        if not items:
            pytest.skip("演示环境无商品数据")
        resp = product_api.detail(items[0]["id"])
        AssertUtil.biz_code(resp, 200)
        data = resp.json()["data"]
        for key in DETAIL_FIELDS:
            assert key in data, f"商品详情缺少字段 {key}"


@allure.feature("商品管理")
@pytest.mark.write
class TestProductCrud:
    """商品增删改，会写入演示环境，fixture 用完删除。"""

    @allure.story("创建商品")
    def test_create_product_returns_id(self, created_product):
        assert created_product["id"] > 0, "创建商品未返回有效 id"

    @allure.story("创建后检索")
    def test_created_product_visible_in_list(self, product_api, created_product):
        resp = product_api.list(keyword=created_product["name"])
        AssertUtil.biz_code(resp, 200)
        data = resp.json()["data"]
        assert data["total"] >= 1, "创建的商品未出现在列表中"
        names = [item["name"] for item in data["list"]]
        assert created_product["name"] in names, f"列表未包含新建商品：{names[:5]}"

    @allure.story("更新商品")
    def test_update_product_price(self, product_api, created_product):
        pid = created_product["id"]
        resp = product_api.update(
            pid,
            {"name": created_product["name"], "price": 88.8, "stock": 10},
        )
        AssertUtil.status_code(resp, 200)
        AssertUtil.biz_code(resp, 200)
        detail = product_api.detail(pid)
        AssertUtil.biz_code(detail, 200)
        price = detail.json()["data"]["price"]
        assert abs(float(price) - 88.8) < 0.01, f"价格未更新，实际 {price}"

    @allure.story("删除商品")
    def test_delete_product_then_search_empty(self, product_api, created_product):
        pid = created_product["id"]
        resp = product_api.delete(pid)
        AssertUtil.status_code(resp, 200)
        AssertUtil.biz_code(resp, 200)
        search = product_api.list(keyword=created_product["name"])
        AssertUtil.biz_code(search, 200)
        assert search.json()["data"]["total"] == 0, "删除后仍能检索到商品"
