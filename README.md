# api-test-mall

mall 商城后台的接口自动化测试项目，pytest + requests 写的，测试数据放在 YAML 里。

![CI](https://github.com/FENG-LAB-kdk/api-test-mall/actions/workflows/api-test.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.11-blue)

## 被测系统

- 项目：[mall](https://github.com/macrozheng/mall)（开源电商，84k star）
- 接口地址：https://admin-api.macrozheng.com
- 演示账号：admin / macro123

## 快速开始

```bash
pip install -r requirements.txt

pytest --alluredir=./allure-results
allure serve ./allure-results
```

几个常用命令：

- `pytest -m "not write"`：不跑会写数据的用例
- `pytest -k login`：只跑登录
- `pytest -m smoke`：冒烟
- `pytest -m p0`：核心用例

## 用例情况

一共 61 条。演示环境只读，实际稳定可执行 57 条只读用例，4 条商品写操作用例自动跳过（本地部署 mall 后可全量执行）：

| 模块 | 条数 | 测了什么 |
|---|---:|---|
| 登录 | 21 | 正常登录、密码错误、账号不存在、空值、特殊字符、SQL 注入、XSS、超长、中文、空格；token 返回与 tokenHead；重复登录独立性 |
| 鉴权 | 7 | 无 token、错 token、篡改 token、空 token、格式错误、Bearer 前缀重复、有效 token |
| 商品 | 19 | 列表分页、关键字搜索、页码超界、详情、增删改（4 条写用例，演示环境自动跳过）、未登录访问 |
| 订单 | 14 | 列表按状态筛选、分页、超界、详情、缺参数发货、未登录访问 |

## 目录结构

```
config/     env.yaml 环境配置 + settings
api/        base_api + 各模块接口封装
testcases/  用例（只写调用和断言）
data/       YAML 测试数据
utils/      断言、日志、读 yaml
conftest.py fixture：登录、造数据 / 清理
```

## 说明

- 整个测试只登录一次（session 级 fixture），全量十几秒跑完
- 加用例只改 `data/*.yaml`，不用动代码
- 演示环境有个坑：登录失败时 HTTP 返回 200，错误在响应体的 code 里，所以用例断言了状态码、业务码、字段三层
- token 失效会自动重登一次
- 商品增删改会真实写演示环境，造的数据用完自动删；不想跑写操作加 `-m "not write"`

## CI

push 或 PR 到 main 时自动运行，Allure 结果上传到 artifact。

## 已知问题

- 演示环境只读：商品创建/更新/删除会返回“演示环境暂无修改权限”，对应 4 条写操作用例自动 skip；本地部署 mall 后可完整执行
- 演示环境网络偶尔不稳，CI 可能偶发失败，重跑即可
- 部分负向接口后端没做参数校验，偶尔直接返回 500
