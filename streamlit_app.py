from pathlib import Path

import streamlit as st

from jarvis.core.coordinator import Coordinator


# --------------------------------------------------
# Page configuration
# --------------------------------------------------

st.set_page_config(
    page_title="JARVIS AI Assistant",
    page_icon="🤖",
    layout="centered",
)


# --------------------------------------------------
# Application initialization
# --------------------------------------------------

st.title("🤖 JARVIS AI Assistant")

st.caption(
    "Your personal AI assistant — built with Python."
)


@st.cache_resource
def initialize_jarvis() -> Coordinator:
    """Create and return the JARVIS coordinator."""

    data_directory = Path("data")

    return Coordinator(data_directory)


coordinator = initialize_jarvis()


# --------------------------------------------------
# Memory management sidebar
# --------------------------------------------------

st.sidebar.title("🧠 Personal Memory")

st.sidebar.caption(
    "Manage information JARVIS remembers about you."
)


# Save a new memory

with st.sidebar.expander("➕ Save a Memory", expanded=False):

    with st.form("save_memory_form"):

        memory_key = st.text_input(
            "Memory Name",
            placeholder="favorite_editor",
        )

        memory_value = st.text_area(
            "Memory Information",
            placeholder="Visual Studio Code",
        )

        memory_category = st.selectbox(
            "Category",
            [
                "general",
                "preference",
                "project",
                "work",
                "personal",
            ],
        )

        save_button = st.form_submit_button(
            "Save Memory"
        )

        if save_button:

            try:

                coordinator.save_memory(
                    memory_key.strip(),
                    memory_value.strip(),
                    memory_category,
                )

                st.success("Memory saved successfully!")

                st.rerun()

            except ValueError as error:

                st.error(str(error))

            except Exception as error:

                st.error(
                    f"Unable to save memory: {error}"
                )


# Search existing memories

search_text = st.sidebar.text_input(
    "🔍 Search Memories",
    placeholder="Search saved information...",
)


if search_text.strip():

    memories = coordinator.search_memories(
        search_text.strip()
    )

else:

    memories = coordinator.get_all_memories()


# Display saved memories

with st.sidebar.expander(
    f"📚 Saved Memories ({len(memories)})",
    expanded=True,
):

    if memories:

        for memory in memories:

            st.markdown(
                f"**{memory['memory_key']}**"
            )

            st.write(memory["memory_value"])

            st.caption(
                f"Category: {memory['category']}"
            )

            if st.button(
                "🗑️ Delete",
                key=f"delete_{memory['memory_key']}",
            ):

                deleted = coordinator.delete_memory(
                    memory["memory_key"]
                )

                if deleted:

                    st.success("Memory deleted.")

                    st.rerun()

                else:

                    st.warning(
                        "Memory could not be found."
                    )

            st.divider()

    else:

        st.info("No memories found.")


# --------------------------------------------------
# Conversation history
# --------------------------------------------------

if "messages" not in st.session_state:

    st.session_state.messages = (
        coordinator.get_conversation_history()
    )


# Display previous messages

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# --------------------------------------------------
# User input and chatbot response
# --------------------------------------------------

user_input = st.chat_input(
    "Ask JARVIS anything..."
)


if user_input:

    # Display the user's message

    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_input,
        }
    )

    with st.chat_message("user"):

        st.markdown(user_input)


    # Generate the chatbot response

    with st.chat_message("assistant"):

        with st.spinner("JARVIS is thinking..."):

            try:

                response = coordinator.handle_message(
                    st.session_state.messages
                )

                st.markdown(response)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": response,
                    }
                )

            except Exception as error:

                st.error(
                    "JARVIS encountered an error "
                    "while processing your message."
                )

                st.caption(str(error))