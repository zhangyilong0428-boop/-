"""
日志模块
基于 Python 标准 logging，输出到控制台和文件。
"""
import logging
from datetime import datetime
from pathlib import Path


def setup_logger(log_dir: str = "logs", level: str = "INFO") -> logging.Logger:
    """
    创建并配置全局 logger。

    参数:
        log_dir: 日志目录（相对项目根）
        level: 日志级别字符串，如 "INFO" / "DEBUG"
    返回:
        配置好的 logger 对象
    """
    project_root = Path(__file__).parent.parent
    log_path = project_root / log_dir
    # 目录不存在就创建
    log_path.mkdir(parents=True, exist_ok=True)

    # 用时间戳命名日志文件，便于多次运行区分
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = log_path / f"run_{timestamp}.log"

    # 拿到名为 ecommerce 的 logger，避免污染 root logger
    logger = logging.getLogger("ecommerce")
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    # 防止重复加 handler（多次调用 setup_logger 时）
    if logger.handlers:
        return logger

    # 统一格式：时间 - 级别 - 信息
    fmt = logging.Formatter(
        "%(asctime)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # 控制台输出
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(fmt)
    logger.addHandler(console_handler)

    # 文件输出
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(fmt)
    logger.addHandler(file_handler)

    logger.info(f"日志文件: {log_file}")
    return logger
