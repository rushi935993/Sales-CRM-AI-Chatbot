import streamlit as st
import requests
import pandas as pd

BACKEND_URL = "http://localhost:5000/api/customer/chat"

def init_state():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "conversation_id" not in st.session_state:
        st.session_state.conversation_id = None
    if "ml_insights" not in st.session_state:
        st.session_state.ml_insights = []

def chat_page():
    init_state()

    st.title("💬 AI Sales Chatbot")
    st.markdown("Powered by ML Models: Stage Classification • Intent Detection • Genuineness Scoring")

    with st.sidebar:
        st.header("📊 Sales Manager Dashboard")
        st.markdown("---")
        
        if st.session_state.ml_insights:
            latest = st.session_state.ml_insights[-1]
            
           
            st.subheader("Lead Quality Score")
            score = latest.get('genuineness_score', 50)
            st.progress(score/100)
            st.metric("Genuineness Score", f"{score}/100")
            
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Sales Stage", f"Stage {latest.get('stage', 0)}")
            with col2:
                st.metric("Intent", latest.get('intent', 'unknown').title())
            
            
            st.subheader("Model Confidence")
            conf = latest.get('confidence_scores', {})
            if 'stage_confidence' in conf:
                st.metric("Stage Confidence", f"{conf['stage_confidence']*100:.1f}%")
            if 'intent_confidence' in conf:
                st.metric("Intent Confidence", f"{conf['intent_confidence']*100:.1f}%")
            
            
            st.subheader("🎯 Sales Insights")
            insights = latest.get('sales_insights', [])
            for insight in insights:
                st.info(insight)
        
        st.markdown("---")
        if st.button("🔄 Refresh Analytics"):
            st.rerun()

    
    st.markdown("### 💬 Conversation")
    
    
    for i, msg in enumerate(st.session_state.messages):
        if msg[0] == "user":
            with st.chat_message("user"):
                st.write(msg[1])
                
                
                if i < len(st.session_state.ml_insights):
                    insight = st.session_state.ml_insights[i]
                    with st.expander("🔍 ML Analysis"):
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Stage", insight.get('stage', 0))
                        with col2:
                            st.metric("Intent", insight.get('intent', 'unknown').title())
                        with col3:
                            st.metric("Genuineness", f"{insight.get('genuineness_score', 50)}/100")
                        
                        
                        st.write("**Sales Insights:**")
                        for sales_insight in insight.get('sales_insights', []):
                            st.write(f"• {sales_insight}")
        else:
            with st.chat_message("assistant"):
                st.write(msg[1])

    
    if prompt := st.chat_input("Type your message here..."):
        
        st.session_state.messages.append(("user", prompt))
        
        payload = {
            "message": prompt,
            "conversation_id": st.session_state.conversation_id,
        }

        try:
            with st.spinner("🤔 Analyzing message and generating insights..."):
                response = requests.post(BACKEND_URL, json=payload, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                
                
                st.session_state.conversation_id = data.get("conversation_id")
                st.session_state.messages.append(("bot", data.get("reply")))
                
                
                st.session_state.ml_insights.append({
                    "stage": data.get("stage", 0),
                    "intent": data.get("intent", "unknown"),
                    "genuineness_score": data.get("genuineness_score", 50),
                    "sales_insights": data.get("sales_insights", []),
                    "confidence_scores": data.get("confidence_scores", {})
                })
                
                st.rerun()
            else:
                st.error(f"Backend error: {response.status_code}")
                
        except Exception as e:
            st.error(f"Error: {e}")

    
    if st.session_state.ml_insights:
        st.markdown("---")
        st.subheader("📈 Conversation Analytics")
        
        
        df_data = []
        for i, insight in enumerate(st.session_state.ml_insights):
            df_data.append({
                "Message #": i+1,
                "Stage": insight.get('stage', 0),
                "Intent": insight.get('intent', 'unknown'),
                "Genuineness Score": insight.get('genuineness_score', 50),
                "Stage Confidence": f"{insight.get('confidence_scores', {}).get('stage_confidence', 0)*100:.1f}%",
            })
        
        if df_data:
            df = pd.DataFrame(df_data)
            st.dataframe(df, use_container_width=True)
            
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                avg_score = df["Genuineness Score"].mean()
                st.metric("Avg Genuineness", f"{avg_score:.1f}/100")
            with col2:
                current_stage = df["Stage"].iloc[-1]
                st.metric("Current Stage", f"Stage {current_stage}")
            with col3:
                stage_progress = ((current_stage - 1) / 3) * 100
                st.metric("Stage Progress", f"{stage_progress:.1f}%")
            with col4:
                total_messages = len(df)
                st.metric("Total Messages", total_messages)

if __name__ == "__main__":
    chat_page()