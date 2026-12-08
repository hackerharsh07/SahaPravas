"""Shared state, logo loader, CSS loader, transit loader, map icons, and formatting helpers."""

import base64
import os
import re
from datetime import date
from urllib.parse import quote, quote_plus

import pandas as pd
import streamlit as st

from data import DEFAULT_TRANSIT_ROWS, LOCAL_BUS_FARES, get_initial_pools

LOGO_CANDIDATE_FILES = [
    "Sahapravas logo.jpeg",
    "sahapravas logo.jpeg",
    "Sahapravas_logo.jpeg",
    "Sahapravas logo.jpg",
    "Sahapravas logo.png",
    "logo.jpeg",
    "logo.png",
]


def find_logo_path():
    """Finds the attached Sahapravas logo file on disk if present."""
    for fname in LOGO_CANDIDATE_FILES:
        if os.path.exists(fname):
            return fname
    return None


@st.cache_data
def get_logo_data_uri():
    """Returns a base64 data URI for the attached Sahapravas logo image."""
    logo_path = find_logo_path()
    if not logo_path:
        return None
    ext = os.path.splitext(logo_path)[1].lower()
    mime = "image/png" if ext == ".png" else "image/jpeg"
    with open(logo_path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("utf-8")
    return f"data:{mime};base64,{encoded}"


def render_brand_logo_html(size_px=44, css_class="modal-logo-img"):
    """Returns an HTML <img> tag for the circular Sahapravas logo, or a styled fallback badge."""
    uri = get_logo_data_uri()
    if uri:
        return (
            f'<img src="{uri}" alt="SahaPravas Logo" class="{css_class}" '
            f'style="width:{size_px}px; height:{size_px}px;" />'
        )
    return (
        f'<div style="width:{size_px}px; height:{size_px}px; border-radius:50%; '
        f'background:#0B2545; color:#F97316; font-weight:800; display:inline-flex; '
        f'align-items:center; justify-content:center; border:2px solid #F97316;">SP</div>'
    )


def load_custom_css(css_path="style.css"):
    """Loads external style.css (or styles.css) so styling can be edited independently."""
    for candidate in [css_path, "style.css", "styles.css"]:
        if os.path.exists(candidate):
            with open(candidate, "r", encoding="utf-8") as f:
                st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
            break


def trigger_confetti_burst():
    """Renders a non-blocking CSS confetti & sparkle shower."""
    palette = ["#0B2545", "#F97316", "#06B6D4", "#10B981", "#F59E0B", "#3B82F6"]
    pieces_html = []
    for i in range(32):
        left_pct = (i * 3.1 + (i % 5) * 1.7) % 98
        delay_sec = round((i % 8) * 0.09, 2)
        dur_sec = round(2.4 + (i % 5) * 0.22, 2)
        width_px = 8 + (i % 4) * 2
        height_px = 12 + (i % 3) * 4
        color = palette[i % len(palette)]
        radius = "50%" if i % 4 == 0 else "3px"
        pieces_html.append(
            f'<div class="confetti-piece" style="left:{left_pct}%; width:{width_px}px; height:{height_px}px; '
            f'background:{color}; border-radius:{radius}; animation-delay:{delay_sec}s; '
            f'animation-duration:{dur_sec}s;"></div>'
        )
    st.markdown(f'<div class="confetti-overlay">{"".join(pieces_html)}</div>', unsafe_allow_html=True)


@st.cache_data
def load_transit(csv_path="transit.csv"):
    """Loads public transit schedules from transit.csv or falls back to built-in regional routes."""
    required_cols = [
        "Mode", "From", "To", "Departure", "Service_Name",
        "Boarding_Point", "Duration_Text", "Duration_Mins", "Fare_INR",
        "Frequency", "Seats_Available",
    ]
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        if not df.empty:
            df["Duration_Mins"] = pd.to_numeric(df["Duration_Mins"], errors="coerce").fillna(60).astype(int)
            df["Fare_INR"] = pd.to_numeric(df["Fare_INR"], errors="coerce").fillna(50).astype(int)
            if "Seats_Available" not in df.columns:
                df["Seats_Available"] = df["Mode"].apply(
                    lambda m: "24 seats available" if str(m).strip().lower() == "bus" else "32 seats (AVL)"
                )
            return df
    return pd.DataFrame(DEFAULT_TRANSIT_ROWS, columns=required_cols)


def get_local_bus_fare(from_city, to_city, df):
    """Returns the local bus ticket price cap for a given route."""
    if from_city == to_city:
        return 25
    if not df.empty:
        bus_matches = df[
            (df["From"] == from_city)
            & (df["To"] == to_city)
            & (df["Mode"].str.lower() == "bus")
        ]
        if not bus_matches.empty:
            return int(bus_matches["Fare_INR"].min())

    if (from_city, to_city) in LOCAL_BUS_FARES:
        return LOCAL_BUS_FARES[(from_city, to_city)]
    if (to_city, from_city) in LOCAL_BUS_FARES:
        return LOCAL_BUS_FARES[(to_city, from_city)]
    return 100


def make_pin_icon_data(fill_hex, inner_hex="#FFFFFF"):
    """Creates a crisp SVG teardrop map pin encoded as a data URI for PyDeck IconLayer."""
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">'
        f'<path d="M64 8C38.6 8 18 28.6 18 54c0 33.5 46 66 46 66s46-32.5 46-66C110 28.6 89.4 8 64 8z" '
        f'fill="{fill_hex}" stroke="#FFFFFF" stroke-width="6"/>'
        f'<circle cx="64" cy="52" r="18" fill="{inner_hex}"/>'
        f"</svg>"
    )
    return {
        "url": "data:image/svg+xml;charset=utf-8," + quote(svg),
        "width": 128,
        "height": 128,
        "anchorY": 128,
    }


CATEGORY_PIN_ICONS = {
    "Best Food": make_pin_icon_data("#EF4444"),
    "Places to Visit": make_pin_icon_data("#2563EB"),
    "Hotels to Rest": make_pin_icon_data("#10B981"),
}


def format_travel_date(d):
    if isinstance(d, date):
        return d.strftime("%d %b %Y (%a)")
    return str(d)


def parse_time_to_minutes(time_str):
    """Converts '08:30 AM' strings into minutes since midnight for reliable sorting."""
    m = re.match(r"^\s*(\d{1,2}):(\d{2})\s*(AM|PM)\s*$", str(time_str or ""), re.IGNORECASE)
    if not m:
        return 9999
    hour = int(m.group(1))
    minute = int(m.group(2))
    period = m.group(3).upper()
    if period == "PM" and hour != 12:
        hour += 12
    if period == "AM" and hour == 12:
        hour = 0
    return hour * 60 + minute


def normalize_phone(raw_phone):
    digits = re.sub(r"\D", "", raw_phone or "")
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    if len(digits) == 10 and digits[0] in "6789":
        return f"+91 {digits[:5]} {digits[5:]}"
    return None


def compute_courier_fee(ride_price, parcel_tier):
    base = max(25, round(ride_price * 0.6))
    if parcel_tier.startswith("Small"):
        return base
    if parcel_tier.startswith("Medium"):
        return base + 30
    return base + 80


def build_maps_route_url(pickup_loc, from_city, drop_loc, to_city):
    """Builds a Google Maps directions URL without duplicating city names."""
    origin_q = pickup_loc if from_city.lower() in pickup_loc.lower() else f"{pickup_loc}, {from_city}"
    dest_q = drop_loc if to_city.lower() in drop_loc.lower() else f"{drop_loc}, {to_city}"
    return (
        "https://www.google.com/maps/dir/?api=1"
        f"&origin={quote_plus(origin_q)}"
        f"&destination={quote_plus(dest_q)}"
    )


def init_session_state(today_date):
    """Initializes all session_state keys cleanly on first run."""
    defaults = {
        "verified_member": False,
        "user_profile": None,
        "otp_sent": False,
        "demo_otp": "123456",
        "pools": get_initial_pools(today_date),
        "booked_rides": {},
        "courier_bookings": [],
        "sos_alerts": [],
        "saved_places": [],
        "search_from": "Sangli",
        "search_to": "Miraj",
        "search_date": today_date,
        "courier_from": "Sangli",
        "courier_to": "Miraj",
        "courier_date": today_date,
        "explore_city_select": "Sangli",
        "offer_from_city": "Sangli",
        "offer_to_city": "Kolhapur",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def reset_demo_state(today_date):
    """Resets demo pools, bookings, couriers, saved places, and SOS alerts."""
    st.session_state.verified_member = False
    st.session_state.user_profile = None
    st.session_state.otp_sent = False
    st.session_state.pools = get_initial_pools(today_date)
    st.session_state.booked_rides = {}
    st.session_state.courier_bookings = []
    st.session_state.sos_alerts = []
    st.session_state.saved_places = []
    st.session_state.search_from = "Sangli"
    st.session_state.search_to = "Miraj"
    st.session_state.search_date = today_date
    st.session_state.courier_from = "Sangli"
    st.session_state.courier_to = "Miraj"
    st.session_state.courier_date = today_date