# 电商平台自动化测试项目

> 基于 Python + Playwright 的电商前端流程自动化练习项目，用于学习 UI 自动化测试。

## 一、项目介绍

本项目是一个**学习用途**的端到端自动化测试 Demo，模拟真实用户在电商网站上的完整购物流程：

- 自动登录
- 随机浏览商品（含人类行为模拟：随机停留、滚动、鼠标轨迹）
- 加入购物车
- 走结算流程，**停在支付/确认页前，不会真实下单**
- 全程详细日志，运行结束生成测试报告

### 默认目标站点

默认目标是 [SauceDemo](https://www.saucedemo.com)——Sauce Labs 官方提供的**公开演示电商站**，专门给开发者练习自动化测试。它的特点：

- 完全合法、对脚本友好
- 测试账号是公开的（`standard_user` / `secret_sauce`）
- 页面元素稳定，有 `data-test` 属性

> 重要提示：**不要把本脚本对准真实生产站点（京东、淘宝、拼多多等）**。这些平台的用户协议禁止自动化访问，账号会被风控/封禁，且违反平台规则。如果你想换站点，需要自己重写选择器，并且确保你拥有该站点的授权。

## 二、目录结构

```
ecommerce-auto-test/
├── main.py                       # 入口
├── requirements.txt              # 依赖列表
├── README.md
├── .gitignore
├── config/
│   ├── config.example.yaml       # 示例配置（提交到 git）
│   └── config.yaml               # 你自己的配置（不提交）
├── src/
│   ├── __init__.py
│   ├── config_loader.py          # YAML 配置加载
│   ├── logger.py                 # 日志初始化
│   ├── retry.py                  # 重试装饰器
│   ├── report.py                 # 测试报告
│   ├── human_behavior.py         # 人类行为模拟
│   └── ecommerce_bot.py          # 主业务流程
├── logs/                         # 运行日志（自动生成）
└── reports/                      # 测试报告（自动生成）
```

## 三、环境搭建

### 1. 安装 Python 3.10+

- Windows：官网 https://www.python.org/downloads/ 下载安装，**安装时勾选 "Add Python to PATH"**
- macOS：`brew install python@3.11`
- Linux (Ubuntu)：`sudo apt install python3 python3-venv python3-pip`

验证：

```bash
python --version
# 应输出 Python 3.10.x 或更高
```

### 2. 创建虚拟环境（推荐）

在项目根目录执行：

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Mac / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. 安装 Python 依赖

```bash
pip install -r requirements.txt
```

### 4. 安装 Playwright 浏览器

Playwright 需要单独下载浏览器二进制（这一步是必须的，不能漏）：

```bash
playwright install chromium
```

> 想用 Firefox 或 Webkit 也可以：`playwright install`（下载全部）

## 四、配置文件说明

### 1. 复制示例配置

**Windows:**
```powershell
copy config\config.example.yaml config\config.yaml
```

**Mac / Linux:**
```bash
cp config/config.example.yaml config/config.yaml
```

### 2. 主要字段

| 字段                            | 说明                                       |
| ------------------------------- | ------------------------------------------ |
| `site.base_url`                 | 网站根 URL                                 |
| `credentials.username/password` | 登录账号                                   |
| `browser.headless`              | 是否后台运行（无界面）                     |
| `browser.slow_mo`               | 每个操作后的减速毫秒数（调试时设大一点）   |
| `behavior.browse_count`         | 浏览的商品数量                             |
| `behavior.add_to_cart_count`    | 加购的商品数量                             |
| `behavior.max_retries`          | 关键操作的重试次数                         |
| `shipping.*`                    | 结算时填写的收货信息                       |

> `config.yaml` 已在 `.gitignore` 中，不会被提交到 git，可以放心填账号密码。

## 五、运行

确保虚拟环境已激活，然后在项目根执行：

```bash
python main.py
```

可选参数：

```bash
# 无头模式（不显示浏览器窗口）
python main.py --headless

# 指定其他配置文件
python main.py --config config/my_config.yaml
```

运行结束后查看：

- 日志：`logs/run_<时间戳>.log`
- 报告：`reports/report_<时间戳>.txt` 和 `.json`

## 六、常见问题

### Q1：`playwright._impl._errors.Error: Executable doesn't exist at ...`

没安装浏览器二进制。执行：

```bash
playwright install chromium
```

### Q2：登录失败 / 元素找不到

1. 检查 `config.yaml` 中的账号密码是否正确
2. 把 `browser.headless` 改成 `false`，肉眼看一下浏览器实际跳到哪个页面
3. 把 `logging.level` 改成 `DEBUG`，看更详细的日志

### Q3：换成别的电商网站怎么办？

修改 `src/ecommerce_bot.py` 顶部的 `_SEL_*` 常量，把它们替换成新网站对应的 CSS 选择器。每个常量都标注了用途。

### Q4：遇到滑块验证码 / 复杂验证码

按你的要求，本脚本**不会绕过滑块验证码**，遇到时会记录日志并跳过。这是有意为之——破解验证码涉及法律风险。SauceDemo 演示站没有任何验证码。

### Q5：Windows 下 PowerShell 执行 `Activate.ps1` 报权限错误

以管理员身份打开 PowerShell 执行一次：

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

### Q6：`pip install` 慢

国内可以用清华源：

```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

## 七、学习扩展点（写在简历里也好看）

- 把同步 API 改成 `playwright.async_api`，用 asyncio 并发跑多账号
- 接入 `pytest` + `pytest-playwright`，把每个流程改成测试用例
- 集成 GitHub Actions，每天自动跑一次冒烟测试
- 用 `allure-pytest` 替换简易报告，生成更专业的测试报告
- 接入 OpenCV 处理简单图形验证码（仅在你拥有授权的网站上做）

## 八、免责声明

本项目仅用于个人学习和技术演示。请勿用于：

- 抢购/刷单/薅羊毛等任何违反平台规则的行为
- 未经授权对生产网站进行压测或扫描
- 任何违反《网络安全法》《数据安全法》及相关法律法规的行为

使用本项目造成的一切后果由使用者本人承担。
