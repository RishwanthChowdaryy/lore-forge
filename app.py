import streamlit as st
from groq import Groq

# 1. Title and Page Layout
st.set_page_config(page_title="Lore Forge", page_icon="📚")
st.title("📚 Lore Forge: AI Story Generator")

# 2. Sidebar Setup (For your API key and Genre selection)
with st.sidebar:
    st.header("App Settings")
    user_api_key = st.text_input("Paste Groq API Key here:", type="password")
    selected_genre = st.selectbox("Choose Genre:", ["Fantasy", "Sci-Fi", "Mystery", "Horror", "Adventure"])

# 3. System Prompt (tells the AI how to behave)
SYSTEM_INSTRUCTIONS = f"""
You are an expert creative writer specializing in the {selected_genre} genre. 
When the user gives you a prompt:
1. Create a catchy Title.
2. Write an engaging, vivid story (around 300-500 words).
3. End the message with 3 interactive options (A, B, C) for what happens next.
"""

# 4. Remember past messages so you can continue the story
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Welcome to Lore Forge! Give me a topic, character, or plot idea to begin."}
    ]

# 5. Display chat history on screen
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 6. Listen for new user input
if prompt := st.chat_input("Enter your story prompt here..."):
    # Check if the user entered an API key
    if not user_api_key:
        st.error("Please enter your Groq API Key in the sidebar to continue!")
        st.stop()

    # Display user's prompt on screen
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Call the free Groq AI model to generate the story
    # Try to get the API key from Streamlit Secrets first; if not found, use the sidebar input
api_key = st.secrets.get("GROQ_API_KEY", user_api_key)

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

    # Save AI response into history
    st.session_state.messages.append({"role": "assistant", "content": ai_story})
