"""
测试报告模块
用一个简单的计数器收集运行数据，结束时输出文本报告。
"""
import json
from datetime import datetime
from pathlib import Path


class TestReport:
    """收集自动化运行过程中的统计指标"""

    def __init__(self, report_dir: str = "reports"):
        self.start_time = datetime.now()
        self.end_time = None
        # 总点击次数（即尝试做某个动作的次数）
        self.total_clicks = 0
        # 成功次数
        self.success_count = 0
        # 失败次数
        self.fail_count = 0
        # 每一步的明细：{时间, 步骤名, 状态, 错误信息}
        self.steps: list[dict] = []

        # 报告输出目录
        project_root = Path(__file__).parent.parent
        self.report_path = project_root / report_dir
        self.report_path.mkdir(parents=True, exist_ok=True)

    def record(self, step_name: str, success: bool, message: str = "") -> None:
        """
        记录一次操作的结果。

        参数:
            step_name: 步骤名称，例如 "登录" / "加入购物车"
            success: 是否成功
            message: 附加信息（出错时填错误内容）
        """
        self.total_clicks += 1
        if success:
            self.success_count += 1
        else:
            self.fail_count += 1
        self.steps.append(
            {
                "time": datetime.now().strftime("%H:%M:%S"),
                "step": step_name,
                "status": "OK" if success else "FAIL",
                "message": message,
            }
        )

    def finalize(self) -> Path:
        """
        结束统计并把报告写入文件。
        返回报告文件路径，便于调用方提示用户。
        """
        self.end_time = datetime.now()
        # 总耗时（秒）
        duration = (self.end_time - self.start_time).total_seconds()
        # 成功率，避免除零
        success_rate = (
            self.success_count / self.total_clicks * 100 if self.total_clicks else 0.0
        )

        summary = {
            "开始时间": self.start_time.strftime("%Y-%m-%d %H:%M:%S"),
            "结束时间": self.end_time.strftime("%Y-%m-%d %H:%M:%S"),
            "总耗时(秒)": round(duration, 2),
            "总操作次数": self.total_clicks,
            "成功次数": self.success_count,
            "失败次数": self.fail_count,
            "成功率(%)": round(success_rate, 2),
            "明细": self.steps,
        }

        # 文件名带时间戳
        timestamp = self.end_time.strftime("%Y%m%d_%H%M%S")
        json_file = self.report_path / f"report_{timestamp}.json"
        txt_file = self.report_path / f"report_{timestamp}.txt"

        # 同时输出 JSON（机器可读）和 TXT（人类可读）
        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)

        with open(txt_file, "w", encoding="utf-8") as f:
            f.write("=" * 50 + "\n")
            f.write("        电商自动化测试报告\n")
            f.write("=" * 50 + "\n")
            for k, v in summary.items():
                if k == "明细":
                    continue
                f.write(f"{k}: {v}\n")
            f.write("-" * 50 + "\n")
            f.write("操作明细:\n")
            for step in self.steps:
                f.write(
                    f"  [{step['time']}] {step['step']:<20} "
                    f"{step['status']:<6} {step['message']}\n"
                )
            f.write("=" * 50 + "\n")

        return txt_file
