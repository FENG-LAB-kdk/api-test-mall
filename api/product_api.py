from api.base_api import BaseApi


class ProductApi(BaseApi):
    """商品接口封装：列表 / 详情 / 增删改。"""

    def list(self, page_num=1, page_size=5, keyword=None):
        params = {"pageNum": page_num, "pageSize": page_size}
        if keyword:
            params["keyword"] = keyword
        return self.get("/product/list", params=params)

    def detail(self, product_id):
        return self.get(f"/product/updateInfo/{product_id}")

    def create(self, data):
        return self.post("/product/create", json=data)

    def update(self, product_id, data):
        return self.post(f"/product/update/{product_id}", json=data)

    def delete(self, product_id):
        return self.post(f"/product/delete/{product_id}")
