import requests
import streamlit as st


API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Travel Agent MVP",
    page_icon="✈️",
    layout="wide",
)

st.title("✈️ Multi-Agent Travel Planner")
st.caption("Chat-style travel assistant with search, accommodation, itinerary, and booking simulation.")

if "messages" not in st.session_state:
    st.session_state.messages = []

if "options" not in st.session_state:
    st.session_state.options = []

if "selected_option" not in st.session_state:
    st.session_state.selected_option = None

if "last_search" not in st.session_state:
    st.session_state.last_search = None


def call_api(path, payload):
    response = requests.post(f"{API_URL}{path}", json=payload, timeout=120)
    response.raise_for_status()
    return response.json()


def value_label(option):
    return option.get("value_for_money", "Good")


with st.sidebar:
    st.header("Trip Details")

    llm_provider = st.selectbox(
        "LLM provider",
        ["ollama", "openai"],
        index=0,
    )

    origin = st.text_input("Origin", value="Stockholm")
    destination = st.text_input("Destination", value="Barcelona")

    start_date = st.date_input("Start date")
    end_date = st.date_input("End date")

    travelers = st.number_input("Travelers", min_value=1, max_value=10, value=1)
    budget = st.number_input("Budget USD", min_value=0, value=1000)
    preferences = st.text_area(
        "Interests / preferences",
        value="History, culture, good food, walkable neighborhoods, best value.",
    )

    search_button = st.button("Find best 2 options", type="primary")

    st.divider()
    st.caption("This MVP uses simulated travel data. Booking is not real.")


if search_button:
    payload = {
        "origin": origin,
        "destination": destination,
        "start_date": str(start_date),
        "end_date": str(end_date),
        "budget": float(budget) if budget else None,
        "travelers": int(travelers),
        "preferences": preferences,
        "llm_provider": llm_provider,
    }

    st.session_state.last_search = payload
    st.session_state.selected_option = None

    with st.spinner("Finding the best travel + accommodation options..."):
        try:
            data = call_api("/search", payload)
            st.session_state.options = data.get("options", [])

            assistant_message = data.get("explanation", "I found your travel options.")
            st.session_state.messages.append({
                "role": "assistant",
                "content": assistant_message,
            })

            if not st.session_state.options:
                st.warning(assistant_message)

        except Exception as exc:
            st.error(f"Could not connect to backend or complete search: {exc}")


left, right = st.columns([1.1, 1])

with left:
    st.subheader("Chat Mode")

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_message = st.chat_input("Ask the travel agent anything...")

    if user_message:
        st.session_state.messages.append({
            "role": "user",
            "content": user_message,
        })

        with st.chat_message("user"):
            st.markdown(user_message)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    data = call_api("/chat", {
                        "message": user_message,
                        "llm_provider": llm_provider,
                    })
                    answer = data.get("response", "I could not generate a response.")
                    st.markdown(answer)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                    })

                except Exception as exc:
                    st.error(f"Chat failed: {exc}")


with right:
    st.subheader("Best 5 Travel + Accommodation Options")

    if not st.session_state.options:
        st.info("Enter trip details in the sidebar and click 'Find best 5 options'.")
    else:
        for option in st.session_state.options:
            with st.container(border=True):
                st.markdown(f"### {option['title']}")

                dates_text = ""
                if st.session_state.last_search:
                    dates_text = f"{st.session_state.last_search['start_date']} to {st.session_state.last_search['end_date']}"

                st.markdown(f"""
**Flight**  
{option['flight_summary']}

**Accommodation**  
{option['accommodation_summary']}

**Dates**  
{dates_text}

**Total estimated cost**  
${option['total_price']}

**Value for money**  
{value_label(option)}

**Why this option works**  
{option.get('why_this_option', 'Good balance of price, location, and comfort.')}
""")

                col1, col2 = st.columns(2)

                with col1:
                    if st.button("Select option", key=f"select_{option['id']}"):
                        st.session_state.selected_option = option
                        st.success(f"Selected {option['title']}")

                with col2:
                    if st.button("Book simulation", key=f"book_{option['id']}"):
                        st.session_state.selected_option = option
                        st.session_state.booking_mode = True
                        st.info("Scroll down to confirm the simulated booking.")


st.divider()

if st.session_state.selected_option:
    st.subheader("Selected Option")
    st.success(st.session_state.selected_option["title"])

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Create short itinerary"):
            if not st.session_state.last_search:
                st.error("Please run a search first.")
            else:
                payload = {
                    "destination": st.session_state.last_search["destination"],
                    "start_date": st.session_state.last_search["start_date"],
                    "end_date": st.session_state.last_search["end_date"],
                    "selected_option": st.session_state.selected_option,
                    "preferences": st.session_state.last_search["preferences"],
                    "llm_provider": llm_provider,
                }

                with st.spinner("Creating a short itinerary..."):
                    try:
                        data = call_api("/itinerary", payload)
                        itinerary = data.get("itinerary", "No itinerary was generated.")

                        st.markdown("## Short itinerary based on your interests")
                        st.markdown(itinerary)

                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": itinerary,
                        })

                    except Exception as exc:
                        st.error(f"I could not create the itinerary: {exc}")

    with col2:
        with st.expander("Booking simulation", expanded=True):
            traveler_name = st.text_input("Traveler name")
            email = st.text_input("Email")

            if st.button("Confirm simulated booking"):
                if not traveler_name or not email:
                    st.warning("Enter traveler name and email.")
                else:
                    try:
                        data = call_api("/book", {
                            "option_id": st.session_state.selected_option["id"],
                            "traveler_name": traveler_name,
                            "email": email,
                        })

                        st.success("Simulated booking confirmed")
                        st.markdown(f"**Booking reference:** {data['booking_reference']}")
                        st.markdown(f"**Traveler:** {data['traveler_name']}")
                        st.markdown(f"**Email:** {data['email']}")
                        st.info(data["message"])

                    except Exception as exc:
                        st.error(f"Booking simulation failed: {exc}")
