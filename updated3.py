import streamlit as st
import speech_recognition as sr
import ollama
from gtts import gTTS
import pygame
import os
import time

# --- 1. CONFIGURATION ---
# Ensure you have run: ollama run llama3.2
MODEL_NAME = "llama3.2" 

st.set_page_config(page_title="आरोही (Aarohi)", page_icon="🪷", layout="wide")

# --- 2. FRIENDLY UI (Soft Colors & Chat Style) ---
st.markdown("""
<style>
    /* Background */
    .stApp { background-color: #fff0f3; } /* Soft Pink Background */
    
    /* Title */
    h1 { color: #d63384; font-family: 'Helvetica', sans-serif; }
    
    /* User Message (Right) */
    .user-msg {
        background-color: #ffccbc; /* Soft Orange */
        color: #bf360c;
        padding: 15px;
        border-radius: 20px;
        border-bottom-right-radius: 0;
        margin: 10px 0;
        text-align: right;
        float: right;
        clear: both;
        max-width: 75%;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.1);
        font-size: 18px;
    }
    
    /* AI Message (Left) */
    .ai-msg {
        background-color: #ffffff;
        color: #4a148c; /* Deep Purple */
        padding: 15px;
        border-radius: 20px;
        border-bottom-left-radius: 0;
        margin: 10px 0;
        text-align: left;
        float: left;
        clear: both;
        max-width: 75%;
        border-left: 5px solid #d63384;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.1);
        font-size: 18px;
    }
    
    /* Status Box */
    .status-box {
        text-align: center;
        padding: 10px;
        border-radius: 10px;
        background: white;
        margin-bottom: 20px;
        border: 2px solid #ff4081;
        font-weight: bold;
        color: #c51162;
    }
</style>
""", unsafe_allow_html=True)

# --- 3. HINDI AUDIO ENGINE ---
def speak_hindi(text):
    """
    Converts Hindi text to speech using Google's Hindi Voice.
    """
    filename = "hindi_voice.mp3"
    try:
        # lang='hi' ensures it reads Hindi script naturally
        tts = gTTS(text=text, lang='hi', slow=False)
        tts.save(filename)
        
        pygame.mixer.init()
        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()
        
        while pygame.mixer.music.get_busy():
            time.sleep(0.1)
        
        pygame.mixer.quit()
        if os.path.exists(filename):
            try:
                os.remove(filename)
            except:
                pass
    except Exception as e:
        st.error(f"Audio Error: {e}")

# --- 4. THE BRAIN (Hindi Prompt) ---
system_prompt = """
You are Aarohi, a caring Indian sister and counselor for parents of autistic children.
IMPORTANT INSTRUCTIONS:
1. **LANGUAGE:** Reply in **HINDI** (Devanagari script). 
2. **TONE:** Very warm, emotional, and supportive (use words like 'जी', 'बेटा', 'घबराइए मत').
3. **LENGTH:** Keep it very short (max 2 sentences).
4. **GOAL:** Validate their pain and give 1 small tip.
"""

def get_ai_response(history):
    try:
        response = ollama.chat(model=MODEL_NAME, messages=history)
        return response['message']['content']
    except:
        return "क्षमा करें, तकनीकी खराबी है।"

# --- 5. MAIN APP ---
def main():
    
    # Sidebar with Image & Help
    with st.sidebar:
        st.image("https://cdn-icons-png.flaticon.com/512/3135/3135715.png", width=120)
        st.title("नमस्ते! (Namaste)")
        st.write("मैं आरोही हूँ। मैं हिंदी और अंग्रेजी दोनों समझती हूँ।")
        st.markdown("---")
        if st.button("🗑️ नई शुरुआत (Reset Chat)"):
            st.session_state.messages = [{"role": "system", "content": system_prompt}]
            st.rerun()

    st.title("🪷 आरोही: आपकी सहेली")
    st.caption("Emotional Support for Parents (Hindi Voice)")

    # Initialize Chat
    if "messages" not in st.session_state:
        st.session_state.messages = [{"role": "system", "content": system_prompt}]

    # Display Chat
    chat_container = st.container()
    with chat_container:
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                st.markdown(f'<div class="user-msg">{msg["content"]}</div>', unsafe_allow_html=True)
            elif msg["role"] == "assistant":
                st.markdown(f'<div class="ai-msg"><b>Aarohi:</b> {msg["content"]}</div>', unsafe_allow_html=True)

    # --- QUICK ACTION BUTTONS (Friendly UX) ---
    st.markdown("### जल्दी पूछें (Quick Ask):")
    col1, col2, col3 = st.columns(3)
    
    quick_input = None
    if col1.button("😭 बच्चा रो रहा है"):
        quick_input = "मेरा बच्चा बहुत रो रहा है, मैं क्या करूँ?"
    if col2.button("😡 गुस्सा कर रहा है"):
        quick_input = "बच्चा बहुत गुस्सा कर रहा है और सामान फेंक रहा है।"
    if col3.button("🍽️ खाना नहीं खा रहा"):
        quick_input = "बच्चा खाना नहीं खा रहा है, मुझे चिंता हो रही है।"

    # Logic for Quick Buttons
    if quick_input:
        st.session_state.messages.append({"role": "user", "content": quick_input})
        with st.spinner("सोच रही हूँ..."):
            ai_text = get_ai_response(st.session_state.messages)
        st.session_state.messages.append({"role": "assistant", "content": ai_text})
        speak_hindi(ai_text)
        st.rerun()

    # --- VOICE INPUT SECTION ---
    st.markdown("---")
    status_area = st.empty()
    
    if st.button("🎙️ बोलकर पूछें (Tap to Speak)", type="primary", use_container_width=True):
        r = sr.Recognizer()
        with sr.Microphone() as source:
            status_area.markdown('<div class="status-box">👂 सुन रही हूँ... (Listening)</div>', unsafe_allow_html=True)
            r.adjust_for_ambient_noise(source, duration=0.5)
            
            try:
                audio = r.listen(source, timeout=5, phrase_time_limit=8)
                
                status_area.markdown('<div class="status-box">🧠 सोच रही हूँ... (Thinking)</div>', unsafe_allow_html=True)
                # Note: We can recognize English or Hindi input. 
                # Google usually auto-detects, but 'en-IN' covers Hinglish well.
                user_text = r.recognize_google(audio, language='en-IN')
                
                # Add User Message
                st.session_state.messages.append({"role": "user", "content": user_text})
                
                # Get AI Response
                ai_text = get_ai_response(st.session_state.messages)
                st.session_state.messages.append({"role": "assistant", "content": ai_text})
                
                # Speak & Refresh
                speak_hindi(ai_text)
                st.rerun()

            except sr.UnknownValueError:
                status_area.warning("माफ़ कीजिये, आवाज साफ़ नहीं आयी।")
            except Exception as e:
                status_area.error(f"Error: {e}")

if __name__ == "__main__":
    main()