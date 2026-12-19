
import streamlit as st
from supabase_client import get_supabase_client


def register_employee(full_name, email, password):
    """Register a new employee. New accounts receive the agent role."""

    supabase = get_supabase_client()

    response = supabase.auth.sign_up({
        "email": email,
        "password": password,
        "options": {
            "data": {
                "full_name": full_name
            }
        }
    })

    return response


def login_employee(email, password):
    """Log in an existing employee."""

    supabase = get_supabase_client()

    response = supabase.auth.sign_in_with_password({
        "email": email,
        "password": password
    })

    if response.session and response.user:
        st.session_state["logged_in"] = True
        st.session_state["user_id"] = response.user.id
        st.session_state["user_email"] = response.user.email

        # Retrieve the employee's profile and role
        profile = (
            supabase.table("profiles")
            .select("id, full_name, role")
            .eq("id", response.user.id)
            .single()
            .execute()
        )

        st.session_state["user_name"] = profile.data["full_name"]
        st.session_state["user_role"] = profile.data["role"]

        return True

    return False


def logout_employee():
    """Log out the current employee."""

    supabase = get_supabase_client()
    supabase.auth.sign_out()

    for key in [
        "logged_in",
        "user_id",
        "user_email",
        "user_name",
        "user_role"
    ]:
        st.session_state.pop(key, None)
