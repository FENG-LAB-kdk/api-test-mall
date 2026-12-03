from api.base_api import BaseApi


class OrderApi(BaseApi):
    """订单接口封装：列表 / 详情 / 发货。"""

    def list(self, page_num=1, page_size=5, status=None):
        params = {"pageNum": page_num, "pageSize": page_size}
        if status is not None:
            params["status"] = status
        return self.get("/order/list", params=params)

    def detail(self, order_id):
        return self.get(f"/order/{order_id}")

    def deliver(self, data):
        return self.post("/order/update/delivery", json=data)
