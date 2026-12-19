
import streamlit as st
import pandas as pd
import plotly.express as px

from database import get_all_tickets


def show_dashboard():

    st.title("📊 Analytics Dashboard")

    st.write(
        "Monitor customer support performance and ticket trends."
    )

    try:

        tickets = get_all_tickets()

        if not tickets:
            st.info(
                "No ticket records available yet. "
                "Analyze a customer ticket to get started."
            )
            return

        df = pd.DataFrame(tickets)

        # =====================================
        # OVERVIEW METRICS
        # =====================================

        total_tickets = len(df)

        open_tickets = (
            (df["status"] == "Open").sum()
            if "status" in df.columns else 0
        )

        progress_tickets = (
            (df["status"] == "In Progress").sum()
            if "status" in df.columns else 0
        )

        resolved_tickets = (
            (df["status"] == "Resolved").sum()
            if "status" in df.columns else 0
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Tickets", total_tickets)
        col2.metric("Open Tickets", int(open_tickets))
        col3.metric("In Progress", int(progress_tickets))
        col4.metric("Resolved", int(resolved_tickets))

        st.divider()

        # =====================================
        # TICKET CATEGORY ANALYSIS
        # =====================================

        st.subheader("Ticket Category Distribution")

        if "ticket_type" in df.columns:

            category_data = (
                df["ticket_type"]
                .fillna("Unknown")
                .value_counts()
                .reset_index()
            )

            category_data.columns = ["Ticket Category", "Count"]

            fig_category = px.bar(
                category_data,
                x="Ticket Category",
                y="Count",
                color="Ticket Category",
                title="Tickets by Category",
                text="Count"
            )

            st.plotly_chart(
                fig_category,
                use_container_width=True
            )

        st.divider()

        # =====================================
        # PRIORITY DISTRIBUTION
        # =====================================

        st.subheader("Ticket Priority Distribution")

        if "ticket_priority" in df.columns:

            priority_data = (
                df["ticket_priority"]
                .fillna("Unknown")
                .value_counts()
                .reset_index()
            )

            priority_data.columns = ["Priority", "Count"]

            fig_priority = px.pie(
                priority_data,
                names="Priority",
                values="Count",
                title="Tickets by Priority",
                hole=0.4
            )

            st.plotly_chart(
                fig_priority,
                use_container_width=True
            )

        st.divider()

        # =====================================
        # SENTIMENT ANALYSIS
        # =====================================

        st.subheader("Customer Sentiment Distribution")

        if "sentiment" in df.columns:

            sentiment_data = (
                df["sentiment"]
                .fillna("Unknown")
                .value_counts()
                .reset_index()
            )

            sentiment_data.columns = ["Sentiment", "Count"]

            fig_sentiment = px.bar(
                sentiment_data,
                x="Sentiment",
                y="Count",
                color="Sentiment",
                title="Customer Sentiment",
                text="Count"
            )

            st.plotly_chart(
                fig_sentiment,
                use_container_width=True
            )

        st.divider()

        # =====================================
        # TICKET STATUS DISTRIBUTION
        # =====================================

        st.subheader("Ticket Status Distribution")

        if "status" in df.columns:

            status_data = (
                df["status"]
                .fillna("Unknown")
                .value_counts()
                .reset_index()
            )

            status_data.columns = ["Status", "Count"]

            fig_status = px.pie(
                status_data,
                names="Status",
                values="Count",
                title="Ticket Status Overview"
            )

            st.plotly_chart(
                fig_status,
                use_container_width=True
            )

        st.divider()

        # =====================================
        # RECENT CUSTOMER TICKETS
        # =====================================

        st.subheader("Recent Customer Tickets")

        display_columns = [
            "id",
            "customer_name",
            "ticket_type",
            "ticket_priority",
            "sentiment",
            "status",
            "created_at"
        ]

        available_columns = [
            column for column in display_columns
            if column in df.columns
        ]

        recent_tickets = df[available_columns].copy()

        if "created_at" in recent_tickets.columns:
            recent_tickets = recent_tickets.sort_values(
                "created_at",
                ascending=False
            )

        st.dataframe(
            recent_tickets.head(10),
            use_container_width=True,
            hide_index=True
        )

    except Exception as e:

        st.error(f"Dashboard error: {e}")
