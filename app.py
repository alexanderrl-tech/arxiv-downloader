from llm import bot_reply, bot_summary
from ingest import search_arxiv, db_sync
from config import PAPERS_DIR
import streamlit as st
import os
import base64
from retrieval import load_vector_db
from db import init_db

st.set_page_config(page_title="AI Research Agent", layout="wide")
st.title("🔬 Project A: Research Agent")
init_db()

# --- 5. CHAT INTERFACE ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# User Input
col1, col2 = st.columns([1, 1])

with col1:
    st.header("💬 Research Chat")
    
    # Create a container for the chat history so it doesn't push the input down
    chat_container = st.container()

    with chat_container:
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

    # User Input at the bottom of Column 1
    if user_query := st.chat_input("Ask about your research papers..."):
        st.session_state.messages.append({"role": "user", "content": user_query})
        with chat_container:
            with st.chat_message("user"):
                st.markdown(user_query)

            with st.chat_message("assistant"):
                reasoning, final_answer, sources = bot_reply(user_query)
                
                if reasoning:
                    with st.expander("💭 View Reasoning / Chain of Thought"):
                        st.info(reasoning)
                
                st.markdown(final_answer)
                if sources:
                    st.caption("**Sources used:** " + ", ".join(sources))
                    
                # Save assistant response to session state
                st.session_state.messages.append({"role": "assistant", "content": final_answer})

# --- COLUMN 2: DOCUMENT PREVIEW ---
with col2:
    st.header("📄 Document Viewer")
        
    all_pdfs = [f for f in os.listdir(PAPERS_DIR) if f.endswith(".pdf")]
    
    selected_pdf = st.selectbox("Select a paper to view", ["Choose a file..."] + all_pdfs)
    
    st.divider() # This acts as a visual break under the selector
    
    if selected_pdf != "Choose a file...":
        pdf_full_path = os.path.join(PAPERS_DIR, selected_pdf)
        with open(pdf_full_path, "rb") as f:
            base64_pdf = base64.b64encode(f.read()).decode('utf-8')
            # Using an iframe for better scaling in the column
            pdf_display = f'<iframe src="data:application/pdf;base64,{base64_pdf}" width="100%" height="100%" type="application/pdf"></iframe>'
            st.markdown(pdf_display, unsafe_allow_html=True)
    else:
        st.info("Select a PDF from the dropdown to preview it here.")

with st.sidebar:
    st.header("🌐 Auto-Gather Papers")
    search_query = st.text_input("Search ArXiv (e.g., 'LoRA fine-tuning')")
    if st.button("Search & Download"):
        with st.spinner("Searching ArXiv..."):
            result = search_arxiv(search_query)
            if result:
                st.success(f"Downloaded: {result}")
                st.info("Now click 'Sync Library' below to update the brain.")
            else:
                st.warning("No papers found.")
                
    if st.button("🔄 Sync Library"):
        with st.spinner("Re-indexing your research library..."):
            result = db_sync(load_vector_db())
            if result == 0:
                st.success("No Paper Synced")
            else:
                st.success(f"New Paper Synced: {result}")

    if st.button("📊 Analyze Library Trends"):
        if not all_pdfs:
            st.error("No papers found in the library!")
        else:
            with st.spinner("Analyzing all papers for common themes..."):
                summary = bot_summary()
                # 3. Display in a nice popup
                st.write("### 📈 Library-Wide Intelligence")
                st.markdown(summary.content)
