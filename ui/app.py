"""Streamlit chat UI. Run: streamlit run ui/app.py"""
import streamlit as st

from api_client import query

st.set_page_config(page_title="ML Course Assistant", page_icon="🤖")
st.title("🤖 ML Course Assistant")
st.caption("Ask anything about the course books — Arabic or English. Answers come only from the books, with sources.")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources"):
            with st.expander("Sources"):
                for s in msg["sources"]:
                    st.markdown(
                        f"- **{s['book']}**, pp. {s['page_start']}–{s['page_end']} "
                        f"— {s['section']} (similarity {s['similarity']})"
                    )

if prompt := st.chat_input("اسأل سؤال عن الكورس… / Ask a question…"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
            try:
                result = query(prompt)
                answer, sources = result["answer"], result["sources"]
            except Exception as e:
                answer, sources = f"Backend error: {e}", []
        st.markdown(answer)
        if sources:
            with st.expander("Sources"):
                for s in sources:
                    st.markdown(
                        f"- **{s['book']}**, pp. {s['page_start']}–{s['page_end']} "
                        f"— {s['section']} (similarity {s['similarity']})"
                    )
    st.session_state.messages.append({"role": "assistant", "content": answer, "sources": sources})