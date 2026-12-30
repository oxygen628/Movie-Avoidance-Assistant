import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="观影避雷助手", page_icon="🎬")
st.title("🎬 观影避雷助手")
st.markdown("基于 Qwen2.5-1.5B 与 LoRA 微调模型打造。")

client = OpenAI(api_key="EMPTY", base_url="http://127.0.0.1:8000/v1")

if "messages" not in st.session_state:
    st.session_state.messages = []
    st.session_state.messages.append(
        {"role": "assistant", "content": "你好！我是你的观影避雷助手。你可以问我关于电影的情节、适龄建议等问题。"})

# 渲染历史聊天记录
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 底部聊天输入框
if prompt := st.chat_input("例如：霸王别姬适合带小孩看吗？"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("思考中..."):
            try:
                api_messages = [{"role": "system",
                                 "content": "你是一个观影避雷助手。请直接回答用户的问题，语气温馨、专业，默认不剧透，尽量简短，不要输出JSON。"}]
                recent_history = st.session_state.messages[-6:]
                for msg in recent_history:
                    if msg["role"] == "assistant" and len(api_messages) == 1:
                        continue
                    api_messages.append({"role": msg["role"], "content": msg["content"]})

                # ⚠️ 加了 presence_penalty 和 frequency_penalty，专治复读机
                response = client.chat.completions.create(
                    model="default",
                    messages=api_messages,
                    temperature=0.3,
                    max_tokens=200,
                    presence_penalty=1.5,
                    frequency_penalty=1.5
                )

                answer = response.choices[0].message.content
                st.markdown(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})

            except Exception as e:
                st.error(f"连接后端模型失败：{e}，请确保后台 API 正在运行。")