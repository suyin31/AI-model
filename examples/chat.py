"""和本地 Ollama 模型对话，只用 Python 标准库，不需要安装依赖。

    python3 examples/chat.py "用一句话介绍一下你自己"   # 问一个问题
    python3 examples/chat.py                          # 多轮对话
"""

import argparse
import json
import sys
import urllib.error
import urllib.request


def stream_chat(host, model, messages, think):
    """把对话发给 Ollama，边生成边打印回答，返回完整回答。思考过程打印到 stderr。"""
    request = urllib.request.Request(
        f"{host}/api/chat",
        data=json.dumps({"model": model, "messages": messages, "think": think}).encode(),
        headers={"Content-Type": "application/json"},
    )
    reply = ""
    thinking = False
    with urllib.request.urlopen(request) as response:
        for line in response:
            chunk = json.loads(line)
            if "error" in chunk:
                raise RuntimeError(chunk["error"])
            message = chunk["message"]
            if message.get("thinking"):
                thinking = True
                print(message["thinking"], end="", flush=True, file=sys.stderr)
            if message.get("content"):
                if thinking:
                    print("\n", file=sys.stderr)
                    thinking = False
                print(message["content"], end="", flush=True)
                reply += message["content"]
    print()
    return reply


def main():
    parser = argparse.ArgumentParser(description="和本地 Ollama 模型对话。不带问题时进入多轮对话。")
    parser.add_argument("prompt", nargs="*", help="要问的问题，省略则进入多轮对话")
    parser.add_argument("--model", default="qwen3.5:4b", help="模型名（默认 %(default)s）")
    parser.add_argument("--host", default="http://127.0.0.1:11434", help="Ollama 服务地址（默认 %(default)s）")
    parser.add_argument("--think", action="store_true", help="开启思考模式：回答更仔细，但在 CPU 上会慢很多")
    args = parser.parse_args()

    try:
        if args.prompt:
            messages = [{"role": "user", "content": " ".join(args.prompt)}]
            stream_chat(args.host, args.model, messages, args.think)
            return

        print(f"模型：{args.model}。输入问题开始对话，直接回车退出。")
        messages = []
        while True:
            question = input("\n你：").strip()
            if not question:
                return
            messages.append({"role": "user", "content": question})
            print("模型：", end="", flush=True)
            reply = stream_chat(args.host, args.model, messages, args.think)
            messages.append({"role": "assistant", "content": reply})
    except (EOFError, KeyboardInterrupt):
        print()
    except urllib.error.HTTPError as error:
        sys.exit(f"Ollama 返回错误：{json.load(error)['error']}")
    except urllib.error.URLError as error:
        sys.exit(f"无法连接 Ollama（{args.host}）：{error.reason}。请确认服务已启动：ollama serve")
    except RuntimeError as error:
        sys.exit(f"Ollama 返回错误：{error}")


if __name__ == "__main__":
    main()
