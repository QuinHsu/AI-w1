"""Day13 判题器 —— 自动验 4 项，不用每次贴代码给 Agent。

用法（在 作业\\Day13 目录下）：
    ..\\Day8\\.venv\\Scripts\\python.exe 判题.py 答案.py

输出：每项 ✅/❌ + 总分 0-4。
前提：环境变量 QWEN_TOKEN_PLAN_CN_API_KEY 已在当前窗口可用。
"""
import os
import sys

from streamlit.testing.v1 import AppTest

目标 = sys.argv[1] if len(sys.argv) > 1 else "答案.py"
if not os.path.exists(目标):
    print(f"❌ 找不到文件: {目标}")
    sys.exit(2)

if not os.environ.get("QWEN_TOKEN_PLAN_CN_API_KEY"):
    print("⚠️  当前窗口没有 QWEN_TOKEN_PLAN_CN_API_KEY，真实调用会失败（第 2、4 项可能查不出真实问题）")

结果 = []


def 记(名, 通过, 说明=""):
    结果.append((名, 通过, 说明))
    print(f"  {'✅' if 通过 else '❌'} {名}" + (f" —— {说明}" if 说明 else ""))


def 新实例():
    at = AppTest.from_file(目标, default_timeout=180)
    at.run()
    return at


print("=" * 46)
print(f"  判题对象: {目标}")
print("=" * 46)

# ---------- 场景 A：正常两轮 ----------
try:
    at = 新实例()
    if at.exception:
        记("0 能启动", False, f"启动即报错: {str(at.exception[0].value)[:60]}")
        raise SystemExit
    记("0 能启动", True)

    if not at.chat_input:
        记("1 有输入框", False, "找不到 st.chat_input")
        raise SystemExit
    记("1 有输入框", True)

    # 第 1 轮
    at.chat_input[0].set_value("请记住数字 42").run()
    第1轮气泡 = len(at.chat_message)
    记("2 当轮显示", 第1轮气泡 >= 2, f"发一句后有 {第1轮气泡} 个气泡（应 ≥2）")

    # 第 2 轮
    at.chat_input[0].set_value("我刚才让你记住的数字是几？").run()
    第2轮气泡 = len(at.chat_message)
    记("3 历史保留", 第2轮气泡 == 4, f"两轮后共 {第2轮气泡} 个气泡（应正好 4 = 2 轮 × 2 条；多出说明重复 append）")

    回答 = [str(m.markdown[0].value) for m in at.chat_message if m.name == "assistant"]
    最后答 = 回答[-1] if 回答 else ""
    记("4 多轮上下文", "42" in 最后答, f"第 2 问的回答: {最后答[:40]!r}")

    if at.exception:
        记("5 无异常", False, str(at.exception[0].value)[:60])
except SystemExit:
    pass
except Exception as e:
    记("A 场景异常", False, f"{type(e).__name__}: {str(e)[:60]}")

# ---------- 场景 B：坏 Key ----------
try:
    旧 = os.environ.get("QWEN_TOKEN_PLAN_CN_API_KEY")
    os.environ["QWEN_TOKEN_PLAN_CN_API_KEY"] = "sk-wrong-key-test"
    at2 = 新实例()
    at2.chat_input[0].set_value("测试").run()
    崩了 = bool(at2.exception)
    有提示 = bool(at2.error)
    记("6 坏Key不崩", (not 崩了) and 有提示,
      f"异常={[str(e.value)[:30] for e in at2.exception]} 提示={[e.value for e in at2.error]}")
    if 旧:
        os.environ["QWEN_TOKEN_PLAN_CN_API_KEY"] = 旧
except Exception as e:
    记("B 场景异常", False, f"{type(e).__name__}: {str(e)[:60]}")

print("-" * 46)
总 = sum(1 for _, ok, _ in 结果 if ok)
print(f"  得分: {总}/{len(结果)}")
if 总 == len(结果):
    print("  🎉 全过")
else:
    print("  ⚠️ 未过项见上面 ❌")
print("=" * 46)