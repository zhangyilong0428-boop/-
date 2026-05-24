"""
项目入口
运行方式（在项目根目录）:
    python main.py
可选参数:
    --headless         无头模式运行
    --config PATH      指定配置文件路径，默认 config/config.yaml
"""
import argparse
import sys

from playwright.sync_api import sync_playwright

from src.config_loader import load_config
from src.logger import setup_logger
from src.report import TestReport
from src.human_behavior import random_user_agent
from src.ecommerce_bot import EcommerceBot


def parse_args() -> argparse.Namespace:
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="电商自动化测试")
    parser.add_argument(
        "--headless",
        action="store_true",
        help="无头模式（覆盖配置文件中的 headless 设置）",
    )
    parser.add_argument(
        "--config",
        default="config/config.yaml",
        help="配置文件路径，默认 config/config.yaml",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    # 1. 加载配置
    try:
        config = load_config(args.config)
    except FileNotFoundError as e:
        print(f"[错误] {e}")
        return 1

    # 2. 初始化日志
    log_cfg = config.get("logging", {})
    logger = setup_logger(
        log_dir=log_cfg.get("log_dir", "logs"),
        level=log_cfg.get("level", "INFO"),
    )

    # 3. 初始化报告
    report = TestReport(report_dir=config.get("report", {}).get("report_dir", "reports"))

    # 命令行 --headless 优先级高于配置文件
    headless = args.headless or config["browser"]["headless"]
    ua = random_user_agent()
    logger.info(f"启动浏览器 (headless={headless})")
    logger.info(f"本次使用 User-Agent: {ua}")

    # 4. 启动 Playwright 浏览器
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=headless,
            slow_mo=config["browser"].get("slow_mo", 0),
        )
        context = browser.new_context(
            viewport={
                "width": config["browser"]["viewport_width"],
                "height": config["browser"]["viewport_height"],
            },
            user_agent=ua,
        )
        # 设置默认超时
        context.set_default_timeout(config["browser"]["timeout"])
        page = context.new_page()

        # 5. 跑机器人主流程
        bot = EcommerceBot(page=page, config=config, report=report)
        try:
            bot.run()
        except KeyboardInterrupt:
            logger.warning("用户中断")
        except Exception as e:
            logger.exception(f"主流程出现未捕获异常: {e}")
        finally:
            # 6. 收尾：写报告 + 关浏览器
            report_file = report.finalize()
            logger.info(f"报告已生成: {report_file}")
            # 给一点观察时间再关
            page.wait_for_timeout(2000)
            context.close()
            browser.close()

    return 0


if __name__ == "__main__":
    sys.exit(main())
