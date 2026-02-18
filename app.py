import streamlit as st
import requests

API_URL = "http://localhost:8001"

st.set_page_config(page_title="SmartQ&A", page_icon="🧠", layout="wide")

# --- Header ---
st.title("🧠 SmartQ&A")
st.caption("AI-Powered Document Q&A — Upload a PDF or TXT and ask questions about it.")

# --- Session State ---
if "document" not in st.session_state:
    st.session_state.document = None
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- Layout ---
left, right = st.columns([1, 2], gap="large")

# === Left Panel: Upload ===
with left:
    st.subheader("📄 Upload Document")

    uploaded_file = st.file_uploader(
        "Drop a PDF or TXT file",
        type=["pdf", "txt"],
        help="Max 10MB. Text will be chunked and embedded for Q&A.",
    )

    if uploaded_file and st.button("🚀 Process Document", use_container_width=True):
        with st.spinner("Parsing, chunking & embedding..."):
            try:
                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                resp = requests.post(f"{API_URL}/upload", files=files, timeout=300)
                resp.raise_for_status()
                data = resp.json()
                st.session_state.document = data
                st.session_state.messages = []
                st.success(f"Ready! {data['total_chunks']} chunks extracted.")
            except requests.exceptions.ConnectionError:
                st.error("Cannot connect to the API. Is the FastAPI server running?")
            except requests.exceptions.HTTPError as e:
                st.error(f"Upload failed: {e.response.text}")
            except requests.exceptions.ReadTimeout:
                st.error("Upload timed out. Try a smaller file.")

    # Show document info
    if st.session_state.document:
        doc = st.session_state.document
        st.divider()
        st.markdown(f"**Document:** {doc['name']}")
        st.markdown(f"**Chunks:** {doc['total_chunks']}")
        st.markdown(f"**Preview:** {doc['preview'][:150]}...")

        if st.button("🗑️ Clear Document", use_container_width=True):
            st.session_state.document = None
            st.session_state.messages = []
            st.rerun()

# === Right Panel: Chat ===
with right:
    st.subheader("💬 Ask Questions")

    if not st.session_state.document:
        st.info("Upload a document to start asking questions.")
    else:
        # Display chat history
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                if msg.get("sources"):
                    with st.expander("📚 Sources"):
                        for s in msg["sources"]:
                            st.markdown(f"- (similarity: {s['similarity']}) {s['content']}...")

        # Suggested questions (show only if no messages yet)
        if not st.session_state.messages:
            st.markdown("**Try asking:**")
            suggestions = [
                "What is this document about?",
                "Summarize the key points.",
                "What are the main conclusions?",
            ]
            cols = st.columns(len(suggestions))
            for i, suggestion in enumerate(suggestions):
                if cols[i].button(suggestion, key=f"sug_{i}", use_container_width=True):
                    st.session_state.pending_question = suggestion
                    st.rerun()

        # Chat input
        question = st.chat_input("Ask a question about your document...")

        # Check for pending question from suggestion buttons
        if "pending_question" in st.session_state:
            question = st.session_state.pending_question
            del st.session_state.pending_question

        if question:
            # Add user message
            st.session_state.messages.append({"role": "user", "content": question})
            with st.chat_message("user"):
                st.markdown(question)

            # Get AI answer
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    try:
                        resp = requests.post(
                            f"{API_URL}/ask",
                            json={
                                "question": question,
                                "document_id": st.session_state.document["document_id"],
                            },
                            timeout=60,
                        )
                        resp.raise_for_status()
                        data = resp.json()

                        st.markdown(data["answer"])
                        with st.expander("📚 Sources"):
                            for s in data["sources"]:
                                st.markdown(f"- (similarity: {s['similarity']}) {s['content']}...")

                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": data["answer"],
                            "sources": data["sources"],
                        })
                    except requests.exceptions.ConnectionError:
                        st.error("Cannot connect to the API. Is the FastAPI server running?")
                    except requests.exceptions.HTTPError as e:
                        st.error(f"Error: {e.response.text}")
