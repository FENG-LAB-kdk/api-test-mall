from pathlib import Path

import yaml

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def load_yaml(filename):
    """从 data/ 目录读取 YAML 测试数据，返回列表或字典。"""
    path = DATA_DIR / filename
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)
