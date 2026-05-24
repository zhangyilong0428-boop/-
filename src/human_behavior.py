"""
人类行为模拟模块
功能：随机等待、随机 User-Agent、模拟鼠标移动轨迹、随机滚动页面。
仅用于本地学习和演示站点测试，请勿用于真实生产环境。
"""
import random
import time
from playwright.sync_api import Page


# 常见浏览器的 User-Agent 列表，每次启动随机选一个
USER_AGENTS = [
    # Chrome on Windows
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    # Chrome on Mac
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    # Firefox on Windows
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) "
    "Gecko/20100101 Firefox/121.0",
    # Edge on Windows
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
    # Safari on Mac
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 "
    "(KHTML, like Gecko) Version/17.0 Safari/605.1.15",
]


def random_user_agent() -> str:
    """随机返回一个 User-Agent 字符串"""
    return random.choice(USER_AGENTS)


def random_sleep(min_sec: float = 1.0, max_sec: float = 3.0) -> None:
    """
    随机停顿一段时间，模拟人类思考。
    用 uniform 拿到浮点数，让节奏不那么机械。
    """
    duration = random.uniform(min_sec, max_sec)
    time.sleep(duration)


def human_move_and_click(page: Page, selector: str, timeout: int = 15000) -> None:
    """
    模拟人类先把鼠标移动到目标位置，再点击。
    比直接 page.click() 更像真人。

    参数:
        page: Playwright Page 对象
        selector: CSS / XPath / 文本选择器
        timeout: 等待元素出现的超时时间（毫秒）
    """
    # 先确保元素已经出现并可交互
    locator = page.locator(selector).first
    locator.wait_for(state="visible", timeout=timeout)

    # 拿到元素的中心坐标
    box = locator.bounding_box()
    if box is None:
        # 拿不到坐标就直接退化成普通点击
        locator.click()
        return

    # 中心点加一点点随机偏移，避免每次都点在同一像素
    target_x = box["x"] + box["width"] / 2 + random.uniform(-3, 3)
    target_y = box["y"] + box["height"] / 2 + random.uniform(-3, 3)

    # steps 参数让 Playwright 把鼠标移动拆成多个小步，呈现轨迹
    page.mouse.move(target_x, target_y, steps=random.randint(15, 30))
    # 移动后短暂停顿再点击
    time.sleep(random.uniform(0.1, 0.3))
    page.mouse.click(target_x, target_y)


def human_scroll(page: Page, scroll_times: int = 3) -> None:
    """
    模拟人类阅读时的滚动行为：上下滚动若干次，每次距离随机。

    参数:
        page: Playwright Page 对象
        scroll_times: 滚动次数
    """
    for _ in range(scroll_times):
        # 大部分时间向下滚，偶尔向上回看
        delta_y = random.randint(200, 600)
        if random.random() < 0.2:
            delta_y = -delta_y
        page.mouse.wheel(0, delta_y)
        time.sleep(random.uniform(0.4, 1.0))
