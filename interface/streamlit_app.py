import streamlit as st
import requests
import pandas as pd
import time
from datetime import datetime

BACKEND_URL = "http://localhost:5000/api/customer/chat"


st.set_page_config(
    page_title="AI Sales Chatbot",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded"
)


def init_state():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "conversation_id" not in st.session_state:
        st.session_state.conversation_id = None
    if "ml_insights" not in st.session_state:
        st.session_state.ml_insights = []
    if "current_page" not in st.session_state:
        st.session_state.current_page = "Chat"
    if "conversation_ended" not in st.session_state:
        st.session_state.conversation_ended = False
    if "conversation_history" not in st.session_state:
        st.session_state.conversation_history = []


def load_css():
    st.markdown("""
    <style>
    /* Main container */
    .main {
        background-color: #f0f0f0;
    }
    
    /* WhatsApp style chat container */
    .chat-container {
        background-color: ;
        background-image: url('https://web.whatsapp.com/img/bg-chat-tile-light_686b98c9fdffef3f63127759e2057750.png');
        padding: 20px;
        border-radius: 10px;
        height: 75vh;
        overflow-y: auto;
        margin-bottom: 20px;
    }
    
    /* User message bubble */
    .user-message {
        background-color: ;
        padding: 8px 12px;
        border-radius: 7.5px;
        margin: 5px 0;
        max-width: 70%;
        margin-left: auto;
        position: relative;
        box-shadow: 0 1px 0.5px rgba(0,0,0,0.13);
    }
    
    /* Bot message bubble */
    .bot-message {
        background-color: ;
        padding: 8px 12px;
        border-radius: 7.5px;
        margin: 5px 0;
        max-width: 70%;
        margin-right: auto;
        position: relative;
        box-shadow: 0 1px 0.5px rgba(0,0,0,0.13);
    }
    
    /* Message time */
    .message-time {
        font-size: 0.7em;
        color: #667781;
        text-align: right;
        margin-top: 2px;
    }
    
    /* Sidebar styling */
    .sidebar .sidebar-content {
        background-color: #f8f9fa;
    }
    
    /* Navigation buttons */
    .nav-btn {
        width: 100%;
        margin: 5px 0;
        padding: 10px;
        border: none;
        border-radius: 5px;
        background-color: #25d366;
        color: white;
        font-weight: bold;
    }
    
    .nav-btn:hover {
        background-color: #128c7e;
    }
    
    /* End conversation button */
    .end-btn {
        background-color: #ff4444;
        color: white;
        border: none;
        padding: 10px;
        border-radius: 5px;
        width: 100%;
        font-weight: bold;
    }
    
    .end-btn:hover {
        background-color: #cc0000;
    }
    
    /* Analysis cards */
    .analysis-card {
        background: white;
        padding: 15px;
        border-radius: 10px;
        margin: 10px 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        border-left: 4px solid #25d366;
    }
    </style>
    """, unsafe_allow_html=True)


def sidebar_navigation():
    with st.sidebar:
        st.image("https://cdn-icons-png.flaticon.com/512/2202/2202112.png", width=80)
        st.title("Sales AI Assistant")
        st.markdown("---")
        
       
        page = st.radio(
            "Navigate to:",
            ["💬 Live Chat", "📊 ML Analysis", "📈 Conversation History"],
            key="nav_radio"
        )
        
        
        st.session_state.current_page = page.split(" ")[1] + " " + page.split(" ")[2] if " " in page else page[1:]
        
        st.markdown("---")
        
        
        if st.session_state.conversation_id:
            st.subheader("Current Conversation")
            st.info(f"**ID:** {st.session_state.conversation_id}")
            st.metric("Messages", len(st.session_state.messages))
            
            if st.session_state.ml_insights:
                latest = st.session_state.ml_insights[-1]
                st.metric("Genuineness Score", f"{latest.get('genuineness_score', 0)}/100")
        
        
        if st.session_state.messages and not st.session_state.conversation_ended:
            if st.button("🔚 End Conversation", use_container_width=True, type="primary"):
                end_conversation()
        
        
        if st.session_state.conversation_ended or not st.session_state.messages:
            if st.button("🔄 Start New Conversation", use_container_width=True):
                start_new_conversation()
        
        st.markdown("---")
        st.caption("Powered by ML Models • Real-time Analysis")


def end_conversation():
    """End current conversation and save to history"""
    if st.session_state.messages:
        conversation_data = {
            "id": st.session_state.conversation_id or f"conv_{int(time.time())}",
            "timestamp": datetime.now().isoformat(),
            "message_count": len(st.session_state.messages),
            "ml_insights": st.session_state.ml_insights.copy(),
            "messages": st.session_state.messages.copy()
        }
        st.session_state.conversation_history.append(conversation_data)
        
        # Reset current conversation
        st.session_state.messages = []
        st.session_state.ml_insights = []
        st.session_state.conversation_id = None
        st.session_state.conversation_ended = True
        
        st.success("✅ Conversation ended and saved to history!")

def start_new_conversation():
    """Start a new conversation"""
    st.session_state.conversation_ended = False
    st.session_state.messages = []
    st.session_state.ml_insights = []
    st.session_state.conversation_id = None
    st.rerun()


def chat_page():
    st.header("💬 AI Sales Chatbot")
    st.caption("Real-time customer engagement with ML-powered insights")
    
    
    st.markdown('<div class="chat-container" id="chat-container">', unsafe_allow_html=True)
    
    
    for i, msg in enumerate(st.session_state.messages):
        sender, text, timestamp = msg if len(msg) == 3 else (msg[0], msg[1], datetime.now().strftime("%H:%M"))
        
        if sender == "user":
            st.markdown(f'''
            <div class="user-message">
                <div>{text}</div>
                <div class="message-time">{timestamp}</div>
            </div>
            ''', unsafe_allow_html=True)
        else:
            st.markdown(f'''
            <div class="bot-message">
                <div>{text}</div>
                <div class="message-time">{timestamp}</div>
            </div>
            ''', unsafe_allow_html=True)
            
            
            if i > 0 and i-1 < len(st.session_state.ml_insights):
                insight = st.session_state.ml_insights[i-1]
                with st.expander("🔍 **AI Analysis**", expanded=False):
                    display_ml_insight(insight)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    
    st.markdown("""
    <script>
        var container = document.getElementById('chat-container');
        if (container) {
            container.scrollTop = container.scrollHeight;
        }
    </script>
    """, unsafe_allow_html=True)
    
   
    if not st.session_state.conversation_ended:
        with st.form("chat_form", clear_on_submit=True):
            col1, col2 = st.columns([4, 1])
            with col1:
                user_input = st.text_input(
                    "Type your message...",
                    placeholder="Type your message here...",
                    label_visibility="collapsed"
                )
            with col2:
                submitted = st.form_submit_button("🚀 Send")
            
            if submitted and user_input.strip():
                process_user_message(user_input.strip())


def ml_analysis_page():
    st.header("📊 ML Analysis Dashboard")
    st.caption("Comprehensive analysis of customer interactions using trained ML models")
    
    if not st.session_state.ml_insights:
        st.info("💡 Start a conversation to see ML analysis insights!")
        return
    
    
    st.subheader("🎯 Current Conversation Analysis")
    
   
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_genuineness = sum(insight.get('genuineness_score', 0) for insight in st.session_state.ml_insights) / len(st.session_state.ml_insights)
        st.metric("Avg Genuineness Score", f"{avg_genuineness:.1f}/100")
    
    with col2:
        current_stage = st.session_state.ml_insights[-1].get('stage', 1) if st.session_state.ml_insights else 1
        st.metric("Current Stage", f"Stage {current_stage}")
    
    with col3:
        stage_progress = ((current_stage - 1) / 3) * 100
        st.metric("Stage Progress", f"{stage_progress:.1f}%")
    
    with col4:
        total_insights = len(st.session_state.ml_insights)
        st.metric("Messages Analyzed", total_insights)
    
    
    st.subheader("📝 Message-by-Message Analysis")
    
    for i, (insight, msg) in enumerate(zip(st.session_state.ml_insights, st.session_state.messages[::2])):
        with st.expander(f"Message {i+1}: {msg[1][:50]}...", expanded=i==len(st.session_state.ml_insights)-1):
            display_detailed_analysis(insight, i+1)


def display_ml_insight(insight):
    """Display ML insight in chat"""
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Stage", f"Stage {insight.get('stage', 0)}")
    
    with col2:
        st.metric("Intent", insight.get('intent', 'unknown').title())
    
    with col3:
        score = insight.get('genuineness_score', 50)
        st.metric("Genuineness", f"{score}/100")
        st.progress(score/100)
    
    with col4:
        conf = insight.get('confidence_scores', {})
        stage_conf = conf.get('stage_confidence', 0) * 100
        st.metric("Confidence", f"{stage_conf:.1f}%")
    
   
    st.write("**🎯 Sales Insights:**")
    for sales_insight in insight.get('sales_insights', []):
        st.write(f"• {sales_insight}")

def display_detailed_analysis(insight, message_num):
    """Display detailed analysis on ML analysis page"""
    
    
    st.subheader(f"🧮 Genuineness Analysis - Message #{message_num}")
    score = insight.get('genuineness_score', 50)
    
    col1, col2 = st.columns([2, 1])
    with col1:
        st.metric("Genuineness Score", f"{score}/100")
        st.progress(score/100)
    
    with col2:
        if score >= 80:
            st.success("🔥 High Quality Lead")
        elif score >= 60:
            st.info("✅ Good Quality Lead")
        elif score >= 40:
            st.warning("⚠️ Moderate Interest")
        else:
            st.error("❄️ Low Engagement")
    
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Stage Analysis")
        stage = insight.get('stage', 1)
        stage_names = {1: "Awareness", 2: "Consideration", 3: "Decision", 4: "Action"}
        st.metric("Current Stage", f"Stage {stage} - {stage_names.get(stage, 'Unknown')}")
        st.progress((stage - 1) / 3)
        
        
        conf = insight.get('confidence_scores', {})
        stage_conf = conf.get('stage_confidence', 0) * 100
        st.metric("Stage Confidence", f"{stage_conf:.1f}%")
    
    with col2:
        st.subheader("🎯 Intent Analysis")
        intent = insight.get('intent', 'unknown')
        st.metric("Detected Intent", intent.title())
        
        
        if 'top_intents' in conf:
            st.write("**Intent Probabilities:**")
            for intent_name, prob in list(conf['top_intents'].items())[:3]:
                st.write(f"- {intent_name}: {prob*100:.1f}%")
    
    
    st.subheader("💡 Sales Manager Insights")
    insights_list = insight.get('sales_insights', [])
    for insight_text in insights_list:
        if "URGENT" in insight_text:
            st.error(f"🚨 {insight_text}")
        elif "HIGH QUALITY" in insight_text:
            st.success(f"✅ {insight_text}")
        else:
            st.info(f"📋 {insight_text}")
    
    st.markdown("---")


def conversation_history_page():
    st.header("📈 Conversation History")
    st.caption("Review past conversations and their analysis")
    
    if not st.session_state.conversation_history:
        st.info("💡 No conversation history yet. End a conversation to save it here!")
        return
    
    for i, conv in enumerate(reversed(st.session_state.conversation_history)):
        with st.expander(f"Conversation {i+1} - {conv['id']} - {conv['message_count']} messages", expanded=i==0):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Messages", conv['message_count'])
            
            with col2:
                if conv['ml_insights']:
                    avg_score = sum(insight.get('genuineness_score', 0) for insight in conv['ml_insights']) / len(conv['ml_insights'])
                    st.metric("Avg Genuineness", f"{avg_score:.1f}/100")
            
            with col3:
                st.metric("Date", conv['timestamp'][:10])
            
            
            st.write("**Last few messages:**")
            for msg in conv['messages'][-3:]:
                sender_emoji = "👤" if msg[0] == "user" else "🤖"
                st.write(f"{sender_emoji} {msg[1][:100]}...")


def process_user_message(user_input):
    """Process user message and get bot response"""
    payload = {
        "message": user_input,
        "conversation_id": st.session_state.conversation_id,
    }

    try:
        with st.spinner("🤔 Analyzing message and generating response..."):
            response = requests.post(BACKEND_URL, json=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            
            
            timestamp = datetime.now().strftime("%H:%M")
            st.session_state.messages.append(("user", user_input, timestamp))
            
            
            st.session_state.conversation_id = data.get("conversation_id")
            
            
            bot_reply = data.get("reply", "I apologize, but I couldn't generate a response.")
            st.session_state.messages.append(("bot", bot_reply, datetime.now().strftime("%H:%M")))
            
            
            st.session_state.ml_insights.append({
                "stage": data.get("stage", 0),
                "intent": data.get("intent", "unknown"),
                "genuineness_score": data.get("genuineness_score", 50),
                "sales_insights": data.get("sales_insights", []),
                "confidence_scores": data.get("confidence_scores", {})
            })
            
            st.rerun()
        else:
            st.error(f"❌ Backend error: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to backend. Make sure your Flask server is running!")
    except Exception as e:
        st.error(f"❌ Unexpected error: {e}")


def main():
    init_state()
    load_css()
    sidebar_navigation()
    
    
    if st.session_state.current_page == "Live Chat":
        chat_page()
    elif st.session_state.current_page == "ML Analysis":
        ml_analysis_page()
    elif st.session_state.current_page == "Conversation History":
        conversation_history_page()

if __name__ == "__main__":
    main()