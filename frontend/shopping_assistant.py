"""Streamlit UI for authenticated shopping assistant sessions."""

import logging

import streamlit as st

from backend.shopping_assistant import (
    AssistantError,
    AssistantRateLimitError,
    clear_conversation,
    create_conversation,
    omniroute_is_configured,
    get_messages,
    list_conversations,
    prepare_turn,
    save_assistant_message,
    save_user_message,
    should_show_products,
    stream_response,
)


_OPEN_KEY = "assistant_open"
_SELECTOR_KEY = "shopping_assistant_conversation_selector"
_PENDING_PROMPT_KEY = "shopping_assistant_pending_prompt"
_HISTORY_KEY = "shopping_assistant_histories"
_DEBUG_ERRORS_KEY = "shopping_assistant_context_debug"
logger = logging.getLogger(__name__)


def _assistant_dialog_dismissed():
    st.session_state[_OPEN_KEY] = False


def _view_product(product, conversation_id, message_id, index):
    if st.button(
        "View Product",
        key=f"assistant_view_{conversation_id}_{message_id}_{index}",
        width="stretch",
    ):
        st.session_state["shop_search_text"] = product["name"]
        st.session_state.user_page = "🛒 Shop"
        st.session_state[_OPEN_KEY] = False
        st.rerun()


def _render_product_cards(products, conversation_id, message_id):
    if products:
        columns = st.columns(2)
        for index, product in enumerate(products):
            with columns[index % len(columns)]:
                with st.container(border=True):
                    st.markdown(f"**{product['name']}**")
                    if product.get("category"):
                        st.caption(product["category"])
                    st.markdown(f"**£{product['price']:.2f}**")
                    stock_label = (
                        f"In stock: {product['stock']}"
                        if product["stock"] > 0
                        else "Out of stock"
                    )
                    st.caption(stock_label)
                    if product.get("description"):
                        st.write(product["description"])
                    _view_product(product, conversation_id, message_id, index)


@st.dialog(
    "✨ IntelliGrocery AI",
    width="large",
    dismissible=True,
    on_dismiss=_assistant_dialog_dismissed,
)
def _show_assistant(username, role, context_provider):
    conversations = list_conversations(username)
    selected_id = st.session_state.get(_SELECTOR_KEY)
    if selected_id not in {item["id"] for item in conversations}:
        selected_id = create_conversation(username)
        st.session_state[_SELECTOR_KEY] = selected_id
        conversations = list_conversations(username)

    titles = {item["id"]: item["title"] for item in conversations}
    sidebar, chat_area = st.columns([1.15, 3.2], gap="medium")
    history_cache = st.session_state.setdefault(_HISTORY_KEY, {})
    debug_cache = st.session_state.setdefault(_DEBUG_ERRORS_KEY, {})
    with sidebar:
        st.markdown("### OmniRoute")
        role_label = "Admin Mode" if role == "admin" else "User Mode"
        st.markdown(
            f'<div class="assistant-role-badge">{role_label}</div>',
            unsafe_allow_html=True,
        )
        if st.button("+ New Chat", key="assistant_new_conversation", width="stretch"):
            new_id = create_conversation(username)
            st.session_state[_SELECTOR_KEY] = new_id
            st.rerun()
        st.markdown("**Recent chats**")
        with st.container(height=410):
            for item in conversations[:12]:
                row = st.columns([0.82, 0.18], gap="small")
                title = item["title"] or "New chat"
                with row[0]:
                    if st.button(
                        title[:36],
                        key=f"assistant_select_{item['id']}",
                        type="primary" if item["id"] == selected_id else "secondary",
                        help=title,
                        width="stretch",
                    ):
                        st.session_state[_SELECTOR_KEY] = item["id"]
                        st.rerun()
                with row[1]:
                    if st.button(
                        "×",
                        key=f"assistant_delete_{item['id']}",
                        help="Delete this chat",
                    ):
                        clear_conversation(username, item["id"])
                        history_cache.pop(
                            f"{username}:{role}:{item['id']}", None
                        )
                        debug_cache.pop(f"{username}:{role}:{item['id']}", None)
                        if item["id"] == selected_id:
                            new_id = create_conversation(username)
                            st.session_state[_SELECTOR_KEY] = new_id
                        st.rerun()

    conversation_id = selected_id
    pending_prompt = st.session_state.pop(_PENDING_PROMPT_KEY, None)
    prompt_error = None
    if pending_prompt:
        pending_prompt = str(pending_prompt).strip()
        try:
            save_user_message(username, conversation_id, pending_prompt)
        except AssistantRateLimitError as exc:
            prompt_error = str(exc)
            pending_prompt = None
        except ValueError as exc:
            prompt_error = str(exc)
            pending_prompt = None

    with chat_area:
        st.markdown(f"#### {titles.get(conversation_id, 'New chat')}")
        st.caption(
            "Live catalog and application context · Messages are sent to your local OmniRoute gateway. "
            "Don’t include passwords or sensitive information."
        )
        cache_key = f"{username}:{role}:{conversation_id}"
        history_cache[cache_key] = get_messages(username, conversation_id)
        messages = history_cache[cache_key]

        with st.container(height=500, border=True):
            if not messages:
                st.markdown(
                    '<div class="assistant-welcome">'
                    "<h2>Hello! How can I help you today?</h2>"
                    f"<p>IntelliGrocery · {role_label}</p></div>",
                    unsafe_allow_html=True,
                )
                if role == "admin":
                    suggestions = [
                        "Summarize live inventory alerts",
                        "What are our top-selling products?",
                        "Summarize the Apriori basket rules",
                        "How many orders and how much revenue?",
                    ]
                else:
                    suggestions = [
                        "Find available products under £10",
                        "Recommend items based on my cart",
                        "What products are frequently bought together?",
                        "What payment and delivery options are available?",
                    ]
                suggestion_cols = st.columns(2, gap="small")
                for index, suggestion in enumerate(suggestions):
                    with suggestion_cols[index % 2]:
                        if st.button(
                            suggestion,
                            key=f"assistant_suggestion_{role}_{index}",
                            width="stretch",
                        ):
                            st.session_state[_PENDING_PROMPT_KEY] = suggestion
                            st.rerun()

            last_user_prompt = ""
            for message in messages:
                if message["role"] == "user":
                    last_user_prompt = message["content"]
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])
                    if (
                        message["role"] == "assistant"
                        and message.get("products")
                        and should_show_products(last_user_prompt)
                    ):
                        _render_product_cards(
                            message["products"], conversation_id, message["id"]
                        )

            if prompt_error:
                st.error(prompt_error)

            if pending_prompt:
                prompt = messages[-1]["content"]
                history = messages[:-1]
                currency_note = None
                context_errors = []
                with st.chat_message("assistant"):
                    try:
                        app_context = context_provider(role, prompt)
                        context_errors.extend(
                            app_context.pop("_assistant_context_errors", [])
                        )
                        product_catalog = app_context.pop(
                            "_assistant_product_catalog", None
                        )
                    except Exception as exc:
                        logger.exception(
                            "Could not load shopping assistant application context."
                        )
                        context_errors.append(
                            f"application context: {type(exc).__name__}: {exc}"
                        )
                        app_context = {
                            "role": role,
                            "data_availability": {
                                "application_context": "unavailable"
                            },
                        }
                        product_catalog = None

                    try:
                        turn = prepare_turn(
                            prompt,
                            history,
                            role=role,
                            context=app_context,
                            products_df=product_catalog,
                        )
                        context_errors.extend(turn.pop("context_errors", []))
                    except Exception as exc:
                        logger.exception(
                            "Could not prepare the shopping assistant turn."
                        )
                        context_errors.append(
                            f"assistant turn preparation: {type(exc).__name__}: {exc}"
                        )
                        turn = {
                            "kind": "support",
                            "products": [],
                            "reply": None,
                            "context": {
                                "role": role,
                                "data_availability": {
                                    "application_context": "unavailable"
                                },
                            },
                            "currency_mismatch": False,
                        }

                    if turn.get("currency_mismatch") and turn["kind"] == "products":
                        currency_note = (
                            "Catalog prices are in £; no conversion is available, "
                            "so the requested non-GBP budget was not applied."
                        )
                        st.warning(currency_note)

                    if turn["kind"] == "fixed":
                        answer = turn["reply"]
                        st.markdown(answer)
                    elif not omniroute_is_configured():
                        if turn["kind"] == "products":
                            answer = (
                                "These are live catalog matches. Add "
                                "`OMNIROUTE_API_KEY` to the project-root `.env` file "
                                "and restart Streamlit to enable AI replies."
                            )
                            st.info(answer)
                        else:
                            answer = (
                                "OmniRoute is not configured. Set `OMNIROUTE_API_KEY` "
                                "in the project-root `.env` file and restart "
                                "Streamlit. Keep the key private."
                            )
                            st.error(answer)
                    else:
                        try:
                            with st.spinner("Thinking..."):
                                answer = st.write_stream(
                                    stream_response(prompt, history, turn)
                                )
                        except AssistantError as exc:
                            answer = str(exc) or type(exc).__name__
                            st.error("OmniRoute request failed.")
                            st.code(answer)
                        if not answer:
                            answer = "I couldn’t generate a reply. Please try again."
                            st.warning(answer)

                    if context_errors:
                        debug_cache[cache_key] = list(context_errors)
                    else:
                        debug_cache.pop(cache_key, None)

                    try:
                        save_assistant_message(
                            username,
                            conversation_id,
                            f"{currency_note}\n\n{answer}" if currency_note else answer,
                            products=turn["products"] if turn is not None else [],
                        )
                    except Exception:
                        logger.exception("Could not save the shopping assistant reply.")
                        st.error("The reply was generated, but could not be saved.")
                    else:
                        st.rerun()

            if debug_cache.get(cache_key):
                with st.expander("Debug info"):
                    st.code("\n".join(debug_cache[cache_key]))

        typed_message = st.chat_input(
            "Ask IntelliGrocery AI...",
            max_chars=2000,
            key=f"shopping_assistant_input_{role}",
        )
        if typed_message:
            st.session_state[_PENDING_PROMPT_KEY] = typed_message
            st.rerun()


def render_shopping_assistant_launcher(username, role, context_provider):
    """Render a floating assistant launcher for authenticated users and admins."""
    st.markdown(
        """
        <style>
        [data-testid="stDialog"] {
            max-width: min(900px, calc(100vw - 24px));
        }
        [data-testid="stDialog"] [data-testid="stChatMessage"] {
            border: 1px solid rgba(148, 163, 184, .18);
            border-radius: 18px;
            padding: .85rem 1rem;
            margin-bottom: .65rem;
        }
        .assistant-role-badge {
            display: inline-block;
            padding: .25rem .65rem;
            border: 1px solid rgba(148, 163, 184, .35);
            border-radius: 999px;
            font-size: .78rem;
            margin: .25rem 0 .9rem;
        }
        .assistant-welcome {
            text-align: center;
            padding: 3rem 1rem 2rem;
        }
        .assistant-welcome h2 {
            font-size: clamp(1.5rem, 3vw, 2.2rem);
            font-weight: 500;
        }
        .assistant-welcome p {
            opacity: .7;
        }
        .st-key-shopping_assistant_launcher {
            position: fixed;
            right: 24px;
            bottom: 24px;
            z-index: 1000100;
        }
        .st-key-shopping_assistant_launcher button {
            min-width: 3.5rem;
            min-height: 3.5rem;
            border-radius: 50%;
            background: #0c831f;
            color: white;
            border: 0;
            box-shadow: 0 5px 18px rgba(0, 0, 0, .24);
            font-size: 1.35rem;
        }
        @media (max-width: 640px) {
            [data-testid="stDialog"] {
                width: calc(100vw - 16px);
            }
            .st-key-shopping_assistant_launcher {
                right: 14px;
                bottom: 14px;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.session_state.setdefault(_OPEN_KEY, False)
    if st.button(
        "💬",
        key="shopping_assistant_launcher",
        help="Toggle IntelliGrocery AI",
        type="primary",
    ):
        st.session_state[_OPEN_KEY] = not st.session_state.get(_OPEN_KEY, False)
    if st.session_state[_OPEN_KEY]:
        _show_assistant(username, role, context_provider)
