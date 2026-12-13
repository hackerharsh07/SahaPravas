"""SahaPravas — Helper Utilities, Logo & Banner Renderer, Custom Icons, Sky Ambience, Animations & Session Initializer."""

import base64
import io
import os
from datetime import datetime, timedelta, timezone
from urllib.parse import quote_plus

import pandas as pd
import streamlit as st

try:
    from PIL import Image, ImageChops
except ImportError:
    Image = None
    ImageChops = None

# Embedded fallbacks of the custom bookings.jpeg and navigation.jpeg icons
EMBEDDED_BOOKINGS_ICON_B64 = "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"
EMBEDDED_NAVIGATION_ICON_B64 = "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"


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


def find_custom_icon_path(icon_name: str):
    """Searches common local paths for custom navigation icons ('bookings' or 'navigation')."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    stem = icon_name.strip().lower()
    candidates = [
        f"{stem}.jpeg",
        f"{stem}.jpg",
        f"{stem}.png",
        f"{stem}.webp",
    ]
    for name in candidates:
        for path in (
            name,
            os.path.join("assets", name),
            os.path.join(base_dir, name),
            os.path.join(base_dir, "assets", name),
        ):
            if os.path.isfile(path):
                return path
    return None


def get_nav_icon_data_uri(icon_name: str) -> str:
    """Returns a clean data:image URI for 'bookings' or 'navigation' icons, trimming outer white margins."""
    stem = icon_name.strip().lower()
    icon_path = find_custom_icon_path(stem)
    if icon_path:
        try:
            if Image is not None and ImageChops is not None:
                im = Image.open(icon_path).convert("RGB")
                bg = Image.new("RGB", im.size, (255, 255, 255))
                diff = ImageChops.difference(im, bg).point(lambda p: 255 if p > 14 else 0)
                bbox = diff.getbbox()
                if bbox:
                    x0, y0, x1, y1 = bbox
                    pad = 4
                    im = im.crop((
                        min(x0 + pad, x1 - 10),
                        min(y0 + pad, y1 - 10),
                        max(x1 - pad, x0 + 10),
                        max(y1 - pad, y0 + 10),
                    ))
                im = im.resize((96, 96), Image.Resampling.LANCZOS)
                buf = io.BytesIO()
                im.save(buf, format="JPEG", quality=92, optimize=True)
                b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
                return f"data:image/jpeg;base64,{b64}"
            ext = os.path.splitext(icon_path)[1].lower().lstrip(".")
            mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext or 'png'}"
            with open(icon_path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("utf-8")
            return f"data:{mime};base64,{b64}"
        except Exception:
            pass

    fallback_b64 = EMBEDDED_BOOKINGS_ICON_B64 if stem == "bookings" else EMBEDDED_NAVIGATION_ICON_B64
    return f"data:image/jpeg;base64,{fallback_b64}"


def render_inline_icon_html(icon_name: str, size_px: int = 26, css_class: str = "inline-nav-icon") -> str:
    """Returns an inline HTML <img> tag for custom icons ('bookings' or 'navigation')."""
    uri = get_nav_icon_data_uri(icon_name)
    label = "My Bookings" if icon_name.strip().lower() == "bookings" else "Search & Book"
    return (
        f'<img src="{uri}" width="{size_px}" height="{size_px}" '
        f'class="{css_class}" alt="{label} Icon" />'
    )


def get_sky_phase_info(override_mode: str = "auto") -> dict:
    """Determines current time-of-day sky ambience ('sunrise', 'daylight', 'sunset', or 'night') in IST."""
    ist_tz = timezone(timedelta(hours=5, minutes=30))
    now_ist = datetime.now(ist_tz)
    time_str = now_ist.strftime("%I:%M %p IST")

    mode = (override_mode or "auto").strip().lower()
    if mode in ("sunrise", "daylight", "sunset", "night"):
        phase = mode
    else:
        hr = now_ist.hour
        mn = now_ist.minute
        if 5 <= hr < 12:
            phase = "sunrise"
        elif (12 <= hr < 16) or (hr == 16 and mn < 30):
            phase = "daylight"
        elif (hr == 16 and mn >= 30) or (17 <= hr < 20):
            phase = "sunset"
        else:
            phase = "night"

    meta = {
        "sunrise": {"label": "Sunrise", "emoji": "🌅"},
        "daylight": {"label": "Golden Day", "emoji": "🌤️"},
        "sunset": {"label": "Sunset", "emoji": "🌇"},
        "night": {"label": "Night", "emoji": "🌙"},
    }[phase]

    return {
        "phase": phase,
        "label": meta["label"],
        "emoji": meta["emoji"],
        "time_str": time_str,
    }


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
    """Renders the attached custom hero banner image with ambient motion, or an animated SVG fallback."""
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
            <img src="data:{mime};base64,{b64}" class="hero-banner-img hero-kenburns" alt="Sahapravas Banner" />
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
            <circle class="hero-sun-pulse" cx="495" cy="58" r="34" fill="#F97316" opacity="0.9"/>
            <path d="M0 190 Q140 110 290 155 T600 120 L600 220 L0 220 Z" fill="#0F766E" opacity="0.55"/>
            <path d="M120 220 Q280 125 440 170 T600 145 L600 220 Z" fill="#10B981" opacity="0.35"/>
            <path d="M180 220 Q340 175 600 182 L600 220 Z" fill="#0F172A" opacity="0.65"/>
            <path class="hero-road-dash" d="M235 206 Q380 185 570 194" stroke="#F8FAFC" stroke-width="3" stroke-dasharray="14 12" fill="none" opacity="0.85"/>
            <g class="hero-bus-float" transform="translate(360, 128)">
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
        {"From": "Sangli", "To": "Kolhapur", "Mode": "Train", "Service_Name": "01543 Miraj-KOP DEMU", "Departure": "10:15 AM", "Duration_Text": "1h 05m", "Duration_Mins": 65, "Frequency": "Daily", "Fare_INR": 35, "Boarding_Point": "Sangli Railway Station", "Seats_Available": "54 seats available"},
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


def activate_judge_demo_login() -> None:
    """One-click demo login for hackathon judges to skip OTP entry and unlock full access."""
    st.session_state.verified_member = True
    st.session_state.otp_sent = False
    st.session_state.user_profile = {
        "name": "Judge Demo (WCE)",
        "phone": "+91 98765 43210",
        "is_student": True,
        "college_name": "WCE Sangli",
        "college_id": "JUDGE-2026",
    }
    st.session_state.celebrate_toast = "⚡ Judge Demo Active! OTP skipped — all features unlocked."


def render_route_progress_vehicle_html(
    from_city: str,
    to_city: str,
    progress_val: float,
    ride_type: str = "Carpool",
    is_courier: bool = False,
) -> str:
    """Renders an animated highway track where a live vehicle icon moves along the GPS progress bar."""
    pct = int(min(100, max(5, round(float(progress_val) * 100))))
    is_bike = "bike" in str(ride_type).lower()
    if is_courier:
        badge_emoji = "📦"
        label_txt = "Parcel Express"
    elif is_bike:
        badge_emoji = "🛵"
        label_txt = "Bike Pool"
    else:
        badge_emoji = "🚗"
        label_txt = "Carpool"

    return f"""
    <div class="gps-route-track-card">
        <div class="gps-route-endpoints">
            <span>🟢 {from_city}</span>
            <span class="gps-route-mid-badge">{badge_emoji} {label_txt} • {pct}%</span>
            <span>🔵 {to_city}</span>
        </div>
        <div class="gps-road-rail">
            <div class="gps-road-filled" style="width: {pct}%;"></div>
            <div class="gps-vehicle-marker" style="left: calc({pct}% - 18px);">
                <div class="gps-radar-ring"></div>
                <span class="gps-vehicle-glyph">{badge_emoji}</span>
            </div>
        </div>
    </div>
    """


def trigger_confetti_burst() -> None:
    """Renders an animated SahaPravas Express Bus & Carpool convoy running from left to right across the screen."""
    seq = st.session_state.get("_vehicle_anim_seq", 0) + 1
    st.session_state["_vehicle_anim_seq"] = seq

    st.markdown(
        f"""
        <div class="sp-highway-overlay sp-anim-run-{seq}" aria-hidden="true">
            <div class="sp-highway-asphalt">
                <div class="sp-highway-dashes"></div>
            </div>

            <!-- Lead Vehicle: SahaPravas Express Bus -->
            <div class="sp-convoy-bus">
                <svg width="168" height="68" viewBox="0 0 180 74" xmlns="http://www.w3.org/2000/svg">
                    <!-- Speed Wind Streaks -->
                    <line x1="2" y1="22" x2="24" y2="22" stroke="#FDBA74" stroke-width="2.5" stroke-linecap="round"/>
                    <line x1="0" y1="34" x2="20" y2="34" stroke="#38BDF8" stroke-width="2.5" stroke-linecap="round"/>
                    <line x1="5" y1="46" x2="25" y2="46" stroke="#FDBA74" stroke-width="2.5" stroke-linecap="round"/>
                    <!-- Headlight Beam -->
                    <polygon points="154,38 180,26 180,54" fill="#FDE047" opacity="0.45"/>
                    <!-- Bus Body -->
                    <rect x="26" y="10" width="128" height="46" rx="11" fill="#F97316" stroke="#FFFFFF" stroke-width="2"/>
                    <rect x="26" y="36" width="128" height="12" fill="#0B2545"/>
                    <!-- Destination Header -->
                    <rect x="122" y="14" width="26" height="8" rx="3" fill="#0B2545"/>
                    <text x="135" y="20" font-size="6" font-weight="800" fill="#FDBA74" text-anchor="middle" font-family="sans-serif">EXPRESS</text>
                    <!-- Passenger Windows -->
                    <rect x="34" y="16" width="22" height="16" rx="4" fill="#E0F2FE"/>
                    <rect x="61" y="16" width="22" height="16" rx="4" fill="#E0F2FE"/>
                    <rect x="88" y="16" width="22" height="16" rx="4" fill="#E0F2FE"/>
                    <rect x="115" y="24" width="32" height="16" rx="4" fill="#BAE6FD"/>
                    <!-- Brand Stripe Text -->
                    <text x="80" y="45" font-size="8.5" font-weight="800" fill="#FFFFFF" text-anchor="middle" font-family="sans-serif">SAHAPRAVAS</text>
                    <!-- Front & Rear Lights -->
                    <circle cx="152" cy="43" r="3.5" fill="#FEF08A"/>
                    <rect x="25" y="40" width="3" height="7" rx="1.5" fill="#EF4444"/>
                    <!-- Spinning Wheels -->
                    <g class="sp-wheel-spin" style="transform-origin: 54px 56px;">
                        <circle cx="54" cy="56" r="10.5" fill="#0F172A" stroke="#FFFFFF" stroke-width="2"/>
                        <circle cx="54" cy="56" r="4.5" fill="#94A3B8"/>
                        <line x1="54" y1="47" x2="54" y2="65" stroke="#E2E8F0" stroke-width="1.5"/>
                        <line x1="45" y1="56" x2="63" y2="56" stroke="#E2E8F0" stroke-width="1.5"/>
                    </g>
                    <g class="sp-wheel-spin" style="transform-origin: 126px 56px;">
                        <circle cx="126" cy="56" r="10.5" fill="#0F172A" stroke="#FFFFFF" stroke-width="2"/>
                        <circle cx="126" cy="56" r="4.5" fill="#94A3B8"/>
                        <line x1="126" y1="47" x2="126" y2="65" stroke="#E2E8F0" stroke-width="1.5"/>
                        <line x1="117" y1="56" x2="135" y2="56" stroke="#E2E8F0" stroke-width="1.5"/>
                    </g>
                </svg>
            </div>

            <!-- Companion Vehicle: Verified Carpool Sedan -->
            <div class="sp-convoy-car">
                <svg width="118" height="54" viewBox="0 0 130 60" xmlns="http://www.w3.org/2000/svg">
                    <line x1="2" y1="28" x2="18" y2="28" stroke="#38BDF8" stroke-width="2.2" stroke-linecap="round"/>
                    <line x1="6" y1="36" x2="20" y2="36" stroke="#10B981" stroke-width="2.2" stroke-linecap="round"/>
                    <polygon points="108,33 128,24 128,44" fill="#FDE047" opacity="0.42"/>
                    <!-- Car Roof & Body -->
                    <path d="M34 24 L48 11 L82 11 L96 24 Z" fill="#0EA5E9" stroke="#FFFFFF" stroke-width="1.8"/>
                    <rect x="20" y="23" width="90" height="20" rx="8" fill="#0284C7" stroke="#FFFFFF" stroke-width="1.8"/>
                    <!-- Windows -->
                    <path d="M39 23 L50 14 L63 14 L63 23 Z" fill="#E0F2FE"/>
                    <path d="M67 14 L80 14 L90 23 L67 23 Z" fill="#E0F2FE"/>
                    <!-- Headlight -->
                    <circle cx="107" cy="33" r="3" fill="#FEF08A"/>
                    <!-- Spinning Wheels -->
                    <g class="sp-wheel-spin" style="transform-origin: 42px 44px;">
                        <circle cx="42" cy="44" r="9" fill="#0F172A" stroke="#FFFFFF" stroke-width="2"/>
                        <circle cx="42" cy="44" r="3.8" fill="#CBD5E1"/>
                        <line x1="42" y1="36" x2="42" y2="52" stroke="#F8FAFC" stroke-width="1.4"/>
                    </g>
                    <g class="sp-wheel-spin" style="transform-origin: 88px 44px;">
                        <circle cx="88" cy="44" r="9" fill="#0F172A" stroke="#FFFFFF" stroke-width="2"/>
                        <circle cx="88" cy="44" r="3.8" fill="#CBD5E1"/>
                        <line x1="88" y1="36" x2="88" y2="52" stroke="#F8FAFC" stroke-width="1.4"/>
                    </g>
                </svg>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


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