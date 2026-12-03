class AssertUtil:
    """断言工具：失败时带上期望值、实际值和响应片段。"""

    @staticmethod
    def status_code(resp, expect=200):
        expect_list = expect if isinstance(expect, (list, tuple)) else [expect]
        assert resp.status_code in expect_list, (
            f"状态码错误：期望 {expect_list}，实际 {resp.status_code}，响应 {resp.text[:200]}"
        )

    @staticmethod
    def biz_code(resp, expect=200):
        body = resp.json()
        assert body.get("code") == expect, (
            f"业务码错误：期望 {expect}，实际 {body.get('code')}，响应 {resp.text[:200]}"
        )

    @staticmethod
    def biz_not_success(resp):
        body = resp.json()
        assert body.get("code") != 200, f"期望业务失败，实际成功：{resp.text[:200]}"

    @staticmethod
    def unauthorized(resp):
        """HTTP 401/403，或 HTTP 200 但业务码非 200，都算被拒绝。"""
        if resp.status_code in (401, 403):
            return
        assert resp.status_code == 200, (
            f"期望未授权响应，实际 {resp.status_code}：{resp.text[:200]}"
        )
        body = resp.json()
        assert body.get("code") != 200, f"期望未授权，实际成功：{resp.text[:200]}"

    @staticmethod
    def data_is_none(resp):
        body = resp.json() if resp.text else {}
        assert body.get("data") is None, f"期望 data 为空，实际 {body.get('data')}"

    @staticmethod
    def data_not_empty(resp, key):
        data = resp.json().get("data") or {}
        assert data.get(key), f"字段 {key} 为空，实际 {data}"
