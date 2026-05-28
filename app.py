import streamlit as st
import requests
import time

# 1. Page Configuration
st.set_page_config(page_title="Dual-Backend Benchmarking UI", page_icon="📊", layout="wide")
st.title("📊 Dual-Backend Chatbot Benchmarking")
st.caption("Interact with and benchmark both backends independently or reset them simultaneously.")

# 2. Sidebar Controls
st.sidebar.header("Global Controls")
if st.sidebar.button("🧹 Clear All Chat Histories", use_container_width=True, key="clear_all_histories_btn"):
    st.session_state.rule_messages = []
    st.session_state.llm_messages = []
    st.session_state.rule_metrics = None
    st.session_state.llm_metrics = None
    st.rerun()

# 3. Initialize Session States
if "rule_messages" not in st.session_state:
    st.session_state.rule_messages = []
if "llm_messages" not in st.session_state:
    st.session_state.llm_messages = []
if "rule_metrics" not in st.session_state:
    st.session_state.rule_metrics = None
if "llm_metrics" not in st.session_state:
    st.session_state.llm_metrics = None

# 4. API Configurations
RULE_URL = "http://localhost:8001/chat"
LLM_URL = "http://localhost:8002/chat"

# 5. UI Layout Structure
col1, col2 = st.columns(2)

# =====================================================================
# LEFT COLUMN: Rule-Based Backend (Port 8001)
# =====================================================================
with col1:
    st.header("📜 Rule-Based System")
    st.subheader("Port 8001", divider="blue")
    
    # Render Rule Performance Metrics
    if st.session_state.rule_metrics:
        st.metric(label="Rule System Latency", value=f"{st.session_state.rule_metrics:.3f} s")
    else:
        st.metric(label="Rule System Latency", value="0.000 s")

    # Scrollable container for chat history
    rule_chat_container = st.container(height=400)
    with rule_chat_container:
        for msg in st.session_state.rule_messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                # Re-render rule match debug details if they exist in history
                if "rule_debug" in msg and msg["rule_debug"]:
                    with st.expander("🔍 View Matching Details", expanded=False):
                        st.json(msg["rule_debug"])

    # Dedicated Rule Input
    if rule_input := st.chat_input("Ask the Rule Engine...", key="rule_input_field"):
        st.session_state.rule_messages.append({"role": "user", "content": rule_input})
        with rule_chat_container:
            with st.chat_message("user"):
                st.markdown(rule_input)
            
            with st.chat_message("assistant"):
                placeholder = st.empty()
                placeholder.markdown("*Processing matching rules...*")
                
                start_time = time.perf_counter()
                try:
                    res = requests.post(RULE_URL, json={"message": rule_input}, timeout=10)
                    end_time = time.perf_counter()
                    
                    if res.status_code == 200:
                        data = res.json()
                        answer = data.get("answer", "No reply key returned")
                        
                        # Extract matching metadata from the rule engine
                        debug_data = data.get("debug", {})
                        rule_debug = {
                            "matched_rule": debug_data.get("matched_rule"),
                            "matched_keywords": debug_data.get("matched_keywords"),
                            "routing_steps": debug_data.get("steps", [])
                        }
                        
                        # 1. Output the clean answer text
                        placeholder.markdown(answer)
                        
                        # 2. Output the rule metadata dropdown below the text
                        with st.expander("🔍 View Matching Details", expanded=False):
                            st.json(rule_debug)
                        
                        # Save text response and its debug metadata to state history
                        st.session_state.rule_messages.append({
                            "role": "assistant", 
                            "content": answer,
                            "rule_debug": rule_debug
                        })
                        st.session_state.rule_metrics = end_time - start_time
                    else:
                        placeholder.markdown(f"❌ Error {res.status_code}")
                except requests.exceptions.ConnectionError:
                    placeholder.markdown("❌ Connection Error (Port 8001 down)")
        st.rerun()

# =====================================================================
# RIGHT COLUMN: LLM-Based System (Port 8002)
# =====================================================================
with col2:
    st.header("🧠 LLM-Based System")
    st.subheader("Port 8002", divider="violet")
    
    # Toggle search functionality in the UI
    use_search = st.checkbox("🔍 Enable Web Search Integration", value=True, key="llm_search_toggle")
    
    # Render LLM Performance Metrics
    if st.session_state.llm_metrics:
        st.metric(label="LLM System Latency", value=f"{st.session_state.llm_metrics:.3f} s")
    else:
        st.metric(label="LLM System Latency", value="0.000 s")

    # Scrollable container for LLM chat history
    llm_chat_container = st.container(height=400)
    with llm_chat_container:
        for msg in st.session_state.llm_messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                # Re-render sources if they exist in historical items
                if "sources" in msg and msg["sources"]:
                    with st.expander("📚 View Cited Sources", expanded=False):
                        for idx, src in enumerate(msg["sources"], 1):
                            st.markdown(f"**[{idx}] {src.get('title', 'Source')}**")
                            st.markdown(f"🔗 [Link]({src.get('url', '#')})")
                            st.caption(f"_{src.get('content', '')[:200]}..._")

    # Dedicated LLM Input
    if llm_input := st.chat_input("Ask the LLM...", key="llm_input_field"):
        st.session_state.llm_messages.append({"role": "user", "content": llm_input})
        with llm_chat_container:
            with st.chat_message("user"):
                st.markdown(llm_input)
            
            with st.chat_message("assistant"):
                placeholder = st.empty()
                placeholder.markdown("*Thinking and searching...*")
                
                start_time = time.perf_counter()
                try:
                    payload = {"message": llm_input, "use_web_search": use_search}
                    res = requests.post(LLM_URL, json=payload, timeout=30)
                    end_time = time.perf_counter()
                    
                    if res.status_code == 200:
                        data = res.json()
                        answer = data.get("answer", "")
                        sources = data.get("debug", {}).get("sources", [])
                        
                        # Render cleaned response text
                        placeholder.markdown(answer)
                        
                        # Render expanding drawer for source arrays
                        if sources:
                            with st.expander("📚 View Cited Sources", expanded=False):
                                for idx, src in enumerate(sources, 1):
                                    st.markdown(f"**[{idx}] {src.get('title', 'Source')}**")
                                    st.markdown(f"🔗 [Link]({src.get('url', '#')})")
                                    st.caption(f"_{src.get('content', '')[:200]}..._")
                        
                        # Save both text content and source metadata to trace history
                        st.session_state.llm_messages.append({
                            "role": "assistant", 
                            "content": answer,
                            "sources": sources
                        })
                        st.session_state.llm_metrics = end_time - start_time
                    else:
                        placeholder.markdown(f"❌ Error {res.status_code}: {res.text}")
                except requests.exceptions.ConnectionError:
                    placeholder.markdown("❌ Connection Error (Port 8002 down)")
        st.rerun()
