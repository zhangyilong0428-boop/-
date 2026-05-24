"""
电商自动化测试主流程
基于 Playwright 实现登录、浏览、加购、结算的完整链路。
默认目标站：SauceDemo (https://www.saucedemo.com)
   —— Sauce Labs 官方公开演示站，专供自动化练习。

如果想换成别的电商站，只需修改本文件中的选择器（以 _SEL_ 开头的常量）即可。
"""
import logging
import random
from playwright.sync_api import Page, TimeoutError as PWTimeoutError

from .human_behavior import (
    random_sleep,
    human_move_and_click,
    human_scroll,
)
from .retry import retry
from .report import TestReport


# ===== 选择器：集中在这里方便维护 =====
# SauceDemo 的页面元素都有 data-test 属性，非常稳定
_SEL_USERNAME = '[data-test="username"]'
_SEL_PASSWORD = '[data-test="password"]'
_SEL_LOGIN_BUTTON = '[data-test="login-button"]'
_SEL_INVENTORY_ITEM = '.inventory_item'
_SEL_ITEM_NAME = '.inventory_item_name'
_SEL_ADD_TO_CART_BTN = 'button:has-text("Add to cart")'
_SEL_BACK_TO_PRODUCTS = '[data-test="back-to-products"]'
_SEL_CART_LINK = '.shopping_cart_link'
_SEL_CHECKOUT_BTN = '[data-test="checkout"]'
_SEL_FIRST_NAME = '[data-test="firstName"]'
_SEL_LAST_NAME = '[data-test="lastName"]'
_SEL_POSTAL_CODE = '[data-test="postalCode"]'
_SEL_CONTINUE_BTN = '[data-test="continue"]'
_SEL_FINISH_BTN = '[data-test="finish"]'


class EcommerceBot:
    """电商自动化测试机器人"""

    def __init__(self, page: Page, config: dict, report: TestReport):
        self.page = page
        self.config = config
        self.report = report
        self.logger = logging.getLogger("ecommerce")
        # 把行为参数提取出来，方便后续调用
        self.behavior = config["behavior"]
        self.min_wait = self.behavior["min_wait"]
        self.max_wait = self.behavior["max_wait"]

    # -----------------------------------------------------------
    # 1. 登录
    # -----------------------------------------------------------
    @retry(max_attempts=3, delay=2.0)
    def login(self) -> None:
        """打开登录页并填写账号密码"""
        site = self.config["site"]
        cred = self.config["credentials"]
        self.logger.info(f"打开登录页: {site['login_url']}")
        self.page.goto(site["login_url"])
        random_sleep(self.min_wait, self.max_wait)

        try:
            # 填用户名
            self.page.fill(_SEL_USERNAME, cred["username"])
            random_sleep(0.3, 0.8)
            # 填密码
            self.page.fill(_SEL_PASSWORD, cred["password"])
            random_sleep(0.3, 0.8)
            # 点击登录按钮（用人类点击）
            human_move_and_click(self.page, _SEL_LOGIN_BUTTON)

            # 登录成功后会跳转到 inventory 页面
            self.page.wait_for_url("**/inventory.html", timeout=10000)
            self.logger.info("登录成功")
            self.report.record("登录", True)
        except PWTimeoutError as e:
            self.report.record("登录", False, f"超时: {e}")
            raise
        except Exception as e:
            self.report.record("登录", False, str(e))
            raise

    # -----------------------------------------------------------
    # 2. 商品浏览
    # -----------------------------------------------------------
    def browse_products(self) -> None:
        """随机进入若干个商品详情页，模拟浏览"""
        count = self.behavior["browse_count"]
        self.logger.info(f"开始浏览商品，计划浏览 {count} 个")

        for i in range(count):
            try:
                # 每次都重新拿列表，避免上次返回后元素引用失效
                items = self.page.locator(_SEL_INVENTORY_ITEM)
                total = items.count()
                if total == 0:
                    self.logger.warning("商品列表为空，跳过浏览")
                    self.report.record("浏览商品", False, "列表为空")
                    return

                # 随机挑一个商品
                idx = random.randint(0, total - 1)
                item = items.nth(idx)
                # 拿到商品名（用于日志）
                name = item.locator(_SEL_ITEM_NAME).inner_text()
                self.logger.info(f"[{i + 1}/{count}] 进入商品: {name}")

                # 点击商品名进入详情页
                item.locator(_SEL_ITEM_NAME).click()
                random_sleep(self.min_wait, self.max_wait)

                # 模拟阅读：滚动 + 停留
                human_scroll(self.page, scroll_times=random.randint(2, 4))
                browse_time = random.uniform(
                    self.behavior["min_browse_time"],
                    self.behavior["max_browse_time"],
                )
                self.logger.debug(f"详情页停留 {browse_time:.1f} 秒")
                self.page.wait_for_timeout(int(browse_time * 1000))

                # 返回列表
                human_move_and_click(self.page, _SEL_BACK_TO_PRODUCTS)
                random_sleep(self.min_wait, self.max_wait)
                self.report.record("浏览商品", True, name)
            except Exception as e:
                self.logger.error(f"浏览第 {i + 1} 个商品出错: {e}")
                self.report.record("浏览商品", False, str(e))
                # 出错就尝试回到列表页
                try:
                    self.page.goto(self.config["site"]["base_url"] + "/inventory.html")
                except Exception:
                    pass

    # -----------------------------------------------------------
    # 3. 加入购物车
    # -----------------------------------------------------------
    def add_items_to_cart(self) -> int:
        """把若干商品加入购物车，返回成功加购的数量"""
        target = self.behavior["add_to_cart_count"]
        self.logger.info(f"开始加入购物车，计划加 {target} 个")
        added = 0

        # 拿到所有 "Add to cart" 按钮
        buttons = self.page.locator(_SEL_ADD_TO_CART_BTN)
        total = buttons.count()
        if total == 0:
            self.logger.warning("没有可加购的商品")
            return 0

        # 随机选 target 个不重复的索引
        indices = random.sample(range(total), min(target, total))
        for idx in indices:
            try:
                # 每次重新查询 locator，避免点击后 DOM 变化导致索引错位
                btns = self.page.locator(_SEL_ADD_TO_CART_BTN)
                if idx >= btns.count():
                    # 已经被加过了，跳过
                    continue
                btns.nth(idx).scroll_into_view_if_needed()
                random_sleep(0.3, 0.8)
                btns.nth(idx).click()
                self.logger.info(f"加入购物车 #{idx + 1}")
                added += 1
                self.report.record("加入购物车", True, f"商品索引 {idx}")
                random_sleep(self.min_wait, self.max_wait)
            except Exception as e:
                self.logger.error(f"加购失败 (idx={idx}): {e}")
                self.report.record("加入购物车", False, str(e))

        # 验证：购物车角标应该出现一个数字
        try:
            badge = self.page.locator(".shopping_cart_badge")
            if badge.count() > 0:
                badge_text = badge.inner_text()
                self.logger.info(f"购物车角标显示: {badge_text}")
            else:
                self.logger.warning("未发现购物车角标")
        except Exception as e:
            self.logger.warning(f"读取购物车角标失败: {e}")

        return added

    # -----------------------------------------------------------
    # 4. 结算流程（不实际支付）
    # -----------------------------------------------------------
    def checkout(self) -> None:
        """进入购物车 -> 点击结算 -> 填地址 -> 停在最终确认页"""
        self.logger.info("开始结算流程")
        ship = self.config["shipping"]

        try:
            # 进入购物车
            human_move_and_click(self.page, _SEL_CART_LINK)
            self.page.wait_for_url("**/cart.html", timeout=10000)
            random_sleep(self.min_wait, self.max_wait)
            self.report.record("进入购物车", True)

            # 点击 Checkout
            human_move_and_click(self.page, _SEL_CHECKOUT_BTN)
            self.page.wait_for_url("**/checkout-step-one.html", timeout=10000)
            random_sleep(self.min_wait, self.max_wait)

            # 填收货信息
            self.page.fill(_SEL_FIRST_NAME, ship["first_name"])
            random_sleep(0.2, 0.5)
            self.page.fill(_SEL_LAST_NAME, ship["last_name"])
            random_sleep(0.2, 0.5)
            self.page.fill(_SEL_POSTAL_CODE, ship["postal_code"])
            random_sleep(0.2, 0.5)
            self.report.record("填写收货地址", True)

            # 进入下一步：订单总览
            human_move_and_click(self.page, _SEL_CONTINUE_BTN)
            self.page.wait_for_url("**/checkout-step-two.html", timeout=10000)
            random_sleep(self.min_wait, self.max_wait)

            # —— 关键安全停止点 ——
            # 演示站这里是 Finish 按钮，点击后会"完成订单"
            # 真实站点这里就是支付页，绝对不能自动点
            # 我们只滚动浏览，停在这里不点
            self.logger.info("已抵达订单确认页，按要求停在此处不实际下单")
            human_scroll(self.page, scroll_times=2)
            self.report.record("到达支付/确认页", True, "未点击 Finish")

        except Exception as e:
            self.logger.error(f"结算流程出错: {e}")
            self.report.record("结算流程", False, str(e))

    # -----------------------------------------------------------
    # 一键运行整套流程
    # -----------------------------------------------------------
    def run(self) -> None:
        """按顺序跑完整个流程，任一步骤失败都会被记录但不中断后续"""
        try:
            self.login()
        except Exception:
            self.logger.error("登录失败，终止后续流程")
            return

        try:
            self.browse_products()
        except Exception as e:
            self.logger.error(f"浏览阶段异常: {e}")

        try:
            self.add_items_to_cart()
        except Exception as e:
            self.logger.error(f"加购阶段异常: {e}")

        try:
            self.checkout()
        except Exception as e:
            self.logger.error(f"结算阶段异常: {e}")
