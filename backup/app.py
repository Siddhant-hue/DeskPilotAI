
import streamlit as st
import pandas as pd
import joblib

from pathlib import Path
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

from dashboard import show_dashboard
from database import (
    create_table,
    save_ticket,
    get_all_tickets,
    update_ticket_status,
    search_tickets,
    update_suggested_reply
)


# =============================================
# 1. PAGE CONFIGURATION
# =============================================

st.set_page_config(
    page_title="DeskPilot AI",
    page_icon="🎯",
    layout="wide"
)

create_table()


# =============================================
# 2. PROJECT PATHS
# =============================================

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "models"


# =============================================
# 3. LOAD MACHINE LEARNING MODELS
# =============================================

@st.cache_resource
def load_models():

    ticket_type_model = joblib.load(
        MODEL_DIR / "ticket_type_model.pkl"
    )

    ticket_priority_model = joblib.load(
        MODEL_DIR / "ticket_priority_model.pkl"
    )

    return ticket_type_model, ticket_priority_model


try:
    ticket_type_model, ticket_priority_model = load_models()

except Exception as e:
    st.error(f"Error loading ML models: {e}")
    st.stop()


# =============================================
# 4. SENTIMENT ANALYSIS
# =============================================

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


# =============================================
# 5. SUGGESTED REPLY GENERATION
# =============================================

def generate_reply(ticket_type, priority, sentiment):

    if sentiment == "Negative":
        greeting = (
            "We sincerely apologize for the inconvenience."
        )

    else:
        greeting = (
            "Thank you for contacting our support team."
        )

    if str(priority).lower() == "high":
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
        "and provide the appropriate assistance."
    )

    reply = f"""
Dear Customer,

{greeting}

{urgency}

{solution}

Thank you for your patience.

Best regards,
DeskPilot AI Support Team
"""

    return reply.strip()


# =============================================
# 6. SIDEBAR NAVIGATION
# =============================================

st.sidebar.title("🎯 DeskPilot AI")

st.sidebar.write(
    "Intelligent CRM & Customer Support Assistant"
)

st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Ticket Analysis",
        "Analytics Dashboard",
        "Customer Records"
    ]
)


# =============================================
# 7. TICKET ANALYSIS PAGE
# =============================================

if page == "Ticket Analysis":

    st.title("🎯 DeskPilot AI")

    st.subheader(
        "Intelligent CRM & Customer Support Assistant"
    )

    st.write(
        "Analyze customer complaints using machine learning, "
        "sentiment analysis and suggested customer replies."
    )

    st.divider()

    st.header("Customer Ticket Analysis")

    customer_name = st.text_input(
        "Customer Name",
        placeholder="Enter customer name"
    )

    ticket_text = st.text_area(
        "Enter customer complaint:",
        placeholder=(
            "Example: My payment was deducted "
            "but I have not received my order."
        ),
        height=150
    )

    if st.button("Analyze Ticket", type="primary"):

        if not customer_name.strip():

            st.warning("Please enter the customer name.")

        elif not ticket_text.strip():

            st.warning("Please enter a customer complaint.")

        else:

            try:

                predicted_type = ticket_type_model.predict(
                    [ticket_text]
                )[0]

                predicted_priority = ticket_priority_model.predict(
                    [ticket_text]
                )[0]

                sentiment, sentiment_score = analyze_sentiment(
                    ticket_text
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

                st.success("Ticket analyzed and saved successfully!")

                st.divider()

                st.header("AI Analysis Results")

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

                st.divider()

                st.subheader("Suggested Customer Reply")

                st.text_area(
                    "Review and edit before sending:",
                    value=suggested_reply,
                    height=220,
                    key="suggested_reply"
                )

                st.info(
                    "This is a suggested reply. "
                    "A support agent must review it before sending. "
                    "You can save edits from Customer Records."
                )

            except Exception as e:

                st.error(f"Ticket analysis failed: {e}")

    st.divider()

    st.caption(
        "DeskPilot AI | Intelligent Customer Support Assistant"
    )


# =============================================
# 8. ANALYTICS DASHBOARD
# =============================================

elif page == "Analytics Dashboard":

    show_dashboard()


# =============================================
# 9. CUSTOMER RECORDS
# =============================================

elif page == "Customer Records":

    st.title("📁 Customer Records")

    st.write(
        "Search, filter and manage customer support tickets."
    )

    # SEARCH AND FILTER

    col1, col2 = st.columns(2)

    with col1:

        search_text = st.text_input(
            "Search customer or complaint",
            placeholder="Enter customer name or keyword"
        )

    with col2:

        selected_status = st.selectbox(
            "Filter by status",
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

    st.divider()

    # SUMMARY METRICS

    all_tickets = get_all_tickets()

    total_tickets = len(all_tickets)

    open_count = sum(
        1 for ticket in all_tickets
        if ticket[8] == "Open"
    )

    progress_count = sum(
        1 for ticket in all_tickets
        if ticket[8] == "In Progress"
    )

    resolved_count = sum(
        1 for ticket in all_tickets
        if ticket[8] == "Resolved"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Tickets", total_tickets)
    col2.metric("Open", open_count)
    col3.metric("In Progress", progress_count)
    col4.metric("Resolved", resolved_count)

    st.divider()

    st.subheader("Customer Ticket List")

    if tickets:

        records_df = pd.DataFrame(
            tickets,
            columns=[
                "ID",
                "Customer Name",
                "Ticket Text",
                "Ticket Type",
                "Priority",
                "Sentiment",
                "Sentiment Score",
                "Suggested Reply",
                "Status",
                "Created At"
            ]
        )

        st.dataframe(
            records_df,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("Manage Customer Tickets")

        for ticket in tickets:

            ticket_id = ticket[0]
            customer_name = ticket[1]
            ticket_text = ticket[2]
            current_status = ticket[8]
            current_reply = ticket[7] or ""

            with st.expander(
                f"Ticket #{ticket_id} — {customer_name} — {current_status}"
            ):

                st.write("**Customer Complaint:**")
                st.write(ticket_text)

                st.write("**Ticket Category:**", ticket[3])
                st.write("**Priority:**", ticket[4])
                st.write("**Sentiment:**", ticket[5])

                st.divider()

                # UPDATE TICKET STATUS

                st.write("### Update Ticket Status")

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
                    "Select ticket status",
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

                        st.success(
                            f"Ticket #{ticket_id} updated to {new_status}."
                        )

                        st.rerun()

                    else:

                        st.info("No status changes were made.")

                st.divider()

                # EDIT AND SAVE SUGGESTED REPLY

                st.write("### ✉️ Edit Suggested Customer Reply")

                edited_reply = st.text_area(
                    "Edit the reply below:",
                    value=current_reply,
                    height=220,
                    key=f"reply_{ticket_id}"
                )

                if st.button(
                    "Save Reply",
                    key=f"save_reply_{ticket_id}",
                    type="primary"
                ):

                    if not edited_reply.strip():

                        st.warning(
                            "Suggested reply cannot be empty."
                        )

                    else:

                        updated_rows = update_suggested_reply(
                            ticket_id,
                            edited_reply.strip()
                        )

                        if updated_rows > 0:

                            st.success(
                                f"Suggested reply for Ticket #{ticket_id} saved successfully!"
                            )

                            st.rerun()

                        else:

                            st.error(
                                "Unable to update the reply. Please check the ticket."
                            )

                st.info(
                    "Review the suggested reply carefully before sending it to the customer."
                )

        # DOWNLOAD CSV

        csv_data = records_df.to_csv(index=False)

        st.divider()

        st.download_button(
            "Download Customer Records CSV",
            data=csv_data,
            file_name="deskpilot_customer_records.csv",
            mime="text/csv"
        )

    else:

        st.info(
            "No tickets found. Try another search or filter."
        )

    st.divider()

    st.caption(
        "DeskPilot AI | Customer Relationship Management"
    )
