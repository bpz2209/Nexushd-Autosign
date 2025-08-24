# NexusHD AutoCheck

NexusHD 自动签到工具，支持单次签到和循环模式自动签到。参考[原始项目](https://github.com/XinArkh/NexusHD_AutoCheck)
## 功能特性

- 🚀 自动登录 NexusHD 网站
- ✅ 自动完成每日签到
- 🔄 支持循环模式，定时自动签到
- 📸 签到后自动截图保存
- 🛡️ 支持多种浏览器驱动（PhantomJS 优先，Chrome 无头模式备选）
- ⚙️ 灵活的配置文件管理

## 环境要求

- Python 3.12+
- Chrome 浏览器（用于无头模式）
- 可选：PhantomJS（优先使用）

## 安装

### 使用 uv（推荐）

```bash
# 克隆项目
git clone <your-repo-url>
cd NexusHD_AutoCheck

# 安装依赖
uv sync
```

### 使用 pip

```bash
# 克隆项目
git clone <your-repo-url>
cd NexusHD_AutoCheck

# 安装依赖
pip install -r requirements.txt
```

## 配置

首次运行会自动生成配置文件模板 `config.json`：

```json
{
  "username": "your_username",
  "password": "your_password", 
  "base_url": "https://www.nexushd.org/",
  "interval_seconds": 3600
}
```

请编辑 `config.json` 文件，填入你的 NexusHD 账号信息：

- `username`: 你的用户名
- `password`: 你的密码
- `base_url`: NexusHD 网站地址（通常不需要修改）
- `interval_seconds`: 循环模式下的签到间隔时间（秒）

## 使用方法

### 单次签到

```bash
python main.py
```

### 循环模式自动签到

```bash
# 使用配置文件中的间隔时间
python main.py --loop

# 自定义间隔时间（单位：秒）
python main.py --loop --interval 7200
```

### 命令行参数

- `--loop`: 启用循环模式，程序会持续运行并定时签到
- `--interval <seconds>`: 设置循环间隔时间（秒），默认使用配置文件中的 `interval_seconds`

## 输出说明

- 程序会在签到后生成截图文件 `result.png`
- 控制台会显示签到状态和相关信息
- 如果当日已签到，会显示相应提示

## 注意事项

1. **浏览器驱动**: 程序会优先使用 PhantomJS，如果未安装则使用 Chrome 无头模式
2. **网络环境**: 确保网络连接稳定，能够访问 NexusHD 网站
3. **账号安全**: 请妥善保管配置文件，避免泄露账号信息
4. **签到频率**: 建议设置合理的签到间隔，避免过于频繁的请求

## 故障排除

### 常见问题

1. **登录失败**
   - 检查用户名和密码是否正确
   - 确认网站地址是否有变更
   - 检查网络连接

2. **浏览器驱动问题**
   - 确保已安装 Chrome 浏览器
   - 或安装 PhantomJS 以获得更好的性能

3. **签到失败**
   - 检查网站页面结构是否有变更
   - 查看生成的截图 `result.png` 了解具体情况

### 日志输出

程序会输出详细的执行日志，包括：
- 登录状态
- 签到结果
- 错误信息
- 截图保存位置

## 项目结构

```
NexusHD_AutoCheck/
├── main.py              # 主程序文件
├── config.json          # 配置文件
├── pyproject.toml       # 项目配置
├── requirements.txt     # Python 依赖
├── uv.lock             # uv 锁定文件
├── result.png          # 签到截图（运行后生成）
└── README.md           # 说明文档
```

## 开发

项目使用现代 Python 工具链：
- **包管理**: uv
- **Web 自动化**: Selenium
- **HTTP 请求**: requests
- **Python 版本**: 3.12+

## 许可证

本项目仅供学习交流使用，请遵守相关网站的服务条款。

## 贡献

欢迎提交 Issue 和 Pull Request 来改进项目！