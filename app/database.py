
import streamlit as st
from supabase_client import get_supabase_client


def get_all_tickets():
    """Fetch tickets visible to the currently logged-in employee."""

    supabase = get_supabase_client()

    response = (
        supabase.table("tickets")
        .select("*")
        .order("created_at", desc=True)
        .execute()
    )

    return response.data or []


def save_ticket(
    customer_name,
    ticket_text,
    ticket_type,
    ticket_priority,
    sentiment,
    sentiment_score,
    suggested_reply
):
    """Save a new ticket in Supabase."""

    supabase = get_supabase_client()

    user_id = st.session_state.get("user_id")

    if not user_id:
        raise Exception("Please log in before creating a ticket.")

    ticket_data = {
        "customer_name": customer_name,
        "ticket_text": ticket_text,
        "ticket_type": ticket_type,
        "ticket_priority": ticket_priority,
        "sentiment": sentiment,
        "sentiment_score": sentiment_score,
        "suggested_reply": suggested_reply,
        "status": "Open",
        "created_by": user_id,
        "assigned_to": None
    }

    response = (
        supabase.table("tickets")
        .insert(ticket_data)
        .execute()
    )

    return response.data


def search_tickets(search_text="", status="All"):
    """Search tickets visible to the current employee."""

    tickets = get_all_tickets()

    search_text = search_text.strip().lower()

    filtered_tickets = []

    for ticket in tickets:

        matches_search = (
            not search_text
            or search_text in (ticket.get("customer_name") or "").lower()
            or search_text in (ticket.get("ticket_text") or "").lower()
        )

        matches_status = (
            status == "All"
            or ticket.get("status") == status
        )

        if matches_search and matches_status:
            filtered_tickets.append(ticket)

    return filtered_tickets


def update_ticket_status(ticket_id, new_status):
    """Update ticket status through the secure Supabase function."""

    supabase = get_supabase_client()

    ticket_response = (
        supabase.table("tickets")
        .select("suggested_reply")
        .eq("id", ticket_id)
        .single()
        .execute()
    )

    current_reply = ticket_response.data.get("suggested_reply") or ""

    response = supabase.rpc(
        "agent_update_ticket",
        {
            "p_ticket_id": ticket_id,
            "p_status": new_status,
            "p_suggested_reply": current_reply
        }
    ).execute()

    return response


def update_suggested_reply(ticket_id, new_reply):
    """Update suggested reply through the secure Supabase function."""

    supabase = get_supabase_client()

    ticket_response = (
        supabase.table("tickets")
        .select("status")
        .eq("id", ticket_id)
        .single()
        .execute()
    )

    current_status = ticket_response.data["status"]

    response = supabase.rpc(
        "agent_update_ticket",
        {
            "p_ticket_id": ticket_id,
            "p_status": current_status,
            "p_suggested_reply": new_reply
        }
    ).execute()

    return 1

def submit_public_ticket(customer_name, customer_email, ticket_text):
    """
    Submit a complaint from the public Customer Portal.
    Customers do not need an employee account.
    """
    supabase = get_supabase_client()

    response = supabase.rpc(
        "submit_customer_ticket",
        {
            "p_customer_name": customer_name,
            "p_customer_email": customer_email,
            "p_ticket_text": ticket_text
        }
    ).execute()

    return response.data

def submit_analyzed_public_ticket(
    customer_name,
    customer_email,
    ticket_text,
    ticket_type,
    ticket_priority,
    sentiment,
    sentiment_score,
    suggested_reply
):
    """
    Save a customer ticket along with its AI analysis results.
    Customers do not need an employee account.
    """
    supabase = get_supabase_client()

    response = supabase.rpc(
        "submit_analyzed_customer_ticket",
        {
            "p_customer_name": customer_name,
            "p_customer_email": customer_email,
            "p_ticket_text": ticket_text,
            "p_ticket_type": ticket_type,
            "p_ticket_priority": ticket_priority,
            "p_sentiment": sentiment,
            "p_sentiment_score": float(sentiment_score),
            "p_suggested_reply": suggested_reply
        }
    ).execute()

    return response.data
