"""
重试装饰器
任何被装饰的函数遇到异常都会自动重试，超过最大次数才真正抛出。
"""
import functools
import logging
import time
from typing import Callable


def retry(max_attempts: int = 3, delay: float = 1.0):
    """
    返回一个装饰器，让被装饰函数在抛异常时自动重试。

    参数:
        max_attempts: 最大尝试次数（包含第一次）
        delay: 两次尝试之间的间隔秒数
    用法:
        @retry(max_attempts=3, delay=1.0)
        def some_action(): ...
    """

    def decorator(func: Callable):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            logger = logging.getLogger("ecommerce")
            last_exc = None
            # 尝试 max_attempts 次
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    last_exc = exc
                    logger.warning(
                        f"[{func.__name__}] 第 {attempt}/{max_attempts} 次失败: {exc}"
                    )
                    # 不是最后一次就等一下再重试
                    if attempt < max_attempts:
                        time.sleep(delay)
            # 所有尝试都失败，向上抛出最后一次的异常
            logger.error(f"[{func.__name__}] 重试 {max_attempts} 次仍失败")
            raise last_exc  # type: ignore

        return wrapper

    return decorator
