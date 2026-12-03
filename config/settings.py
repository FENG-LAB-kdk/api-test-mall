import os
from pathlib import Path

import yaml

CONFIG_PATH = Path(__file__).parent / "env.yaml"


def load_env(env=None):
    """加载环境配置：优先 TEST_ENV 环境变量，默认 dev。"""
    env = env or os.getenv("TEST_ENV", "dev")
    with open(CONFIG_PATH, encoding="utf-8") as f:
        configs = yaml.safe_load(f)
    if env not in configs:
        raise ValueError(f"未知环境 {env}，可选：{list(configs)}")
    return configs[env]


class Settings:
    def __init__(self):
        cfg = load_env()
        self.env = os.getenv("TEST_ENV", "dev")
        # 环境变量优先（CI 中从 secrets 注入）；用 or 避免空字符串覆盖配置
        self.base_url = os.getenv("MALL_BASE_URL") or cfg["base_url"]
        self.username = os.getenv("MALL_USERNAME") or cfg["username"]
        self.password = os.getenv("MALL_PASSWORD") or cfg["password"]
        self.timeout = cfg["timeout"]


# 全局单例：导入时只读一次配置
settings = Settings()
