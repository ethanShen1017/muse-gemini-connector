# muse-gemini-connector

一个极简的 Gemini API 命令行客户端，零第三方依赖（仅 Python 3 标准库），适合让 AI Agent 或脚本直接调用 Gemini 模型干活。

## 功能

- `models`：列出当前 API Key 能访问的模型。
- `ask`：发送文本提示词并打印回复，支持通过参数或 stdin 传入长提示词。
- 默认模型 `gemini-4-carbon`，可用 `--model` 切换任意模型。
- 鉴权走官方推荐的 `x-goog-api-key` 请求头，密钥只从环境变量读取。

## 架构

单文件 `gemini.py`，直接调用 REST 接口 `https://generativelanguage.googleapis.com/v1beta`：

- 列模型：`GET /v1beta/models`
- 生成文本：`POST /v1beta/models/{model}:generateContent`

请求禁用重定向跟随，避免密钥被带到非预期地址；HTTP 错误会打印状态码和响应体前 2000 字符便于排查。

## 安装与使用

要求 Python 3.9+，无需安装任何包。

```bash
export GEMINI_API_KEY="你的密钥"
python3 gemini.py models
python3 gemini.py ask "用一句话介绍你自己"
echo "长提示词……" | python3 gemini.py ask --model gemini-4-neon
```

## 获取 API Key

到 Google AI Studio（aistudio.google.com/apikey）创建 API Key。不要把密钥写进代码、提交到仓库或发在聊天里；泄露后立即在 AI Studio 删除并重新生成。

## 模型选择策略

实践中采用「只用 Gemini 4 系列、按任务难度切换」的策略：

- 小任务（改写、摘要、分类）：用较轻的 Gemini 4 变体，如 `gemini-4-neon`、`gemini-4-helium`，省额度、响应快。
- 难任务（复杂推理、长文写作、代码审查）：用旗舰 `gemini-4-carbon`。
- 切换前先跑 `models` 确认你的 Key 能访问该变体；部分旧变体可能已对新用户关闭，接口报错会给出推荐替代模型。

## 配置

| 环境变量 | 说明 |
| --- | --- |
| `GEMINI_API_KEY` | 必填，Gemini API 密钥 |

每次调用都是独立请求，不保留对话记忆，需要上下文时请把上下文拼进提示词。

## 安全说明

- 密钥只从环境变量读取，不落盘、不进日志。
- 调用会消耗你的 Gemini 额度，视模型与计费设置可能产生费用；批量调用前请评估成本，避免无界循环。
- 本工具只发送你提供的提示词文本，不附带本地文件。

## 许可证

MIT，见 [LICENSE](LICENSE)。
