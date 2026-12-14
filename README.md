# Web网页截图工具

[![CI](https://github.com/GoodMorning-000/Web-screenshot-tool/actions/workflows/ci.yml/badge.svg)](https://github.com/GoodMorning-000/Web-screenshot-tool/actions/workflows/ci.yml)

基于 Playwright 构建的网页批量截图工具，支持高并发、自动重试、懒加载滚动、失败记录和自定义浏览器。

## 功能特性

- ✅ **高稳定性**: 基于 Playwright 实现可靠的浏览器自动化，等待页面加载并提供 `networkidle` 超时回退
- ✅ **高并发**: 基于 AsyncIO 信号量控制并发数，每个任务独立上下文、用完即关
- ✅ **反检测**: 注入浏览器指纹伪装脚本以降低被机器人检测的概率
- ✅ **自动重试**: 使用 tenacity 对失败任务自动重试并记录重试日志
- ✅ **自动日志**: 使用 loguru 同时输出控制台日志与滚动日志文件
- ✅ **自动懒加载**: 根据视口高度自动滚动页面，触发懒加载内容后回到顶部再截图
- ✅ **全页面截图**: 原生支持捕获整个网页
- ✅ **URL 清洗**: 自动补全协议、过滤无效地址、跳过注释行并对 URL 去重
- ✅ **失败可追溯**: 失败的 URL 统一写入 `data/failed_urls.txt`，运行结束输出成功/失败统计
- ✅ **跨平台**: 自动探测 Windows / macOS / Linux 上的 Chrome、Edge 或 Chromium

## 环境要求

- Python 3.11+
- Playwright
- loguru
- tenacity
- pydantic

## 安装步骤

```bash
# 安装依赖
pip install -r requirements.txt

# 安装浏览器（如果本机没有 Chrome/Edge，或想使用 Playwright 自带浏览器）
playwright install chromium
```

## 使用方法

1. 在 `data/urls.txt` 中添加要截图的 URL（每行一个，支持 `#` 注释，无需手动写 `https://`）
2. 运行截图工具：

```bash
python main.py
```

也可以指定文件、输出目录和并发数：

```bash
python main.py -f data/urls.txt -o screenshots -c 8 --retries 3 --timeout 60000
```

3. 截图将保存在 `screenshots/` 目录中，失败的 URL 会写入 `data/failed_urls.txt`

### 命令行参数

| 参数 | 说明 | 默认值 |
| --- | --- | --- |
| `-f, --file` | URL 列表文件路径 | `data/urls.txt` |
| `-o, --output` | 截图输出目录 | `screenshots` |
| `-c, --concurrency` | 最大并发数 | `5` |
| `-t, --timeout` | 页面加载超时时间（毫秒） | `60000` |
| `--retries` | 失败最大尝试次数 | `3` |
| `--headed` | 显示浏览器窗口（默认无头模式） | 关闭 |
| `--version` | 显示版本号 | - |

## 配置说明

编辑 `config/settings.py` 可调整默认配置（命令行参数会覆盖其中对应项）：

- `HEADLESS`: 无头模式运行浏览器（默认: True）
- `WINDOW_WIDTH` / `WINDOW_HEIGHT`: 浏览器窗口尺寸（默认: 1920 × 1080）
- `PAGE_TIMEOUT`: 页面加载超时时间（毫秒）（默认: 60000）
- `NETWORK_IDLE_TIMEOUT`: 等待 `networkidle` 的超时时间（毫秒）（默认: 10000）
- `MAX_CONCURRENT`: 最大并发截图数（默认: 5）
- `MAX_RETRY`: 失败最大尝试次数（默认: 3）
- `RETRY_WAIT_SECONDS`: 重试间隔秒数（默认: 2.0）
- `MAX_SCROLL_STEP`: 懒加载滚动最大步数（默认: 10）
- `SCROLL_WAIT_SECONDS`: 每步滚动等待秒数（默认: 0.5）
- `URLS_FILE` / `FAILED_URLS_FILE` / `OUTPUT_DIR` / `LOG_FILE`: 默认输入、失败记录、输出与日志路径

## 项目结构

```
Web-screenshot-tool/
├── config/              # 配置文件目录
│   ├── settings.py      # 应用程序设置
│   └── browser.js       # 浏览器指纹伪装脚本
├── core/                # 核心模块
│   ├── browser.py       # 浏览器管理器
│   ├── screenshot.py    # 截图逻辑
│   ├── worker.py        # 并发任务处理器
│   └── retry.py         # 重试策略
├── utils/               # 工具函数
│   ├── file_utils.py    # 文件操作工具
│   ├── scroll.py        # 自动滚动（用于懒加载）
│   └── url_utils.py     # URL 验证和规范化
├── data/                # 数据文件目录
│   └── urls.txt         # 待截图的 URL 列表
├── tests/               # 单元测试
├── screenshots/         # 截图输出目录
├── logs/                # 日志文件目录
├── main.py              # 主程序入口
├── requirements.txt     # 运行依赖
├── requirements-dev.txt # 开发/测试依赖
└── README.md
```

## 开发与测试

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

## 运行截图

<img width="2193" height="1411" alt="运行截图" src="https://github.com/user-attachments/assets/6ffeb3a5-c460-499d-82bd-dcf9fb835355" />

## 注意事项

- 请遵守目标网站的 `robots.txt` 与服务条款，仅对你有权访问和截图的内容使用本工具。
- 反检测脚本只能降低被识别概率，频繁或大规模抓取仍可能触发目标网站的风控。

## 贡献

欢迎贡献代码！请随时提交 issue 和 pull request。
