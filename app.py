import streamlit as st
from groq import Groq

# Page Configuration
st.set_page_config(page_title="Lore Forge", page_icon="📚")
st.title("📚 Lore Forge: AI Story Generator")

# Check Streamlit Secrets first
secrets_key = st.secrets.get("GROQ_API_KEY", "")

# Sidebar Configuration
with st.sidebar:
    st.header("App Settings")
    
    # If key exists in secrets, don't force user to enter it
    if secrets_key:
        st.success("API Key loaded from Secrets! ✅")
        api_key = secrets_key
    else:
        api_key = st.text_input("Paste Groq API Key here:", type="password")

    selected_genre = st.selectbox("Choose Genre:", ["Fantasy", "Sci-Fi", "Mystery", "Horror", "Adventure"])

# System Instructions
SYSTEM_INSTRUCTIONS = f"""
You are an expert creative writer specializing in the {selected_genre} genre. 
When the user gives you a prompt:
1. Create a catchy Title.
2. Write an engaging, vivid story (around 300-500 words).
3. End the message with 3 interactive options (A, B, C) for what happens next.
"""

# Maintain session chat history
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Welcome to Lore Forge! Give me a topic, character, or plot idea to begin."}
    ]

# Display chat history on screen
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User input
if prompt := st.chat_input("Enter your story prompt here..."):
    # Strip any hidden whitespaces from copy-pasting
    api_key = api_key.strip() if api_key else ""

    if not api_key:
        st.error("Please enter a valid Groq API Key in the sidebar to continue!")
        st.stop()

    # Save user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Call Groq API
    try:
        client = Groq(api_key=api_key)
        full_conversation = [{"role": "system", "content": SYSTEM_INSTRUCTIONS}] + st.session_state.messages

        with st.chat_message("assistant"):
            with st.spinner("Forging your story..."):
                response = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=full_conversation,
                    temperature=0.7
                )
                ai_story = response.choices[0].message.content
                st.markdown(ai_story)

        # Save AI response
        st.session_state.messages.append({"role": "assistant", "content": ai_story})

    except Exception as e:
        st.error(f"Authentication Error: Please check your API Key. Details: {e}")
