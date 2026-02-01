
import os
import google.generativeai as genai
import joblib
import numpy as np
from database.mongo_connection import save_message_mongo
from dotenv import load_dotenv
import traceback

load_dotenv()


try:
    stage_model = joblib.load("eda/models/stage_model.pkl")
    stage_vec = joblib.load("eda/models/stage_vectorizer.pkl")
    intent_model = joblib.load("eda/models/intent_model.pkl")
    intent_vec = joblib.load("eda/models/intent_vectorizer.pkl")
    genuine_model = joblib.load("eda/models/genuineness_model.pkl")
    genuine_vec = joblib.load("eda/models/genuineness_vectorizer.pkl")
    MODELS_LOADED = True
    print("✅ ML models loaded successfully")
    
    
    print(f"Stage model type: {type(stage_model)}")
    print(f"Intent model type: {type(intent_model)}")
    print(f"Genuine model type: {type(genuine_model)}")
    
except Exception as e:
    print(f"❌ Error loading ML models: {e}")
    MODELS_LOADED = False


try:
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    GEMINI_MODEL = "gemini-2.5-flash-preview-09-2025"
    GEMINI_AVAILABLE = True
    print(f"✅ Gemini configured successfully with model: {GEMINI_MODEL}")
except Exception as e:
    print(f"❌ Error configuring Gemini: {e}")
    GEMINI_AVAILABLE = False

def generate_llm_reply(message):
    try:
        if not GEMINI_AVAILABLE:
            return "I'm currently experiencing technical difficulties. Please try again later."
        
        model = genai.GenerativeModel(GEMINI_MODEL)
        response = model.generate_content(message)
        
        if not response.text:
            return "I apologize, but I couldn't generate a response for that message."
        
        return response.text.strip()
        
    except Exception as e:
        print(f"❌ Error generating LLM reply: {e}")
        return "I apologize, but I'm having trouble generating a response right now."

def get_genuineness_score(user_msg):
    """Get genuineness score on 0-100 scale"""
    try:
        
        if hasattr(genuine_model, 'predict_proba'):
            genuine_proba = genuine_model.predict_proba(genuine_vec.transform([user_msg]))
            
            genuineness_score = genuine_proba[0][1] * 100
        else:
            
            if hasattr(genuine_model, 'decision_function'):
                decision_scores = genuine_model.decision_function(genuine_vec.transform([user_msg]))
                
                genuineness_score = (decision_scores[0] + 1) * 50  
            else:
               
                prediction = genuine_model.predict(genuine_vec.transform([user_msg]))[0]
                genuineness_score = 80.0 if prediction == 1 else 30.0
        
        return min(max(round(genuineness_score, 2), 0), 100)  
    except Exception as e:
        print(f"Error calculating genuineness score: {e}")
        return 50.0 

def get_confidence_score(model, vectorized_msg):
    """Get confidence score for models that don't support predict_proba"""
    try:
        if hasattr(model, 'predict_proba'):
            proba = model.predict_proba(vectorized_msg)
            return float(max(proba[0]))
        elif hasattr(model, 'decision_function'):
            decision_scores = model.decision_function(vectorized_msg)
            
            if len(decision_scores.shape) > 1:
                
                max_score = np.max(decision_scores[0])
                confidence = 1 / (1 + np.exp(-max_score))  
            else:
                confidence = 1 / (1 + np.exp(-abs(decision_scores[0])))  
            return min(max(confidence, 0), 1)
        else:
            
            return 0.7
    except Exception as e:
        print(f"Error calculating confidence score: {e}")
        return 0.5

def get_sales_insights(user_msg, stage_pred, intent_pred, genuine_score):
    """Generate insights for sales manager"""
    insights = []
    
    
    stage_insights = {
        1: "Lead is in awareness stage. Focus on education and building trust.",
        2: "Lead is considering options. Highlight competitive advantages.",
        3: "Lead is ready to decide. Provide clear next steps and incentives.",
        4: "Lead is taking action. Ensure smooth onboarding process."
    }
    
    insights.append(stage_insights.get(int(stage_pred), "Monitor lead progression."))
    
    
    intent_insights = {
        "inquiry": "Prospect is gathering information. Provide comprehensive details.",
        "purchase": "High purchase intent detected. Move quickly to close.",
        "complaint": "Address concerns promptly to maintain relationship.",
        "support": "Provide excellent support to build loyalty."
    }
    
    insights.append(intent_insights.get(intent_pred, "Engage with the prospect to understand their needs."))
    
   
    if genuine_score >= 80:
        insights.append("🔥 HIGH QUALITY LEAD: Strong genuine interest detected.")
    elif genuine_score >= 60:
        insights.append("✅ Good quality lead: Shows genuine interest.")
    elif genuine_score >= 40:
        insights.append("⚠️ Moderate interest: Needs more engagement.")
    else:
        insights.append("❄️ Low engagement: May require nurturing.")
    
    
    if genuine_score >= 70 and intent_pred == "purchase":
        insights.append("🚀 URGENT: High-quality lead with purchase intent!")
    
    return insights


def generate_bot_response(user_msg, conversation_id):
    try:
        if not MODELS_LOADED:
            return {
                "conversation_id": conversation_id or "temp_conv",
                "reply": "System is still initializing. Please try again in a moment.",
                "stage": 0,
                "intent": "unknown",
                "genuineness_score": 50.0,
                "sales_insights": ["System initializing..."],
                "confidence_scores": {}
            }
        
        print(f"🔍 Processing message: {user_msg}")
        
        
        stage_vectorized = stage_vec.transform([user_msg])
        intent_vectorized = intent_vec.transform([user_msg])
        genuine_vectorized = genuine_vec.transform([user_msg])
        
        
        stage_pred = stage_model.predict(stage_vectorized)[0]
        intent_pred = intent_model.predict(intent_vectorized)[0]
        
        
        stage_confidence = get_confidence_score(stage_model, stage_vectorized)
        intent_confidence = get_confidence_score(intent_model, intent_vectorized)
        
        
        genuineness_score = get_genuineness_score(user_msg)
        
        
        sales_insights = get_sales_insights(user_msg, stage_pred, intent_pred, genuineness_score)
        
        
        top_intents = {}
        try:
            if hasattr(intent_model, 'classes_'):
                if hasattr(intent_model, 'predict_proba'):
                    intent_proba = intent_model.predict_proba(intent_vectorized)[0]
                    top_intents = dict(zip(intent_model.classes_, intent_proba))
                else:
                    
                    for class_name in intent_model.classes_:
                        top_intents[class_name] = 0.1  
                    top_intents[intent_pred] = intent_confidence
        except Exception as e:
            print(f"Error getting top intents: {e}")
            top_intents = {intent_pred: intent_confidence}

        
        confidence_scores = {
            "stage_confidence": stage_confidence,
            "intent_confidence": intent_confidence,
            "top_intents": top_intents
        }

        
        prompt = f"""As a professional sales assistant for medical equipment, respond to this customer inquiry: "{user_msg}"

Context:
- Sales Stage: {stage_pred}
- Customer Intent: {intent_pred}
- Lead Quality Score: {genuineness_score}/100

Provide a helpful, professional response that addresses their inquiry about X-ray machines."""
        
        bot_reply = generate_llm_reply(prompt)

        
        message_metadata = {
            "stage": int(stage_pred),
            "intent": intent_pred,
            "genuineness_score": genuineness_score,
            "sales_insights": sales_insights,
            "confidence_scores": confidence_scores,
            "ml_models_used": ["stage_classifier", "intent_detector", "genuineness_scorer"]
        }
        
        
        if conversation_id:
            save_message_mongo(conversation_id, "user", user_msg, message_metadata)
            save_message_mongo(conversation_id, "bot", bot_reply, {})
        else:
            conversation_id = save_message_mongo(None, "user", user_msg, message_metadata)
            save_message_mongo(conversation_id, "bot", bot_reply, {})

        
        return {
            "conversation_id": conversation_id,
            "reply": bot_reply,
            "stage": int(stage_pred),
            "intent": intent_pred,
            "genuineness_score": genuineness_score,
            "sales_insights": sales_insights,
            "confidence_scores": confidence_scores
        }
        
    except Exception as e:
        print(f"❌ Error in generate_bot_response: {e}")
        traceback.print_exc()
        
        
        return {
            "conversation_id": conversation_id or f"error_conv_{int(time.time())}",
            "reply": "Thank you for your inquiry about X-ray machines. I'd be happy to help you with information about our X-ray equipment. Could you please let me know what specific features or specifications you're looking for?",
            "stage": 1,
            "intent": "inquiry",
            "genuineness_score": 60.0,
            "sales_insights": ["New inquiry about X-ray machines", "Engage with product information"],
            "confidence_scores": {"stage_confidence": 0.7, "intent_confidence": 0.7}
        }