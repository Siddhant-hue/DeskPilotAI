
import streamlit as st
import pandas as pd
import joblib
import re

from pathlib import Path
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

from dashboard import show_dashboard
from styles import apply_custom_styles

from database import (
    submit_analyzed_public_ticket,
    save_ticket,
    get_all_tickets,
    update_ticket_status,
    search_tickets,
    update_suggested_reply
)

from auth import (
    register_employee,
    login_employee,
    logout_employee
)

from supabase_client import get_supabase_client


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="DeskPilot AI",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_custom_styles()


# =====================================================
# 2. PROJECT PATHS AND MODEL LOADING
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "models"


@st.cache_resource
def load_models():

    type_model = joblib.load(
        MODEL_DIR / "ticket_type_model.pkl"
    )

    priority_model = joblib.load(
        MODEL_DIR / "ticket_priority_model.pkl"
    )

    return type_model, priority_model


# =====================================================
# 3. SENTIMENT ANALYSIS
# =====================================================

sentiment_analyzer = SentimentIntensityAnalyzer()


def analyze_sentiment(text):

    scores = sentiment_analyzer.polarity_scores(text)
    compound = scores["compound"]

    if compound >= 0.05:
        sentiment = "Positive"

    elif compound <= -0.05:
        sentiment = "Negative"

    else:
        sentiment = "Neutral"

    return sentiment, compound


# =====================================================
# 4. SUGGESTED REPLY GENERATION
# =====================================================

def generate_reply(ticket_type, priority, sentiment):

    if sentiment == "Negative":
        greeting = (
            "We sincerely apologize for the inconvenience."
        )
    else:
        greeting = (
            "Thank you for contacting our support team."
        )

    if str(priority).lower() in ["high", "critical"]:
        urgency = (
            "We understand the urgency of your concern "
            "and will prioritize it."
        )
    else:
        urgency = (
            "Our support team will review your concern."
        )

    solution = (
        f"Our team will investigate your {ticket_type} "
        "and provide appropriate assistance."
    )

    return f"""
Dear Customer,

{greeting}

{urgency}

{solution}

Thank you for your patience.

Best regards,
DeskPilot AI Support Team
""".strip()


# =====================================================
# 5. REUSABLE PAGE HEADER
# =====================================================

def page_header(title, subtitle):

    st.title(title)
    st.caption(subtitle)
    st.divider()


# =====================================================
# 6. PORTAL ROUTING
# =====================================================

portal = st.query_params.get("portal", "customer")

if portal not in ["customer", "employee"]:
    portal = "customer"


# =====================================================
# 7. CUSTOMER PORTAL
# =====================================================

if portal == "customer":

    # Top navigation

    left, right = st.columns([5, 1])

    with left:
        st.title("🎯 DeskPilot AI")
        st.caption(
            "Your Intelligent Customer Support Assistant"
        )

    with right:
        st.write("")

        if st.button(
            "Employee Login",
            use_container_width=True
        ):
            st.query_params["portal"] = "employee"
            st.rerun()

    st.divider()

    st.header("📝 Submit a Support Request")

    st.write(
        "Tell us about your issue. DeskPilot AI will analyze "
        "your complaint and record it for our support team."
    )

    with st.form("customer_complaint_form"):

        customer_name = st.text_input(
            "Full Name",
            max_chars=100,
            placeholder="Enter your full name"
        )

        customer_email = st.text_input(
            "Email Address",
            max_chars=254,
            placeholder="Enter your email address"
        )

        subject = st.text_input(
            "Complaint Subject",
            max_chars=200,
            placeholder="Briefly describe your issue"
        )

        description = st.text_area(
            "Describe Your Complaint",
            height=180,
            max_chars=4800,
            placeholder="Explain your problem in detail..."
        )

        submitted = st.form_submit_button(
            "🚀 Submit Complaint",
            type="primary",
            use_container_width=True
        )

    if submitted:

        if len(customer_name.strip()) < 2:

            st.error("Please enter a valid name.")

        elif not re.match(
            r"^[^\s@]+@[^\s@]+\.[^\s@]+$",
            customer_email.strip()
        ):

            st.error("Please enter a valid email address.")

        elif not subject.strip():

            st.error("Please enter a complaint subject.")

        elif len(description.strip()) < 10:

            st.error(
                "Please describe your complaint in at least "
                "10 characters."
            )

        else:

            ticket_text = (
                f"Subject: {subject.strip()}\n\n"
                f"Description: {description.strip()}"
            )

            try:

                with st.spinner(
                    "DeskPilot AI is analyzing your complaint..."
                ):

                    type_model, priority_model = load_models()

                    predicted_type = str(
                        type_model.predict([ticket_text])[0]
                    )

                    predicted_priority = str(
                        priority_model.predict([ticket_text])[0]
                    )

                    sentiment, sentiment_score = (
                        analyze_sentiment(ticket_text)
                    )

                    suggested_reply = generate_reply(
                        predicted_type,
                        predicted_priority,
                        sentiment
                    )

                    ticket_id = submit_analyzed_public_ticket(
                        customer_name=customer_name.strip(),
                        customer_email=customer_email.strip(),
                        ticket_text=ticket_text,
                        ticket_type=predicted_type,
                        ticket_priority=predicted_priority,
                        sentiment=sentiment,
                        sentiment_score=float(sentiment_score),
                        suggested_reply=suggested_reply
                    )

                st.success(
                    "Your complaint has been submitted successfully!"
                )

                st.subheader("Your Ticket Details")

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Ticket Category",
                    predicted_type
                )

                col2.metric(
                    "Ticket Priority",
                    predicted_priority
                )

                col3.metric(
                    "Customer Sentiment",
                    sentiment
                )

                st.write("**Ticket ID:**", ticket_id)

                st.write(
                    "**Sentiment Score:**",
                    round(sentiment_score, 3)
                )

                st.info(
                    "Your complaint has been recorded. "
                    "Our support team will review it."
                )

                st.caption(
                    "Suggested replies are internal drafts. "
                    "They are not automatically sent."
                )

            except Exception as e:

                st.error(
                    f"Unable to submit your complaint: {e}"
                )

    st.divider()

    st.caption(
        "© DeskPilot AI | Intelligent Customer Support Platform"
    )

    st.stop()


# =====================================================
# 8. EMPLOYEE AUTHENTICATION
# =====================================================

if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False


if not st.session_state["logged_in"]:

    st.title("🎯 DeskPilot AI")

    st.caption("EMPLOYEE WORKSPACE")

    st.subheader("Welcome to DeskPilot AI")

    st.write(
        "Sign in to manage customer tickets, analyze "
        "complaints and access your support analytics."
    )

    st.divider()

    if st.button("← Back to Customer Portal"):

        st.query_params["portal"] = "customer"
        st.rerun()

    login_tab, register_tab = st.tabs(
        ["Login", "Create Account"]
    )

    # LOGIN

    with login_tab:

        st.subheader("Welcome Back")

        login_email = st.text_input(
            "Email Address",
            key="login_email"
        )

        login_password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button(
            "Sign In",
            type="primary",
            use_container_width=True
        ):

            if not login_email.strip() or not login_password:

                st.warning(
                    "Please enter your email and password."
                )

            else:

                try:

                    if login_employee(
                        login_email.strip(),
                        login_password
                    ):

                        st.success("Login successful!")
                        st.rerun()

                    else:

                        st.error(
                            "Unable to log in. Check your credentials."
                        )

                except Exception as e:

                    st.error(f"Login error: {e}")

    # REGISTRATION

    with register_tab:

        st.subheader("Create Employee Account")

        full_name = st.text_input(
            "Full Name",
            key="register_name"
        )

        register_email = st.text_input(
            "Email Address",
            key="register_email"
        )

        register_password = st.text_input(
            "Password",
            type="password",
            key="register_password"
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password",
            key="confirm_password"
        )

        if st.button(
            "Create Account",
            use_container_width=True
        ):

            if (
                not full_name.strip()
                or not register_email.strip()
                or not register_password
            ):

                st.warning("Please fill in all fields.")

            elif register_password != confirm_password:

                st.error("Passwords do not match.")

            elif len(register_password) < 8:

                st.error(
                    "Password must contain at least 8 characters."
                )

            else:

                try:

                    response = register_employee(
                        full_name.strip(),
                        register_email.strip(),
                        register_password
                    )

                    if response.session:

                        st.success(
                            "Account created successfully. "
                            "You can now log in."
                        )

                    else:

                        st.success(
                            "Registration successful! "
                            "Please verify your email if required."
                        )

                except Exception as e:

                    st.error(
                        f"Registration error: {e}"
                    )

    st.stop()


# =====================================================
# 9. EMPLOYEE SIDEBAR
# =====================================================

st.sidebar.title("🎯 DeskPilot AI")

st.sidebar.caption(
    "Your Intelligent Customer Support Assistant"
)

st.sidebar.divider()

st.sidebar.success(
    f"Welcome, {st.session_state.get('user_name', 'Employee')}!"
)

user_role = st.session_state.get(
    "user_role",
    "agent"
)

st.sidebar.caption(
    f"Account Role: {user_role.title()}"
)

st.sidebar.divider()

if st.sidebar.button(
    "🚪 Logout",
    use_container_width=True
):

    try:

        logout_employee()

        st.query_params["portal"] = "employee"

        st.rerun()

    except Exception as e:

        st.sidebar.error(f"Logout error: {e}")


if st.sidebar.button(
    "🏠 Customer Portal",
    use_container_width=True
):

    st.query_params["portal"] = "customer"
    st.rerun()


# =====================================================
# 10. LOAD ML MODELS
# =====================================================

try:

    ticket_type_model, ticket_priority_model = load_models()

except Exception as e:

    st.error(f"Unable to load ML models: {e}")
    st.stop()


# =====================================================
# 11. EMPLOYEE MANAGEMENT
# =====================================================

def show_employee_management():

    page_header(
        "👥 Employee Management",
        "View registered employees and their account roles."
    )

    if user_role not in ["admin", "manager"]:

        st.error(
            "Access denied. Only admins and managers "
            "can view employee management."
        )

        return

    try:

        supabase = get_supabase_client()

        response = (
            supabase.table("profiles")
            .select("id, full_name, role, created_at")
            .order("created_at", desc=True)
            .execute()
        )

        employees = response.data or []

        if not employees:

            st.info("No employees registered yet.")
            return

        employee_df = pd.DataFrame(employees)

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Employees",
            len(employee_df)
        )

        col2.metric(
            "Admins",
            int((employee_df["role"] == "admin").sum())
        )

        col3.metric(
            "Managers",
            int((employee_df["role"] == "manager").sum())
        )

        col4.metric(
            "Agents",
            int((employee_df["role"] == "agent").sum())
        )

        st.subheader("Registered Employees")

        display_df = employee_df[
            ["full_name", "role", "created_at"]
        ].copy()

        display_df.columns = [
            "Employee Name",
            "Role",
            "Registration Date"
        ]

        display_df["Role"] = (
            display_df["Role"].str.title()
        )

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )

    except Exception as e:

        st.error(
            f"Unable to load employee information: {e}"
        )


# =====================================================
# 12. WORKSPACE NAVIGATION
# =====================================================

pages = [
    "Ticket Analysis",
    "Analytics Dashboard",
    "Customer Records"
]

if user_role in ["admin", "manager"]:
    pages.append("Employee Management")


st.sidebar.subheader("WORKSPACE")

page = st.sidebar.radio(
    "Navigation",
    pages,
    label_visibility="collapsed"
)


# =====================================================
# 13. TICKET ANALYSIS
# =====================================================

if page == "Ticket Analysis":

    page_header(
        "🎯 Ticket Analysis",
        "Analyze customer complaints using machine learning "
        "and sentiment analysis."
    )

    st.subheader("New Customer Ticket")

    with st.container(border=True):

        customer_name = st.text_input(
            "Customer Name",
            placeholder="Enter customer name"
        )

        ticket_text = st.text_area(
            "Customer Complaint",
            height=160,
            placeholder="Describe the customer's issue..."
        )

        analyze_button = st.button(
            "✨ Analyze Ticket",
            type="primary",
            use_container_width=True
        )

    if analyze_button:

        if not customer_name.strip():

            st.warning("Please enter customer name.")

        elif not ticket_text.strip():

            st.warning("Please enter customer complaint.")

        else:

            try:

                with st.spinner("Analyzing ticket..."):

                    predicted_type = (
                        ticket_type_model.predict([ticket_text])[0]
                    )

                    predicted_priority = (
                        ticket_priority_model.predict([ticket_text])[0]
                    )

                    sentiment, sentiment_score = (
                        analyze_sentiment(ticket_text)
                    )

                    suggested_reply = generate_reply(
                        predicted_type,
                        predicted_priority,
                        sentiment
                    )

                    save_ticket(
                        customer_name=customer_name.strip(),
                        ticket_text=ticket_text,
                        ticket_type=str(predicted_type),
                        ticket_priority=str(predicted_priority),
                        sentiment=sentiment,
                        sentiment_score=float(sentiment_score),
                        suggested_reply=suggested_reply
                    )

                st.success(
                    "Ticket analyzed and saved successfully!"
                )

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Ticket Category",
                    str(predicted_type)
                )

                col2.metric(
                    "Ticket Priority",
                    str(predicted_priority)
                )

                col3.metric(
                    "Customer Sentiment",
                    sentiment
                )

                st.write(
                    "**Sentiment Score:**",
                    round(sentiment_score, 3)
                )

                st.subheader("✉️ Suggested Customer Reply")

                st.text_area(
                    "Review and edit before sending:",
                    value=suggested_reply,
                    height=200,
                    key="analysis_suggested_reply"
                )

                st.info(
                    "This reply is a draft. A support agent "
                    "must review it before sending."
                )

            except Exception as e:

                st.error(
                    f"Ticket analysis failed: {e}"
                )


# =====================================================
# 14. ANALYTICS DASHBOARD
# =====================================================

elif page == "Analytics Dashboard":

    show_dashboard()


# =====================================================
# 15. CUSTOMER RECORDS
# =====================================================

elif page == "Customer Records":

    page_header(
        "📁 Customer Records",
        "Search, review and manage customer support tickets."
    )

    try:

        col1, col2 = st.columns([2, 1])

        with col1:

            search_text = st.text_input(
                "Search Customer or Complaint",
                placeholder="Enter customer name or keyword"
            )

        with col2:

            selected_status = st.selectbox(
                "Filter by Status",
                [
                    "All",
                    "Open",
                    "In Progress",
                    "Resolved"
                ]
            )

        tickets = search_tickets(
            search_text=search_text,
            status=selected_status
        )

        all_tickets = get_all_tickets()

        total_tickets = len(all_tickets)

        open_count = sum(
            1 for t in all_tickets
            if t.get("status") == "Open"
        )

        progress_count = sum(
            1 for t in all_tickets
            if t.get("status") == "In Progress"
        )

        resolved_count = sum(
            1 for t in all_tickets
            if t.get("status") == "Resolved"
        )

        st.divider()

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Tickets", total_tickets)
        col2.metric("Open", open_count)
        col3.metric("In Progress", progress_count)
        col4.metric("Resolved", resolved_count)

        st.divider()

        st.subheader("Customer Ticket List")

        if tickets:

            records_df = pd.DataFrame(tickets)

            preferred_columns = [
                "id",
                "customer_name",
                "customer_email",
                "ticket_text",
                "ticket_type",
                "ticket_priority",
                "sentiment",
                "sentiment_score",
                "status",
                "created_at"
            ]

            available_columns = [
                col for col in preferred_columns
                if col in records_df.columns
            ]

            st.dataframe(
                records_df[available_columns],
                use_container_width=True,
                hide_index=True
            )

            st.divider()

            st.subheader("Manage Customer Tickets")

            for ticket in tickets:

                ticket_id = ticket.get("id")

                customer_name = ticket.get(
                    "customer_name",
                    "Unknown"
                )

                current_status = ticket.get(
                    "status",
                    "Open"
                )

                current_reply = (
                    ticket.get("suggested_reply") or ""
                )

                with st.expander(
                    f"Ticket #{ticket_id} — "
                    f"{customer_name} — {current_status}"
                ):

                    st.write("**Customer Email:**")

                    st.write(
                        ticket.get("customer_email")
                        or "Not provided"
                    )

                    st.write("**Customer Complaint:**")

                    st.write(ticket.get("ticket_text", ""))

                    st.write(
                        "**Ticket Category:**",
                        ticket.get("ticket_type")
                    )

                    st.write(
                        "**Priority:**",
                        ticket.get("ticket_priority")
                    )

                    st.write(
                        "**Sentiment:**",
                        ticket.get("sentiment")
                    )

                    st.divider()

                    status_options = [
                        "Open",
                        "In Progress",
                        "Resolved"
                    ]

                    current_index = (
                        status_options.index(current_status)
                        if current_status in status_options
                        else 0
                    )

                    new_status = st.selectbox(
                        "Ticket Status",
                        status_options,
                        index=current_index,
                        key=f"status_{ticket_id}"
                    )

                    if st.button(
                        "Save Status",
                        key=f"save_status_{ticket_id}"
                    ):

                        if new_status != current_status:

                            update_ticket_status(
                                ticket_id,
                                new_status
                            )

                            st.success("Ticket status updated.")
                            st.rerun()

                        else:

                            st.info("No status changes made.")

                    st.divider()

                    st.subheader("Suggested Customer Reply")

                    edited_reply = st.text_area(
                        "Review and edit reply:",
                        value=current_reply,
                        height=180,
                        key=f"reply_{ticket_id}"
                    )

                    if st.button(
                        "Save Reply",
                        key=f"save_reply_{ticket_id}",
                        type="primary"
                    ):

                        if not edited_reply.strip():

                            st.warning(
                                "Reply cannot be empty."
                            )

                        else:

                            update_suggested_reply(
                                ticket_id,
                                edited_reply.strip()
                            )

                            st.success("Suggested reply saved.")
                            st.rerun()

                    st.info(
                        "Review the reply before sending it "
                        "to the customer."
                    )

        else:

            st.info("No tickets found.")

    except Exception as e:

        st.error(
            f"Unable to load customer records: {e}"
        )


# =====================================================
# 16. EMPLOYEE MANAGEMENT
# =====================================================

elif page == "Employee Management":

    show_employee_management()
