"""Streamlit dashboard for the Enterprise LLM Chatbot Platform."""
import json
import os

import httpx
import streamlit as st

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8060")

st.set_page_config(page_title="Enterprise LLM Chatbot", page_icon="💬", layout="wide")

if "session_id" not in st.session_state:
    st.session_state.session_id = None
if "messages" not in st.session_state:
    st.session_state.messages = []


def fetch_providers() -> list[dict]:
    try:
        resp = httpx.get(f"{API_BASE_URL}/providers", timeout=5.0)
        resp.raise_for_status()
        return resp.json()
    except httpx.HTTPError:
        return []


with st.sidebar:
    st.title("Enterprise LLM Chatbot")
    providers = fetch_providers()
    provider_labels = {
        p["name"]: f"{p['name']} {'✅' if p['configured'] else '⚠️ not configured'}" for p in providers
    } or {"ollama": "ollama"}
    provider = st.selectbox(
        "LLM provider",
        options=list(provider_labels.keys()),
        format_func=lambda name: provider_labels[name],
    )

    if st.button("New conversation"):
        st.session_state.session_id = None
        st.session_state.messages = []
        st.rerun()

    if st.session_state.messages:
        st.download_button(
            "Export chat history (JSON)",
            data=json.dumps(st.session_state.messages, indent=2),
            file_name="chat_history.json",
            mime="application/json",
        )

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("tool_calls"):
            with st.expander("Tool calls"):
                st.json(message["tool_calls"])

query = st.chat_input("Ask about HR, IT, or Travel policy...")

if query:
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                resp = httpx.post(
                    f"{API_BASE_URL}/chat",
                    json={
                        "query": query,
                        "provider": provider,
                        "session_id": st.session_state.session_id,
                    },
                    timeout=90.0,
                )
                resp.raise_for_status()
                data = resp.json()
                st.session_state.session_id = data["session_id"]
                answer = data["answer"]
                st.markdown(answer)
                caption = f"source: {data['source']} · confidence: {data['confidence']:.2f}"
                st.caption(caption)
                if data["tool_calls"]:
                    with st.expander("Tool calls"):
                        st.json(data["tool_calls"])
                st.session_state.messages.append(
                    {"role": "assistant", "content": answer, "tool_calls": data["tool_calls"]}
                )
            except httpx.HTTPStatusError as exc:
                detail = exc.response.json().get("detail", str(exc))
                st.error(detail)
            except httpx.HTTPError as exc:
                st.error(f"Could not reach the API at {API_BASE_URL}: {exc}")
