import json
import os
import urllib.request

import streamlit as st

端点 = "https://maas.qianwenaiapi.com/compatible-mode/v1/chat/completions"
key = os.environ.get("QWEN_TOKEN_PLAN_CN_API_KEY")
if not key:
    st.error("没有找到环境变量 QWEN_TOKEN_PLAN_CN_API_KEY，请先设置它再运行")
    st.stop()
if '历史' not in st.session_state:
    st.session_state.历史 = []

def 问模型(内容):
    请求体 = {
        "model": "deepseek-v4.1-flash",
        "messages":  st.session_state.历史,
    }
    req = urllib.request.Request(
        端点, data=json.dumps(请求体).encode("utf-8"),
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        数据 = json.loads(resp.read())
    return 数据["choices"][0]["message"]["content"]

st.title("对话小工具")

for 消息 in st.session_state.历史:
    with st.chat_message(消息["role"]):
        st.write(消息["content"])

输入 = st.chat_input("说点什么…")
if 输入:
    st.session_state.历史.append({"role": "user", "content": 输入})
    try:
        回答 = 问模型(输入)
        st.write(回答)
    except Exception as e:
        st.error(f"请求失败：{type(e).__name__}")
        st.stop()
    st.session_state.历史.append({"role": "assistant", "content": 回答})
    st.rerun()
