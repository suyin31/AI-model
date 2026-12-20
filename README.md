# AI-model

在云端环境里本地部署大模型。环境预装了 [Ollama](https://ollama.com) v0.40.25 和模型 `qwen3.5:4b`（约 3.3 GB，支持中文和图片），用 CPU 运行。每次启动 agent 时，模型服务会自动运行在 `http://127.0.0.1:11434`。

## 用 Python 调用

[`examples/chat.py`](examples/chat.py) 只用 Python 标准库，不需要安装依赖。

```bash
# 问一个问题
python3 examples/chat.py "用一句话介绍一下你自己"

# 多轮对话，直接回车退出
python3 examples/chat.py

# 开启思考模式：回答更仔细，但在 CPU 上慢很多（这个例子约 2.5 分钟）。思考过程输出到 stderr
python3 examples/chat.py --think "9.11 和 9.9 哪个大？"

# 换一个模型，需要先下载
ollama pull qwen3.5:2b
python3 examples/chat.py --model qwen3.5:2b "你好"
```

在 4 核 CPU 上，`qwen3.5:4b` 每秒大约生成 8 个 token。模型空闲 5 分钟后会自动卸载，下次调用要多等几秒重新加载。

## 其他调用方式

- 命令行对话：`ollama run qwen3.5:4b --think=false`
- OpenAI 兼容接口：`base_url` 填 `http://127.0.0.1:11434/v1`，`api_key` 填任意非空值（例如 `ollama`），OpenAI 官方 SDK 可以直接调用。
- 查看已下载的模型：`ollama list`
