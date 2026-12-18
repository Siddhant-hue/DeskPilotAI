
import streamlit as st
import pandas as pd
import plotly.express as px

from database import get_all_tickets


def show_dashboard():

    st.title("📊 DeskPilot AI Dashboard")
    st.write("Live analytics from saved customer support tickets.")

    # Fetch tickets from SQLite
    tickets = get_all_tickets()

    columns = [
        "ID",
        "Customer Name",
        "Ticket Text",
        "Ticket Category",
        "Ticket Priority",
        "Sentiment",
        "Sentiment Score",
        "Suggested Reply",
        "Status",
        "Created At"
    ]

    if not tickets:
        st.info(
            "No tickets have been saved yet. "
            "Go to Ticket Analysis and analyze a ticket first."
        )
        return

    df = pd.DataFrame(tickets, columns=columns)

    # Dashboard metrics
    st.subheader("Overview")

    total_tickets = len(df)

    high_priority = (
        df["Ticket Priority"]
        .astype(str)
        .str.lower()
        .eq("high")
        .sum()
    )

    negative_tickets = (
        df["Sentiment"]
        .astype(str)
        .str.lower()
        .eq("negative")
        .sum()
    )

    open_tickets = (
        df["Status"]
        .astype(str)
        .str.lower()
        .eq("open")
        .sum()
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Tickets", total_tickets)
    col2.metric("High Priority", int(high_priority))
    col3.metric("Negative Sentiment", int(negative_tickets))
    col4.metric("Open Tickets", int(open_tickets))

    st.divider()

    # Ticket category chart
    st.subheader("Ticket Category Distribution")

    category_data = df["Ticket Category"].value_counts().reset_index()
    category_data.columns = ["Category", "Count"]

    if not category_data.empty:
        fig = px.bar(
            category_data,
            x="Category",
            y="Count",
            text="Count",
            title="Tickets by Category"
        )
        st.plotly_chart(fig, use_container_width=True)

    # Priority chart
    st.subheader("Ticket Priority Distribution")

    priority_data = df["Ticket Priority"].value_counts().reset_index()
    priority_data.columns = ["Priority", "Count"]

    if not priority_data.empty:
        fig = px.pie(
            priority_data,
            names="Priority",
            values="Count",
            title="Tickets by Priority"
        )
        st.plotly_chart(fig, use_container_width=True)

    # Sentiment chart
    st.subheader("Customer Sentiment Distribution")

    sentiment_data = df["Sentiment"].value_counts().reset_index()
    sentiment_data.columns = ["Sentiment", "Count"]

    if not sentiment_data.empty:
        fig = px.pie(
            sentiment_data,
            names="Sentiment",
            values="Count",
            title="Customer Sentiment"
        )
        st.plotly_chart(fig, use_container_width=True)

    # Ticket records
    st.divider()
    st.subheader("Saved Customer Tickets")

    search = st.text_input("Search by customer name or ticket text")

    if search.strip():
        filtered_df = df[
            df["Customer Name"].fillna("").str.contains(
                search, case=False
            )
            | df["Ticket Text"].fillna("").str.contains(
                search, case=False
            )
        ]
    else:
        filtered_df = df

    display_columns = [
        "ID",
        "Customer Name",
        "Ticket Category",
        "Ticket Priority",
        "Sentiment",
        "Status",
        "Created At"
    ]

    st.dataframe(
        filtered_df[display_columns],
        use_container_width=True,
        hide_index=True
    )

    st.caption("Dashboard data is loaded from the DeskPilot SQLite database.")
