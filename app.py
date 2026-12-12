import streamlit as st
from chatbot import generate_response

# Page configuration
st.set_page_config(
    page_title="AI Chat Assistant",
    page_icon="🤖",
    layout="wide"
)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "total_tokens" not in st.session_state:
    st.session_state.total_tokens = 0

if "total_chats" not in st.session_state:
    st.session_state.total_chats = 0

# Application heading
st.title("🤖 AI Chat Assistant")
st.caption("Powered by Google Gemini | Your Intelligent AI Companion")

# Sidebar settings
with st.sidebar:
    st.header("⚙️ Settings")

    system_instruction = st.text_area(
        "Custom AI Instructions",
        value="You are a helpful, friendly and intelligent AI assistant."
    )

    temperature = st.slider(
        "Creativity Level",
        min_value=0.0,
        max_value=1.0,
        value=0.7,
        step=0.1
    )

    max_tokens = st.selectbox(
        "Maximum Response Tokens",
        [256, 512, 1024, 2048],
        index=2
    )

    st.divider()

    st.subheader("📊 Usage Statistics")

    st.metric("Total Chats", st.session_state.total_chats)
    st.metric("Total Tokens", st.session_state.total_tokens)

    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.session_state.total_tokens = 0
        st.session_state.total_chats = 0
        st.rerun()

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User input
prompt = st.chat_input("Ask me anything...")

if prompt:

    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate AI response
    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            result = generate_response(
                prompt=prompt,
                chat_history=st.session_state.messages,
                system_instruction=system_instruction,
                temperature=temperature,
                max_output_tokens=max_tokens
            )

            if result["success"]:

                answer = result["response"]

                st.markdown(answer)

                # Update conversation history
                st.session_state.messages.append({
                    "role": "user",
                    "content": prompt
                })

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

                # Update token statistics
                usage = result["usage"]

                st.session_state.total_tokens += usage.get(
                    "total_tokens", 0
                )

                st.session_state.total_chats += 1

                st.caption(
                    f"Tokens used: {usage.get('total_tokens', 0)}"
                )

            else:
                st.error(result["response"])

st.divider()

st.markdown(
    "<center>Built with ❤️ using Python and Google Gemini API</center>",
    unsafe_allow_html=True
)