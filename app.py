import streamlit as st
import urllib.request
import json
import os

st.title("文件总结工具")

with st.sidebar:
    st.header("参数")
    条数 = st.slider("总结成几条", min_value=1, max_value=10, value=3)
    每条字数 = st.slider("每条不超过多少字", min_value=10, max_value=60, value=25)
    模型 = st.selectbox("模型", ["deepseek-v4.1-flash", "deepseek-v4-pro"])

端点 = "https://maas.qianwenaiapi.com/compatible-mode/v1/chat/completions"
key = os.environ.get("QWEN_TOKEN_PLAN_CN_API_KEY")
if not key:
    st.error("没有找到环境变量 QWEN_TOKEN_PLAN_CN_API_KEY，请先设置它再运行")
    st.stop()

上传 = st.file_uploader("选择一个 txt 文件", type=["txt"])
if 上传 is None:
    st.info("还没有选择文件")
    st.stop()



if 上传 is not None:
    st.write("文件名：", 上传.name)
    st.write("大小：", 上传.size, "字节")
    内容 = 上传.read()
    上传.seek(0) 
    st.write(f"类型：{type(内容).__name__}")
    st.write("字节数：", len(内容))
    原始字节 = 上传.read()
    try:
        原文 = 原始字节.decode("utf-8")
        字节数 = len(原文)
        if len(原文) >= 1000:
            原文 = 原文[:1000]
            st.write(f'原文共{字节数}字,超过1000字限制,只取前一千字')
        st.write(f"原文：{type(原文).__name__}") 
    except UnicodeDecodeError:
        st.error("这个文件不是 UTF-8 编码，请用 VS Code 另存为 UTF-8 再上传")
        st.stop()

else:
    st.info("还没有选择文件")

def 构造提示词(原文, 条数, 每条字数):
    return f"""请把下面这段文字总结成 {条数} 条要点：
- 每条不超过 {每条字数} 个字
- 只输出编号和要点，不要开场白

原文：
{原文}"""

def 模型总结(提示词,超时=60):
    """把提示词发给模型，返回回答字符串。"""
    请求体 = {"model": 模型, "messages": [{"role": "user", "content": 提示词}]}
    数据 = json.dumps(请求体).encode("utf-8")
    req = urllib.request.Request(
        端点, data=数据,
        headers={"Authorization": "Bearer " + key,
                 "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=超时) as resp:
        原始 = resp.read()
    数据字典 = json.loads(原始)
    return 数据字典["choices"][0]["message"]["content"]

if st.button("开始总结"):
    if not 原文.strip():
        st.warning("文件是空的")
    else:
        with st.spinner("正在总结…"):
            try:
                结果 = 模型总结(构造提示词(原文, 条数, 每条字数))
            except Exception as e:
                st.error(f"请求失败：{type(e).__name__}")
                st.stop()
            st.success("完成")
            st.write(结果)
            st.download_button(
    label="下载总结",
    data=结果,
    file_name=f"{上传.name}-总结.txt",
    mime="text/plain",
)
