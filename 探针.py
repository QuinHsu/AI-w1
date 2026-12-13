import json
import os
import urllib.request

端点 = "https://maas.qianwenaiapi.com/compatible-mode/v1/chat/completions"
key = os.environ["QWEN_TOKEN_PLAN_CN_API_KEY"]

请求体 = {
    "model": "deepseek-v4.1-flash",
    "messages": [{"role": "user", "content": "用两句话解释什么是流式输出"}],
    "stream": True,                      # ← 唯一的改动
}
req = urllib.request.Request(
    端点, data=json.dumps(请求体).encode("utf-8"),
    headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
    method="POST",
)

with urllib.request.urlopen(req, timeout=60) as resp:
    print("状态:", resp.status, "| 类型:", resp.headers.get("Content-Type"))
    for 原始行 in resp:
            行 = 原始行.decode("utf-8").strip()      # ← 字节转字符串，并去掉换行
            if not 行:
                continue                              # ← 空行跳过
            if not 行.startswith("data:"):
                continue                              # ← 非数据行跳过
            内容 = 行[5:].strip()                     # ← 去掉 "data:" 5 个字符
            if 内容 == "[DONE]":
                break                                 # ← 结束
            块 = json.loads(内容)
            if not 块.get("choices"):
                continue                              # ← 陷阱：有的块 choices 为空
            增量 = 块["choices"][0]["delta"]
            print(增量.get("content", ""), end="", flush=True)   # ← 边到边打印