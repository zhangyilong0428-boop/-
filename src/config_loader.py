"""
配置加载模块
负责从 YAML 文件读取配置，并提供给其他模块使用。
"""
from pathlib import Path
import yaml


def load_config(config_path: str = "config/config.yaml") -> dict:
    """
    从指定路径加载 YAML 配置文件。

    参数:
        config_path: 配置文件路径（相对于项目根目录）
    返回:
        dict: 解析后的配置字典
    异常:
        FileNotFoundError: 配置文件不存在时抛出
    """
    # 把相对路径转成基于项目根目录的绝对路径
    # __file__ 是当前文件路径，parent.parent 就是项目根
    project_root = Path(__file__).parent.parent
    full_path = project_root / config_path

    # 没找到配置文件就提示用户先复制 example
    if not full_path.exists():
        raise FileNotFoundError(
            f"配置文件不存在: {full_path}\n"
            f"请先复制 config/config.example.yaml 为 config/config.yaml 并修改"
        )

    # 用 utf-8 读取，避免中文乱码
    with open(full_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    return config
