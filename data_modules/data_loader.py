"""
Data Loader Module
Fetches data from Google Sheets securely using requests with custom User-Agent headers.
"""

import pandas as pd
import streamlit as st
import requests
import io

def _build_csv_url(sheet_id: str, sheet_name: str) -> str:
    """Build the public CSV export URL for a Google Sheet tab."""
    encoded_name = sheet_name.replace(" ", "%20")
    return (
        f"https://docs.google.com/spreadsheets/d/{sheet_id}"
        f"/gviz/tq?tqx=out:csv&sheet={encoded_name}"
    )

def _fetch_sheet_csv(url: str) -> pd.DataFrame:
    """Fetch CSV data from Google Sheet using requests with a real User-Agent."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    response = requests.get(url, headers=headers, timeout=10)
    
    # Check if we got redirected to a login page (private sheet)
    if "html" in response.headers.get("Content-Type", "").lower() or "<html" in response.text[:200].lower():
        raise PermissionError(
            "Google Sheet is private or requires authentication. Please make sure the sheet is "
            "Published to the Web (File -> Share -> Publish to web -> Entire document as CSV) "
            "or shared as 'Anyone with the link can view'."
        )
        
    response.raise_for_status()
    return pd.read_csv(io.StringIO(response.text))

@st.cache_data(ttl=60, show_spinner=False)  # Short cache for testing, 1 minute
def load_fleet_data(sheet_id: str) -> pd.DataFrame:
    """Load the Fleet Management tab from Google Sheets."""
    url = _build_csv_url(sheet_id, "Fleet Management")
    df = _fetch_sheet_csv(url)
    df.columns = df.columns.str.strip()
    if "Next_Service" in df.columns:
        df["Next_Service"] = pd.to_datetime(df["Next_Service"], errors="coerce")
    if "Rate_Per_Day" in df.columns:
        df["Rate_Per_Day"] = pd.to_numeric(
            df["Rate_Per_Day"].astype(str).str.replace(r"[^\d.]", "", regex=True),
            errors="coerce",
        )
    return df

@st.cache_data(ttl=60, show_spinner=False)
def load_bookings_data(sheet_id: str) -> pd.DataFrame:
    """Load the Bookings and Billings tab from Google Sheets."""
    url = _build_csv_url(sheet_id, "Bookings and Billings")
    df = _fetch_sheet_csv(url)
    df.columns = df.columns.str.strip()
    if "Balance_Due" in df.columns:
        df["Balance_Due"] = pd.to_numeric(
            df["Balance_Due"].astype(str).str.replace(r"[^\d.]", "", regex=True),
            errors="coerce",
        )
    return df

@st.cache_data(ttl=60, show_spinner=False)
def load_users_data(sheet_id: str) -> pd.DataFrame:
    """Load the users tab from Google Sheets."""
    url = _build_csv_url(sheet_id, "users")
    df = _fetch_sheet_csv(url)
    df.columns = df.columns.str.strip()
    for col in df.columns:
        df[col] = df[col].astype(str).str.strip()
    return df

def load_all_data(sheet_id: str) -> dict:
    """Load all sheets and return as a dictionary of DataFrames."""
    return {
        "fleet": load_fleet_data(sheet_id),
        "bookings": load_bookings_data(sheet_id),
        "users": load_users_data(sheet_id),
    }

def get_data_summary(data: dict) -> str:
    """Generate a text summary of the data for the AI chatbot context."""
    fleet = data.get("fleet", pd.DataFrame())
    bookings = data.get("bookings", pd.DataFrame())

    summary_parts = []

    # --- Fleet Summary ---
    summary_parts.append("=== FLEET MANAGEMENT DATA ===")
    if not fleet.empty:
        summary_parts.append(f"Total vehicles in fleet: {len(fleet)}")
        if "Status" in fleet.columns:
            status_counts = fleet["Status"].value_counts().to_dict()
            for status, count in status_counts.items():
                summary_parts.append(f"  - {status}: {count} vehicles")

        if "Type" in fleet.columns:
            type_counts = fleet["Type"].value_counts().to_dict()
            summary_parts.append("\nVehicle types:")
            for vtype, count in type_counts.items():
                summary_parts.append(f"  - {vtype}: {count}")

        if "Rate_Per_Day" in fleet.columns:
            avg_rate = fleet["Rate_Per_Day"].mean()
            min_rate = fleet["Rate_Per_Day"].min()
            max_rate = fleet["Rate_Per_Day"].max()
            summary_parts.append(
                f"\nDaily rates: Average ${avg_rate:.0f}, "
                f"Range ${min_rate:.0f} - ${max_rate:.0f}"
            )

        if "Next_Service" in fleet.columns:
            upcoming = fleet.dropna(subset=["Next_Service"])
            upcoming = upcoming[
                upcoming["Next_Service"] >= pd.Timestamp.now()
            ].sort_values("Next_Service")
            if not upcoming.empty:
                summary_parts.append(
                    f"\nUpcoming services: {len(upcoming)} vehicles scheduled"
                )

        summary_parts.append("\nFull Fleet Data:")
        summary_parts.append(fleet.to_string(index=False))
    else:
        summary_parts.append("No fleet data available.")

    # --- Bookings Summary ---
    summary_parts.append("\n\n=== BOOKINGS AND BILLINGS DATA ===")
    if not bookings.empty:
        summary_parts.append(f"Total booking records: {len(bookings)}")
        if "Payment_Status" in bookings.columns:
            pay_counts = bookings["Payment_Status"].value_counts().to_dict()
            summary_parts.append("\nPayment status breakdown:")
            for status, count in pay_counts.items():
                summary_parts.append(f"  - {status}: {count}")

        if "Balance_Due" in bookings.columns:
            total_due = bookings["Balance_Due"].sum()
            summary_parts.append(f"\nTotal outstanding balance: ${total_due:,.2f}")

        summary_parts.append("\nFull Bookings Data:")
        summary_parts.append(bookings.to_string(index=False))
    else:
        summary_parts.append("No bookings data available.")

    return "\n".join(summary_parts)
