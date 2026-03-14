import streamlit as st
import pandas as pd
from app.services.llm_service import LLMService


st.set_page_config(
    page_title="Airline Route Intelligence Assistant",
    page_icon="assets/logo.png",
    layout="wide"
)


@st.cache_resource
def load_llm_service():
    return LLMService()


def initialize_session():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "last_raw_data" not in st.session_state:
        st.session_state.last_raw_data = None
    if "submitted_query" not in st.session_state:
        st.session_state.submitted_query = ""
    if "show_results" not in st.session_state:
        st.session_state.show_results = False


def run_query(query: str):
    llm_service = load_llm_service()

    with st.spinner("Analyzing route intelligence..."):
        final_answer, raw_data = llm_service.generate_response(query)

    st.session_state.messages.append(
        {
            "role": "user",
            "content": query
        }
    )
    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": final_answer
        }
    )

    st.session_state.last_raw_data = raw_data
    st.session_state.submitted_query = query
    st.session_state.show_results = True


def show_comparison_chart(raw_data):
    if not raw_data:
        return

    tool_calls = raw_data.get("tool_calls", [])
    if not tool_calls:
        return

    first_tool = tool_calls[0]
    if first_tool.get("tool_name") != "compare_routes":
        return

    result = first_tool.get("tool_result", {})
    route_1 = result.get("route_1")
    route_2 = result.get("route_2")

    if not route_1 or not route_2:
        return

    chart_df = pd.DataFrame(
        {
            "Route": [route_1["route"], route_2["route"]],
            "Passengers": [
                route_1["total_passengers"],
                route_2["total_passengers"]
            ],
            "Load Factor": [
                route_1["load_factor"],
                route_2["load_factor"]
            ],
            "Passengers per Departure": [
                route_1["passengers_per_departure"],
                route_2["passengers_per_departure"]
            ]
        }
    ).set_index("Route")

    st.markdown("### Route Comparison")
    st.bar_chart(chart_df)


def apply_custom_styles():
    st.markdown(
        """
        <style>
        .stApp {
            background: linear-gradient(180deg, #06111f 0%, #081423 100%);
        }

        .block-container {
            padding-top: 0.5rem !important;
            padding-bottom: 1.5rem !important;
            max-width: 1150px !important;
        }

        .landing-wrapper {
            max-width: 980px;
            margin: 0 auto;
            text-align: center;
            padding-top: 0rem;
        }

        .main-title {
            font-size: 2.6rem;
            font-weight: 800;
            color: #f5f7fb;
            margin-top: 0.15rem;
            margin-bottom: 0.45rem;
            text-align: center;
            line-height: 1.1;
        }

        .main-subtitle {
            font-size: 1rem;
            color: #cdd6e3;
            text-align: center;
            max-width: 820px;
            margin: 0 auto 0.5rem auto;
            line-height: 1.55;
        }

        .banner-wrap {
            margin-bottom: 0.6rem;
        }

        .query-card {
            background: rgba(255, 255, 255, 0.04);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 18px;
            padding: 1rem 1.25rem;
            margin-bottom: 1rem;
            backdrop-filter: blur(6px);
        }

        .user-bubble {
            background: rgba(91, 141, 239, 0.12);
            border-left: 4px solid #5b8def;
        }

        .bot-bubble {
            background: rgba(255, 255, 255, 0.045);
            border-left: 4px solid #56d39b;
        }

        .bubble-label {
            font-size: 0.82rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: #c7d2e3;
            margin-bottom: 0.45rem;
        }

        .bubble-text {
            color: #f5f7fb;
            line-height: 1.65;
            font-size: 1rem;
            white-space: pre-wrap;
        }

        .conversation-title {
            font-size: 2rem;
            font-weight: 800;
            color: #f5f7fb;
            margin-bottom: 0.25rem;
        }

        .conversation-subtitle {
            color: #cdd6e3;
            margin-bottom: 1.2rem;
        }

        .small-note {
            color: #98a7bd;
            font-size: 0.92rem;
            margin-top: 0.5rem;
        }

        .sample-text {
            color: #98a7bd;
            font-size: 0.95rem;
            margin-top: 0.6rem;
            text-align: center;
        }

        div[data-testid="stTextInput"] input {
            border-radius: 14px !important;
        }

        div[data-testid="stButton"] button {
            border-radius: 12px !important;
            font-weight: 600 !important;
            padding: 0.55rem 1rem !important;
        }

        div[data-testid="stForm"] {
            border: none !important;
            background: transparent !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )


def render_landing_page():
    st.markdown('<div class="landing-wrapper">', unsafe_allow_html=True)

    st.markdown('<div class="banner-wrap">', unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 3, 1])

    with col2:
        try:
            st.image("assets/banner.png", width=520)
        except Exception:
            try:
                st.image("assets/logo.png", width=200)
            except Exception:
                st.markdown(
                    "<div style='text-align:center; font-size:4rem;'>✈️</div>",
                    unsafe_allow_html=True
                )
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(
        """
        <div class="main-title">Airline Route Intelligence Assistant</div>
        <div class="main-subtitle">
            An LLM-powered aviation analytics assistant that uses tool-calling
            to answer natural-language questions about airline routes, traffic,
            load factor, and network-level trends.
        </div>
        """,
        unsafe_allow_html=True
    )

    with st.form("landing_query_form", clear_on_submit=False):
        query = st.text_input(
            " ",
            placeholder="Example: Compare PHX-LAX and PHX-SFO"
        )
        submitted = st.form_submit_button("Search")

    st.markdown(
        """
        <div class="sample-text">
            Example queries: Compare PHX-LAX and PHX-SFO, Summarize the network, Analyze route JFK to LAX
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("</div>", unsafe_allow_html=True)

    if submitted:
        if not query.strip():
            st.warning("Enter a query first.")
        else:
            run_query(query)
            st.rerun()


def render_conversation_page():
    col1, col2 = st.columns([8, 1])

    with col1:
        st.markdown(
            """
            <div class="conversation-title">Airline Route Intelligence Assistant</div>
            <div class="conversation-subtitle">
                Grounded aviation analysis powered by tool-calling and route metrics.
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        if st.button("New Search"):
            st.session_state.messages = []
            st.session_state.last_raw_data = None
            st.session_state.submitted_query = ""
            st.session_state.show_results = False
            st.rerun()

    for message in st.session_state.messages:
        if message["role"] == "user":
            st.markdown(
                f"""
                <div class="query-card user-bubble">
                    <div class="bubble-label">Query</div>
                    <div class="bubble-text">{message["content"]}</div>
                </div>
                """,
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                f"""
                <div class="query-card bot-bubble">
                    <div class="bubble-label">Assistant</div>
                    <div class="bubble-text">{message["content"]}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

    show_comparison_chart(st.session_state.last_raw_data)

    debug_mode = st.checkbox("Show technical details", value=False)

    if debug_mode and st.session_state.last_raw_data:
        st.markdown("### Underlying Tool Calls and Metrics")
        st.json(st.session_state.last_raw_data)

    st.markdown("---")

    with st.form("followup_query_form", clear_on_submit=True):
        followup_query = st.text_input(
            "Ask a follow-up question",
            placeholder="Example: Give me a summary of PHX-LAX"
        )
        followup_submitted = st.form_submit_button("Search")

    st.markdown(
        '<div class="small-note">Ask a follow-up to continue the analysis flow.</div>',
        unsafe_allow_html=True
    )

    if followup_submitted:
        if not followup_query.strip():
            st.warning("Enter a follow-up query first.")
        else:
            run_query(followup_query)
            st.rerun()


def main():
    initialize_session()
    apply_custom_styles()

    if st.session_state.show_results:
        render_conversation_page()
    else:
        render_landing_page()


if __name__ == "__main__":
    main()
