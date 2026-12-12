"""SahaPravas — Helper Utilities, Logo & Banner Renderer, Map Pins & Session Initializer."""

import base64
import os
from datetime import timedelta
from urllib.parse import quote_plus

import pandas as pd
import streamlit as st


def find_logo_path():
    """Searches common filenames for the custom SahaPravas logo image."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    filenames = [
        "Sahapravas logo_3.jpeg",
        "Sahapravas logo.jpeg",
        "Sahapravas logo.jpg",
        "Sahapravas logo.png",
        "sahapravas_logo_3.jpeg",
        "sahapravas_logo.jpeg",
        "sahapravas_logo.jpg",
        "sahapravas_logo.png",
        "logo.jpeg",
        "logo.jpg",
        "logo.png",
        "logo.webp",
    ]
    for name in filenames:
        for path in (
            name,
            os.path.join("assets", name),
            os.path.join(base_dir, name),
            os.path.join(base_dir, "assets", name),
        ):
            if os.path.isfile(path):
                return path
    return None


def find_banner_path():
    """Searches common filenames for the custom SahaPravas hero banner image."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    filenames = [
        "Sahapravas Banner_2.png",
        "Sahapravas Banner.png",
        "Sahapravas Banner.jpg",
        "Sahapravas Banner.jpeg",
        "sahapravas_banner_2.png",
        "sahapravas_banner.png",
        "sahapravas_banner.jpg",
        "banner.png",
        "banner.jpg",
        "banner.jpeg",
        "banner.webp",
    ]
    for name in filenames:
        for path in (
            name,
            os.path.join("assets", name),
            os.path.join(base_dir, name),
            os.path.join(base_dir, "assets", name),
        ):
            if os.path.isfile(path):
                return path
    return None


def render_brand_logo_html(size_px: int = 48, css_class: str = "nav-logo-img") -> str:
    """Returns an HTML <img> tag using local logo file if available, else a crisp inline SVG emblem."""
    logo_path = find_logo_path()
    if logo_path:
        ext = os.path.splitext(logo_path)[1].lower().lstrip(".")
        mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext or 'png'}"
        with open(logo_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")
        return (
            f'<img src="data:{mime};base64,{b64}" width="{size_px}" height="{size_px}" '
            f'class="{css_class}" alt="SahaPravas Logo" />'
        )

    svg = f"""
    <svg xmlns="http://www.w3.org/2000/svg" width="{size_px}" height="{size_px}" viewBox="0 0 100 100" class="{css_class}">
      <defs>
        <linearGradient id="spGrad" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#0B2545"/>
          <stop offset="60%" stop-color="#0E7490"/>
          <stop offset="100%" stop-color="#F97316"/>
        </linearGradient>
      </defs>
      <rect x="4" y="4" width="92" height="92" rx="24" fill="url(#spGrad)"/>
      <circle cx="50" cy="40" r="16" fill="none" stroke="#FFFFFF" stroke-width="5"/>
      <circle cx="50" cy="40" r="5.5" fill="#F97316"/>
      <path d="M24 74 Q50 56 76 74" fill="none" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round"/>
      <path d="M34 82 Q50 70 66 82" fill="none" stroke="#FDBA74" stroke-width="4" stroke-linecap="round"/>
    </svg>
    """.strip()
    b64_svg = base64.b64encode(svg.encode("utf-8")).decode("utf-8")
    return (
        f'<img src="data:image/svg+xml;base64,{b64_svg}" width="{size_px}" height="{size_px}" '
        f'class="{css_class}" alt="SahaPravas Logo" />'
    )


def render_hero_banner_html(greeting_line: str = "", is_logged_in: bool = False) -> str:
    """Renders the attached custom hero banner image, with an SVG fallback if absent."""
    banner_path = find_banner_path()
    if banner_path:
        ext = os.path.splitext(banner_path)[1].lower().lstrip(".")
        mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext or 'png'}"
        with open(banner_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")
        welcome_pill = (
            f'<div class="hero-welcome-pill">{greeting_line}</div>'
            if is_logged_in and greeting_line
            else ""
        )
        return f"""
        <div class="hero-banner-wrapper">
            <img src="data:{mime};base64,{b64}" class="hero-banner-img" alt="Sahapravas Banner" />
            {welcome_pill}
        </div>
        """

    hero_logo_html = render_brand_logo_html(size_px=82, css_class="hero-logo-img")
    title_text = greeting_line or "Smart Commute, Courier & Local Explore"
    return f"""
    <div class="hero-scenic">
        <div class="hero-scenic-content" style="display:flex; align-items:center; gap:18px; max-width:660px;">
            {hero_logo_html}
            <div>
                <div class="hero-scenic-title">{title_text}</div>
                <p class="hero-scenic-sub">
                    Compare MSRTC Buses, Indian Railways, Verified Bike &amp; Car Pools, and Same-Day Peer Courier in one place.
                </p>
            </div>
        </div>
        <svg class="hero-scenic-art" viewBox="0 0 600 220" preserveAspectRatio="xMaxYMax slice" xmlns="http://www.w3.org/2000/svg">
            <circle cx="495" cy="58" r="34" fill="#F97316" opacity="0.9"/>
            <path d="M0 190 Q140 110 290 155 T600 120 L600 220 L0 220 Z" fill="#0F766E" opacity="0.55"/>
            <path d="M120 220 Q280 125 440 170 T600 145 L600 220 Z" fill="#10B981" opacity="0.35"/>
            <path d="M180 220 Q340 175 600 182 L600 220 Z" fill="#0F172A" opacity="0.65"/>
            <path d="M235 206 Q380 185 570 194" stroke="#F8FAFC" stroke-width="3" stroke-dasharray="14 12" fill="none" opacity="0.8"/>
            <g transform="translate(360, 128)">
                <rect x="0" y="10" width="118" height="44" rx="10" fill="#F97316"/>
                <rect x="10" y="18" width="24" height="15" rx="3" fill="#E0F2FE"/>
                <rect x="40" y="18" width="24" height="15" rx="3" fill="#E0F2FE"/>
                <rect x="70" y="18" width="24" height="15" rx="3" fill="#E0F2FE"/>
                <rect x="100" y="18" width="12" height="18" rx="3" fill="#BAE6FD"/>
                <circle cx="26" cy="54" r="10" fill="#0F172A"/>
                <circle cx="26" cy="54" r="4" fill="#CBD5E1"/>
                <circle cx="92" cy="54" r="10" fill="#0F172A"/>
                <circle cx="92" cy="54" r="4" fill="#CBD5E1"/>
            </g>
        </svg>
    </div>
    """


def load_custom_css(css_path: str = "style.css") -> None:
    """Injects external CSS stylesheet into the Streamlit page."""
    if os.path.isfile(css_path):
        with open(css_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


def make_pin_icon_data(hex_color: str = "#EF4444") -> dict:
    """Creates a PyDeck IconLayer descriptor dict with an encoded map pin SVG."""
    svg = f"""
    <svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">
      <path d="M32 4C19.85 4 10 13.85 10 26c0 15.75 22 34 22 34s22-18.25 22-34C54 13.85 44.15 4 32 4z"
            fill="{hex_color}" stroke="#FFFFFF" stroke-width="3"/>
      <circle cx="32" cy="25" r="8.5" fill="#FFFFFF"/>
    </svg>
    """.strip()
    encoded = base64.b64encode(svg.encode("utf-8")).decode("utf-8")
    return {
        "url": f"data:image/svg+xml;base64,{encoded}",
        "width": 64,
        "height": 64,
        "anchorY": 64,
    }


CATEGORY_PIN_ICONS = {
    "Best Food": make_pin_icon_data("#EF4444"),
    "Places to Visit": make_pin_icon_data("#2563EB"),
    "Hotels to Rest": make_pin_icon_data("#10B981"),
}


@st.cache_data(show_spinner=False)
def load_transit(csv_path: str = "transit_data.csv") -> pd.DataFrame:
    """Loads public transit schedules from CSV with a built-in fallback dataset."""
    if os.path.isfile(csv_path):
        return pd.read_csv(csv_path)

    rows = [
        {"From": "Sangli", "To": "Miraj", "Mode": "Bus", "Service_Name": "MSRTC City Shuttle", "Departure": "07:15 AM", "Duration_Text": "25 mins", "Duration_Mins": 25, "Frequency": "Every 15 mins", "Fare_INR": 25, "Boarding_Point": "Sangli ST Stand", "Seats_Available": "28 seats available"},
        {"From": "Sangli", "To": "Miraj", "Mode": "Train", "Service_Name": "11029 Koyna Express", "Departure": "08:05 AM", "Duration_Text": "15 mins", "Duration_Mins": 15, "Frequency": "Daily", "Fare_INR": 30, "Boarding_Point": "Sangli Railway Station (PF 1)", "Seats_Available": "42 seats available"},
        {"From": "Sangli", "To": "Miraj", "Mode": "Bus", "Service_Name": "MSRTC Ordinary", "Departure": "09:30 AM", "Duration_Text": "30 mins", "Duration_Mins": 30, "Frequency": "Every 20 mins", "Fare_INR": 25, "Boarding_Point": "Vishrambag Chowk Stop", "Seats_Available": "19 seats available"},
        {"From": "Miraj", "To": "Sangli", "Mode": "Bus", "Service_Name": "MSRTC City Shuttle", "Departure": "07:45 AM", "Duration_Text": "25 mins", "Duration_Mins": 25, "Frequency": "Every 15 mins", "Fare_INR": 25, "Boarding_Point": "Miraj ST Stand", "Seats_Available": "24 seats available"},
        {"From": "Miraj", "To": "Sangli", "Mode": "Train", "Service_Name": "11030 Koyna Express", "Departure": "06:20 PM", "Duration_Text": "15 mins", "Duration_Mins": 15, "Frequency": "Daily", "Fare_INR": 30, "Boarding_Point": "Miraj Junction (PF 2)", "Seats_Available": "35 seats available"},
        {"From": "Sangli", "To": "Kolhapur", "Mode": "Bus", "Service_Name": "MSRTC Hirkani Semi-Luxury", "Departure": "08:00 AM", "Duration_Text": "1h 15m", "Duration_Mins": 75, "Frequency": "Every 30 mins", "Fare_INR": 85, "Boarding_Point": "Sangli Central ST Stand", "Seats_Available": "16 seats available"},
        {"From": "Sangli", "To": "Kolhapur", "Mode": "Train", "Service_Name": "01543 Miraj-Kolhapur DEMU", "Departure": "10:15 AM", "Duration_Text": "1h 05m", "Duration_Mins": 65, "Frequency": "Daily", "Fare_INR": 35, "Boarding_Point": "Sangli Railway Station", "Seats_Available": "54 seats available"},
        {"From": "Kolhapur", "To": "Sangli", "Mode": "Bus", "Service_Name": "MSRTC Shivshahi AC", "Departure": "05:00 PM", "Duration_Text": "1h 10m", "Duration_Mins": 70, "Frequency": "Every 45 mins", "Fare_INR": 115, "Boarding_Point": "Kolhapur CBS Stand", "Seats_Available": "9 seats available"},
        {"From": "Sangli", "To": "Ichalkaranji", "Mode": "Bus", "Service_Name": "MSRTC Express", "Departure": "08:30 AM", "Duration_Text": "55 mins", "Duration_Mins": 55, "Frequency": "Every 30 mins", "Fare_INR": 55, "Boarding_Point": "Sangli ST Stand", "Seats_Available": "21 seats available"},
        {"From": "Sangli", "To": "Pune", "Mode": "Bus", "Service_Name": "MSRTC Shivneri / Shivshahi", "Departure": "06:30 AM", "Duration_Text": "4h 45m", "Duration_Mins": 285, "Frequency": "Hourly", "Fare_INR": 480, "Boarding_Point": "Sangli ST Stand", "Seats_Available": "12 seats available"},
        {"From": "Sangli", "To": "Pune", "Mode": "Train", "Service_Name": "11029 Koyna Express", "Departure": "08:05 AM", "Duration_Text": "5h 10m", "Duration_Mins": 310, "Frequency": "Daily", "Fare_INR": 165, "Boarding_Point": "Sangli Railway Station", "Seats_Available": "RAC 8 available"},
        {"From": "Pune", "To": "Mumbai", "Mode": "Train", "Service_Name": "12124 Deccan Queen", "Departure": "07:15 AM", "Duration_Text": "3h 10m", "Duration_Mins": 190, "Frequency": "Daily", "Fare_INR": 145, "Boarding_Point": "Pune Junction", "Seats_Available": "18 seats available"},
        {"From": "Pune", "To": "Mumbai", "Mode": "Bus", "Service_Name": "MSRTC E-Shivneri AC", "Departure": "08:00 AM", "Duration_Text": "3h 30m", "Duration_Mins": 210, "Frequency": "Every 30 mins", "Fare_INR": 520, "Boarding_Point": "Swargate / Wakad", "Seats_Available": "14 seats available"},
    ]
    return pd.DataFrame(rows)


def get_local_bus_fare(from_city: str, to_city: str, transit_df: pd.DataFrame) -> int:
    """Returns the MSRTC local bus ticket cap for a route (or sensible distance fallback)."""
    if transit_df is not None and not transit_df.empty:
        buses = transit_df[
            (transit_df["From"] == from_city)
            & (transit_df["To"] == to_city)
            & (transit_df["Mode"].str.lower() == "bus")
        ]
        if not buses.empty:
            return int(buses["Fare_INR"].min())

    pair = {from_city, to_city}
    if pair == {"Sangli", "Miraj"}:
        return 25
    if pair in ({"Sangli", "Ichalkaranji"}, {"Miraj", "Ichalkaranji"}):
        return 55
    if "Kolhapur" in pair and ("Sangli" in pair or "Miraj" in pair):
        return 85
    if "Pune" in pair and "Mumbai" in pair:
        return 520
    if "Pune" in pair:
        return 480
    return 150


def compute_courier_fee(ride_price: int, parcel_tier: str) -> int:
    """Calculates fair peer-to-peer courier fee based on route fuel split and parcel tier."""
    base = max(20, int(ride_price))
    if parcel_tier.startswith("Small"):
        return max(25, round(base * 0.85))
    if parcel_tier.startswith("Medium"):
        return max(40, round(base * 1.25))
    return max(70, round(base * 1.75))


def normalize_phone(phone_str: str) -> str:
    """Formats Indian mobile numbers cleanly into '+91 XXXXX XXXXX' or stripped string."""
    raw = str(phone_str or "").strip()
    digits = "".join(ch for ch in raw if ch.isdigit())
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    if len(digits) == 10:
        return f"+91 {digits[:5]} {digits[5:]}"
    return raw


def format_travel_date(dt) -> str:
    """Formats date as '12 Dec 2026 (Sat)'."""
    return dt.strftime("%d %b %Y (%a)")


def parse_time_to_minutes(time_str: str) -> int:
    """Converts '07:15 AM' or '17:30' to minutes since midnight for sorting."""
    try:
        clean = str(time_str).strip().upper()
        is_pm = "PM" in clean
        is_am = "AM" in clean
        clean = clean.replace("AM", "").replace("PM", "").strip()
        parts = clean.split(":")
        hrs = int(parts[0])
        mins = int(parts[1]) if len(parts) > 1 else 0
        if is_pm and hrs != 12:
            hrs += 12
        elif is_am and hrs == 12:
            hrs = 0
        return hrs * 60 + mins
    except Exception:
        return 720


def build_maps_route_url(pickup_loc: str, from_city: str, drop_loc: str, to_city: str) -> str:
    """Builds a Google Maps directions URL between pickup and drop points."""
    origin_q = quote_plus(f"{pickup_loc}, {from_city}, Maharashtra")
    dest_q = quote_plus(f"{drop_loc}, {to_city}, Maharashtra")
    return f"https://www.google.com/maps/dir/?api=1&origin={origin_q}&destination={dest_q}"


def trigger_confetti_burst() -> None:
    """Triggers a subtle visual celebration without clutter."""
    st.balloons()


def init_session_state(today_date) -> None:
    """Initializes all session state keys with realistic Maharashtra corridor sample data."""
    tomorrow_date = today_date + timedelta(days=1)

    if "search_from" not in st.session_state:
        st.session_state.search_from = "Sangli"
    if "search_to" not in st.session_state:
        st.session_state.search_to = "Miraj"
    if "search_date" not in st.session_state:
        st.session_state.search_date = today_date

    if "courier_from" not in st.session_state:
        st.session_state.courier_from = "Sangli"
    if "courier_to" not in st.session_state:
        st.session_state.courier_to = "Miraj"
    if "courier_date" not in st.session_state:
        st.session_state.courier_date = today_date

    if "offer_from_city" not in st.session_state:
        st.session_state.offer_from_city = "Sangli"
    if "offer_to_city" not in st.session_state:
        st.session_state.offer_to_city = "Miraj"

    if "explore_city_select" not in st.session_state:
        st.session_state.explore_city_select = "Sangli"
    if "saved_places" not in st.session_state:
        st.session_state.saved_places = ["Hotel Pai Prakash", "Ganpati Temple & Krishna Ghat"]

    if "verified_member" not in st.session_state:
        st.session_state.verified_member = False
    if "user_profile" not in st.session_state:
        st.session_state.user_profile = None
    if "otp_sent" not in st.session_state:
        st.session_state.otp_sent = False

    if "booked_rides" not in st.session_state:
        st.session_state.booked_rides = {}
    if "courier_bookings" not in st.session_state:
        st.session_state.courier_bookings = []
    if "sos_alerts" not in st.session_state:
        st.session_state.sos_alerts = []

    if "pools" not in st.session_state:
        st.session_state.pools = [
            {
                "id": "RIDE-101",
                "type": "Bike Pool",
                "driver": "Omkar Kulkarni",
                "rating": 4.9,
                "trips": 28,
                "phone": "+91 98230 41210",
                "verified": True,
                "student_verified": True,
                "college_name": "WCE Sangli",
                "from": "Sangli",
                "to": "Miraj",
                "date": today_date,
                "time": "08:15 AM",
                "vehicle": "Honda Shine 125 • MH-10-DK-4821",
                "duration_mins": 20,
                "seats": 1,
                "price": 20,
                "pickup": "Vishrambag Chowk (WCE Gate)",
                "drop": "Miraj Railway Junction",
                "accepts_courier": True,
            },
            {
                "id": "RIDE-102",
                "type": "Carpool",
                "driver": "Sneha Deshmukh",
                "rating": 4.8,
                "trips": 41,
                "phone": "+91 97654 11890",
                "verified": True,
                "student_verified": False,
                "college_name": "",
                "from": "Sangli",
                "to": "Miraj",
                "date": today_date,
                "time": "09:45 AM",
                "vehicle": "Maruti Swift Dzire • MH-10-CR-7734",
                "duration_mins": 22,
                "seats": 3,
                "price": 25,
                "pickup": "Sangli Civil Hospital Chowk",
                "drop": "Wanless Hospital Miraj",
                "accepts_courier": True,
            },
            {
                "id": "RIDE-103",
                "type": "Carpool",
                "driver": "Rohan Patil",
                "rating": 4.9,
                "trips": 19,
                "phone": "+91 94220 88312",
                "verified": True,
                "student_verified": True,
                "college_name": "WCE Sangli",
                "from": "Sangli",
                "to": "Kolhapur",
                "date": today_date,
                "time": "10:30 AM",
                "vehicle": "Hyundai i20 • MH-10-BN-3309",
                "duration_mins": 55,
                "seats": 2,
                "price": 75,
                "pickup": "Sangli ST Stand",
                "drop": "Kolhapur CBS / Rajarampuri",
                "accepts_courier": True,
            },
            {
                "id": "RIDE-104",
                "type": "Carpool",
                "driver": "Aditya Joshi",
                "rating": 5.0,
                "trips": 15,
                "phone": "+91 98501 66420",
                "verified": True,
                "student_verified": True,
                "college_name": "COEP Tech",
                "from": "Sangli",
                "to": "Pune",
                "date": tomorrow_date,
                "time": "06:45 AM",
                "vehicle": "Tata Nexon • MH-12-TR-9012",
                "duration_mins": 240,
                "seats": 3,
                "price": 420,
                "pickup": "Vishrambag Circle, Sangli",
                "drop": "Swargate / Shivajinagar, Pune",
                "accepts_courier": True,
            },
            {
                "id": "RIDE-105",
                "type": "Bike Pool",
                "driver": "Prathamesh Mane",
                "rating": 4.7,
                "trips": 11,
                "phone": "+91 90112 55398",
                "verified": True,
                "student_verified": True,
                "college_name": "DKTE Ichalkaranji",
                "from": "Sangli",
                "to": "Ichalkaranji",
                "date": tomorrow_date,
                "time": "08:30 AM",
                "vehicle": "TVS Apache RTR 160 • MH-09-FG-2190",
                "duration_mins": 45,
                "seats": 1,
                "price": 45,
                "pickup": "Sangli Irwin Bridge",
                "drop": "DKTE Campus, Ichalkaranji",
                "accepts_courier": True,
            },
        ]