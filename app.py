import os
import re
import random
from urllib.parse import quote, quote_plus
from datetime import date, datetime, timedelta
import streamlit as st
import pandas as pd
import pydeck as pdk

# 1. Page Configuration
st.set_page_config(
    page_title="SahaPravas - Smart Commute, Courier & Explore",
    page_icon="🚀",
    layout="centered"
)

# 2. Custom Theme Styling & Smooth Animations
st.markdown(
    """
    <style>
    @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }

    @keyframes pulseRing {
        0% { transform: scale(0.85); box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.75); }
        70% { transform: scale(1); box-shadow: 0 0 0 9px rgba(16, 185, 129, 0); }
        100% { transform: scale(0.85); box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
    }

    @keyframes fadeSlideUp {
        from { opacity: 0; transform: translateY(8px); }
        to { opacity: 1; transform: translateY(0); }
    }

    @keyframes confettiFall {
        0% {
            transform: translateY(-10vh) rotate(0deg) scale(1);
            opacity: 1;
        }
        80% {
            opacity: 1;
        }
        100% {
            transform: translateY(105vh) rotate(720deg) scale(0.85);
            opacity: 0;
        }
    }

    .confetti-overlay {
        position: fixed;
        top: 0;
        left: 0;
        width: 100vw;
        height: 100vh;
        pointer-events: none;
        z-index: 9999;
        overflow: hidden;
    }

    .confetti-piece {
        position: absolute;
        top: -20px;
        border-radius: 3px;
        animation: confettiFall 3.1s cubic-bezier(0.25, 0.46, 0.45, 0.94) forwards;
    }

    .hero-banner {
        background: linear-gradient(120deg, #4F46E5, #0284C7, #0D9488, #4F46E5);
        background-size: 260% 260%;
        animation: gradientShift 9s ease infinite;
        padding: 1.25rem 1.4rem;
        border-radius: 16px;
        color: #FFFFFF;
        margin-bottom: 0.9rem;
        box-shadow: 0 10px 24px rgba(79, 70, 229, 0.22);
    }

    .hero-title {
        font-size: 1.65rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.02em;
        color: #FFFFFF;
    }

    .hero-sub {
        font-size: 0.92rem;
        margin: 0.3rem 0 0 0;
        color: rgba(255, 255, 255, 0.92);
    }

    .pill-badge {
        display: inline-block;
        padding: 0.2rem 0.65rem;
        border-radius: 999px;
        font-size: 0.76rem;
        font-weight: 700;
        letter-spacing: 0.02em;
        margin-right: 0.35rem;
    }

    .pill-bike { background: rgba(245, 158, 11, 0.18); color: #D97706; border: 1px solid rgba(245, 158, 11, 0.4); }
    .pill-car { background: rgba(99, 102, 241, 0.18); color: #4F46E5; border: 1px solid rgba(99, 102, 241, 0.4); }
    .pill-courier { background: rgba(16, 185, 129, 0.18); color: #059669; border: 1px solid rgba(16, 185, 129, 0.4); }
    .pill-verified { background: rgba(14, 165, 233, 0.16); color: #0284C7; border: 1px solid rgba(14, 165, 233, 0.35); }

    .bus-cap-banner {
        background: rgba(2, 132, 199, 0.10);
        border: 1px solid rgba(2, 132, 199, 0.35);
        color: #0369A1;
        padding: 0.55rem 0.85rem;
        border-radius: 10px;
        font-size: 0.86rem;
        font-weight: 600;
        margin: 0.45rem 0 0.75rem 0;
    }

    .live-indicator {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: rgba(16, 185, 129, 0.14);
        border: 1px solid rgba(16, 185, 129, 0.45);
        color: #059669;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 700;
    }

    .live-dot {
        width: 9px;
        height: 9px;
        border-radius: 50%;
        background-color: #10B981;
        animation: pulseRing 1.6s infinite;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 14px !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
        animation: fadeSlideUp 0.3s ease-out;
    }

    [data-testid="stVerticalBlockBorderWrapper"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(15, 23, 42, 0.08);
    }

    div.stButton > button {
        border-radius: 10px;
        font-weight: 600;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }

    div.stButton > button:hover {
        transform: translateY(-1px);
    }
    </style>
    """,
    unsafe_allow_html=True
)


def trigger_confetti_burst():
    """Renders a non-blocking CSS confetti & sparkle shower instead of balloons."""
    palette = ["#4F46E5", "#06B6D4", "#10B981", "#F59E0B", "#EC4899", "#8B5CF6", "#3B82F6"]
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


# 3. Load Public Transit Data (Buses + Trains) safely
@st.cache_data
def load_transit(csv_path="transit.csv"):
    required_cols = [
        "Mode", "From", "To", "Departure", "Service_Name",
        "Boarding_Point", "Duration_Text", "Duration_Mins", "Fare_INR", "Frequency"
    ]
    if not os.path.exists(csv_path):
        return pd.DataFrame(columns=required_cols)

    df = pd.read_csv(csv_path)
    if df.empty:
        return pd.DataFrame(columns=required_cols)

    df["Duration_Mins"] = pd.to_numeric(df["Duration_Mins"], errors="coerce").fillna(60).astype(int)
    df["Fare_INR"] = pd.to_numeric(df["Fare_INR"], errors="coerce").fillna(50).astype(int)
    return df


transit_df = load_transit()

# Standard local / MSRTC bus ticket fare fallbacks (in ₹)
LOCAL_BUS_FARES = {
    ("Sangli", "Miraj"): 25,
    ("Sangli", "Ichalkaranji"): 50,
    ("Sangli", "Kolhapur"): 85,
    ("Sangli", "Pune"): 360,
    ("Sangli", "Mumbai"): 600,
    ("Miraj", "Ichalkaranji"): 55,
    ("Miraj", "Kolhapur"): 95,
    ("Miraj", "Pune"): 360,
    ("Miraj", "Mumbai"): 600,
    ("Kolhapur", "Ichalkaranji"): 45,
    ("Kolhapur", "Pune"): 380,
    ("Kolhapur", "Mumbai"): 650,
    ("Ichalkaranji", "Pune"): 370,
    ("Ichalkaranji", "Mumbai"): 620,
    ("Pune", "Mumbai"): 350,
}


def get_local_bus_fare(from_city, to_city, df):
    """Returns the local bus ticket price cap for a given route from transit.csv or standard MSRTC fares."""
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


# 4. City Coordinates, Custom Map Pin Generator & Curated Explore Directory
CITY_COORDS = {
    "Sangli": (16.8524, 74.5815),
    "Miraj": (16.8270, 74.6435),
    "Kolhapur": (16.7050, 74.2433),
    "Ichalkaranji": (16.6912, 74.4605),
    "Pune": (18.5204, 73.8567),
    "Mumbai": (19.0760, 72.8777),
}


def make_pin_icon_data(fill_hex, inner_hex="#FFFFFF"):
    """Creates a crisp SVG teardrop map pin encoded as a data URI for PyDeck IconLayer."""
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">'
        f'<path d="M64 8C38.6 8 18 28.6 18 54c0 33.5 46 66 46 66s46-32.5 46-66C110 28.6 89.4 8 64 8z" '
        f'fill="{fill_hex}" stroke="#FFFFFF" stroke-width="6"/>'
        f'<circle cx="64" cy="52" r="18" fill="{inner_hex}"/>'
        f'</svg>'
    )
    return {
        "url": "data:image/svg+xml;charset=utf-8," + quote(svg),
        "width": 128,
        "height": 128,
        "anchorY": 128,
    }


CATEGORY_PIN_ICONS = {
    "Best Food": make_pin_icon_data("#EF4444"),        # Vibrant Red Pin
    "Places to Visit": make_pin_icon_data("#2563EB"),  # Royal Blue Pin
    "Hotels to Rest": make_pin_icon_data("#10B981"),   # Emerald Green Pin
}

EXPLORE_PLACES = {
    "Sangli": [
        {"name": "Ganpati Mandir, Sangli", "category": "Places to Visit", "tag": "Historic riverside temple & ghat", "lat": 16.8548, "lon": 74.5642},
        {"name": "Irwin Bridge & Krishna River Ghat", "category": "Places to Visit", "tag": "Scenic evening walk & sunset point", "lat": 16.8575, "lon": 74.5598},
        {"name": "Dandoba Hills Forest Reserve", "category": "Places to Visit", "tag": "Trekking & panoramic hilltop views", "lat": 16.9255, "lon": 74.6750},
        {"name": "Hotel Potoba (Vishrambag)", "category": "Best Food", "tag": "Popular Maharashtrian thali & snacks", "lat": 16.8452, "lon": 74.6015},
        {"name": "Natraj Annex & Bhel Chowk", "category": "Best Food", "tag": "Famous Sangli bhel, misal & street food", "lat": 16.8515, "lon": 74.5785},
        {"name": "Hotel Pai Prakash", "category": "Best Food", "tag": "Classic South Indian breakfast & filter coffee", "lat": 16.8530, "lon": 74.5762},
        {"name": "Hotel Ambassador Sangli", "category": "Hotels to Rest", "tag": "Comfortable family & business stay near ST Stand", "lat": 16.8540, "lon": 74.5790},
        {"name": "Hotel Pearl Sangli", "category": "Hotels to Rest", "tag": "Modern rooms on Sangli-Miraj Road", "lat": 16.8478, "lon": 74.5930},
    ],
    "Miraj": [
        {"name": "Miraj Junction Railway Heritage", "category": "Places to Visit", "tag": "Major Western Maharashtra rail hub", "lat": 16.8242, "lon": 74.6401},
        {"name": "Mira Saheb Dargah", "category": "Places to Visit", "tag": "Historic architectural landmark in Miraj", "lat": 16.8315, "lon": 74.6462},
        {"name": "Sitar Makers Lane (Miraj)", "category": "Places to Visit", "tag": "World-famous traditional string instrument craft", "lat": 16.8295, "lon": 74.6448},
        {"name": "Rahamatullah Restaurant", "category": "Best Food", "tag": "Iconic Mughlai & biryani spot near Mission Hospital", "lat": 16.8288, "lon": 74.6422},
        {"name": "Hotel Surya Pure Veg", "category": "Best Food", "tag": "Family dining in Vijay Nagar, Miraj", "lat": 16.8365, "lon": 74.6290},
        {"name": "Hotel Grand Miraj", "category": "Hotels to Rest", "tag": "Clean transit stay close to Miraj Junction", "lat": 16.8255, "lon": 74.6418},
    ],
    "Kolhapur": [
        {"name": "Shri Mahalaxmi (Ambabai) Temple", "category": "Places to Visit", "tag": "Ancient Shakti Peetha & heritage architecture", "lat": 16.6946, "lon": 74.2227},
        {"name": "Rankala Lake & Chowpatty", "category": "Places to Visit", "tag": "Lakeside promenade, boating & evening street food", "lat": 16.6914, "lon": 74.2108},
        {"name": "New Palace & Chhatrapati Shahu Museum", "category": "Places to Visit", "tag": "Royal palace museum & gardens", "lat": 16.7186, "lon": 74.2315},
        {"name": "Hotel Opal & Padma Guest House", "category": "Best Food", "tag": "Authentic Kolhapuri Tambda-Pandhra Rassa", "lat": 16.7018, "lon": 74.2375},
        {"name": "Phadtare Misal Center", "category": "Best Food", "tag": "Legendary spicy Kolhapuri misal pav", "lat": 16.6955, "lon": 74.2340},
        {"name": "Sayaji Hotel Kolhapur", "category": "Hotels to Rest", "tag": "Premium full-service stay near Pune-Bengaluru Hwy", "lat": 16.7062, "lon": 74.2575},
        {"name": "Hotel Pavilion Kolhapur", "category": "Hotels to Rest", "tag": "Central business hotel near Assembly Road", "lat": 16.7042, "lon": 74.2398},
    ],
    "Ichalkaranji": [
        {"name": "Panchganga River Ghat, Ichalkaranji", "category": "Places to Visit", "tag": "Peaceful riverside temple & morning walk", "lat": 16.6785, "lon": 74.4580},
        {"name": "Narsoba Wadi (Nearby Confluence)", "category": "Places to Visit", "tag": "Sacred Krishna-Panchganga sangam 12 km away", "lat": 16.6950, "lon": 74.5955},
        {"name": "BBQ by Sayaji & Moon Tree Cafe", "category": "Best Food", "tag": "Popular dining & cafe hangout in Ichalkaranji", "lat": 16.6935, "lon": 74.4620},
        {"name": "Hotel Status Inn Pure Veg", "category": "Best Food", "tag": "Top-rated vegetarian family restaurant", "lat": 16.6980, "lon": 74.4555},
        {"name": "Hotel Vrindavan Executive", "category": "Hotels to Rest", "tag": "Comfortable executive rooms for textile visitors", "lat": 16.6920, "lon": 74.4632},
    ],
    "Pune": [
        {"name": "Shaniwar Wada", "category": "Places to Visit", "tag": "18th-century Peshwa fortification in old Pune", "lat": 18.5195, "lon": 73.8553},
        {"name": "Sinhagad Fort", "category": "Places to Visit", "tag": "Hilltop fort trek & panoramic Sahyadri views", "lat": 18.3663, "lon": 73.7559},
        {"name": "Vaishali & Goodluck Cafe (FC Road)", "category": "Best Food", "tag": "Iconic Pune breakfast, bun maska & South Indian", "lat": 18.5222, "lon": 73.8414},
        {"name": "Bedekar Tea Stall (Narayan Peth)", "category": "Best Food", "tag": "Classic Puneri misal pav", "lat": 18.5152, "lon": 73.8495},
        {"name": "JW Marriott / Treebo Trend Deccan", "category": "Hotels to Rest", "tag": "Well-connected stays near Deccan & Swargate", "lat": 18.5180, "lon": 73.8425},
    ],
    "Mumbai": [
        {"name": "Gateway of India & Marine Drive", "category": "Places to Visit", "tag": "Iconic waterfront & Queen's Necklace promenade", "lat": 18.9220, "lon": 72.8347},
        {"name": "Chhatrapati Shivaji Maharaj Terminus", "category": "Places to Visit", "tag": "UNESCO World Heritage Gothic rail terminus", "lat": 18.9398, "lon": 72.8355},
        {"name": "Britannia & Co. / Bademiya (Fort)", "category": "Best Food", "tag": "Legendary berry pulao & late-night rolls", "lat": 18.9355, "lon": 72.8385},
        {"name": "Ashok Vada Pav (Dadar)", "category": "Best Food", "tag": "Famous Mumbai street vada pav near Kirti College", "lat": 19.0185, "lon": 72.8325},
        {"name": "The Taj Mahal Palace / Hotel Suba Palace", "category": "Hotels to Rest", "tag": "Colaba waterfront hospitality & business stays", "lat": 18.9217, "lon": 72.8332},
    ],
}

# 5. Session State Initialization
today_date = date.today()
tomorrow_date = today_date + timedelta(days=1)

if "verified_member" not in st.session_state:
    st.session_state.verified_member = False
if "user_profile" not in st.session_state:
    st.session_state.user_profile = None
if "otp_sent" not in st.session_state:
    st.session_state.otp_sent = False
if "demo_otp" not in st.session_state:
    st.session_state.demo_otp = "123456"

if "pools" not in st.session_state:
    st.session_state.pools = [
        {
            "id": "RIDE-101",
            "type": "Bike Pool",
            "driver": "Omkar Jadhav (WCE IT)",
            "phone": "+91 98230 45120",
            "verified": True,
            "from": "Sangli",
            "to": "Miraj",
            "date": today_date,
            "time": "08:30 AM",
            "vehicle": "Honda Shine 125 (Black) • MH-10-DQ-4821",
            "duration_mins": 18,
            "seats": 1,
            "price": 20,
            "pickup": "Vishrambag Chowk, Sangli",
            "drop": "Miraj Junction Railway Station",
            "accepts_courier": True
        },
        {
            "id": "RIDE-102",
            "type": "Bike Pool",
            "driver": "Pratiksha Shinde (WCE)",
            "phone": "+91 97641 88219",
            "verified": True,
            "from": "Sangli",
            "to": "Ichalkaranji",
            "date": tomorrow_date,
            "time": "09:00 AM",
            "vehicle": "TVS Jupiter (Grey) • MH-10-CX-1904",
            "duration_mins": 50,
            "seats": 1,
            "price": 45,
            "pickup": "Sangli ST Stand",
            "drop": "Ichalkaranji Main Bus Stand",
            "accepts_courier": True
        },
        {
            "id": "RIDE-103",
            "type": "Carpool",
            "driver": "Aarav Patil (WCE Alumni)",
            "phone": "+91 94220 71345",
            "verified": True,
            "from": "Sangli",
            "to": "Pune",
            "date": tomorrow_date,
            "time": "06:30 AM",
            "vehicle": "Maruti Swift (White) • MH-10-EC-7712",
            "duration_mins": 270,
            "seats": 3,
            "price": 320,
            "pickup": "Vishrambag Gate, Sangli",
            "drop": "Swargate / Wakad Junction, Pune",
            "accepts_courier": True
        },
        {
            "id": "RIDE-104",
            "type": "Carpool",
            "driver": "Sneha Kulkarni",
            "phone": "+91 98502 63910",
            "verified": True,
            "from": "Sangli",
            "to": "Kolhapur",
            "date": today_date,
            "time": "05:00 PM",
            "vehicle": "Hyundai i20 (Silver) • MH-09-FA-3318",
            "duration_mins": 60,
            "seats": 2,
            "price": 80,
            "pickup": "Sangli ST Stand",
            "drop": "Kolhapur CBS / Rankala",
            "accepts_courier": True
        }
    ]

if "booked_rides" not in st.session_state:
    st.session_state.booked_rides = {}

if "courier_bookings" not in st.session_state:
    st.session_state.courier_bookings = []

if "sos_alerts" not in st.session_state:
    st.session_state.sos_alerts = []

cities = ["Sangli", "Miraj", "Kolhapur", "Ichalkaranji", "Pune", "Mumbai"]

if "search_from" not in st.session_state:
    st.session_state.search_from = "Sangli"
if "search_to" not in st.session_state:
    st.session_state.search_to = "Miraj"
if "search_date" not in st.session_state:
    st.session_state.search_date = today_date

if "celebrate_toast" in st.session_state:
    trigger_confetti_burst()
    st.toast(st.session_state.pop("celebrate_toast"), icon="✨")


def format_travel_date(d):
    if isinstance(d, date):
        return d.strftime("%d %b %Y (%a)")
    return str(d)


def normalize_phone(raw_phone):
    digits = re.sub(r"\D", "", raw_phone)
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    if len(digits) == 10 and digits[0] in "6789":
        return f"+91 {digits[:5]} {digits[5:]}"
    return None


def compute_courier_fee(ride_price, parcel_tier):
    base = max(25, round(ride_price * 0.6))
    if parcel_tier.startswith("Small"):
        return base
    elif parcel_tier.startswith("Medium"):
        return base + 30
    return base + 80


# Realistic Checkout Payment Gateway Block (UPI, Card & NetBanking)
def render_payment_gateway_block(key_prefix, advance_amt):
    """Renders realistic UPI, Debit/Credit Card, and NetBanking inputs and returns (is_valid, summary_label, error_msg)."""
    pay_method = st.radio(
        "Select Payment Option:",
        ["UPI (GPay / PhonePe / Paytm)", "Debit / Credit Card", "NetBanking"],
        horizontal=True,
        key=f"{key_prefix}_pay_method"
    )

    if pay_method.startswith("UPI"):
        with st.container(border=True):
            u1, u2 = st.columns([1.2, 1.8])
            with u1:
                upi_app = st.selectbox(
                    "UPI App",
                    ["Google Pay", "PhonePe", "Paytm", "BHIM UPI"],
                    key=f"{key_prefix}_upi_app"
                )
            with u2:
                upi_id = st.text_input(
                    "Enter UPI ID",
                    value="",
                    placeholder="e.g., harsh@okaxis or 9823045120@ybl",
                    key=f"{key_prefix}_upi_id"
                )
            st.caption(f"📲 A collect request of **₹{advance_amt}** will be sent to your {upi_app} handle.")

        clean_upi = upi_id.strip()
        if not clean_upi or "@" not in clean_upi or len(clean_upi) < 5:
            return False, "", "Please enter a valid UPI ID (for example: name@okaxis)."
        return True, f"{upi_app} ({clean_upi})", ""

    elif pay_method.startswith("Debit"):
        with st.container(border=True):
            st.caption("💳 **Supported Cards:** Visa • Mastercard • RuPay  |  256-bit SSL Secured")
            card_name = st.text_input(
                "Cardholder Name",
                value="",
                placeholder="Name as printed on card",
                key=f"{key_prefix}_card_name"
            )
            card_num = st.text_input(
                "Card Number (16 Digits)",
                value="",
                max_chars=19,
                placeholder="4532 8910 2345 6789",
                key=f"{key_prefix}_card_num"
            )
            c_exp, c_cvv = st.columns(2)
            with c_exp:
                expiry = st.text_input(
                    "Expiry Date (MM/YY)",
                    value="",
                    max_chars=5,
                    placeholder="08/29",
                    key=f"{key_prefix}_card_exp"
                )
            with c_cvv:
                cvv = st.text_input(
                    "CVV",
                    value="",
                    max_chars=4,
                    type="password",
                    placeholder="•••",
                    key=f"{key_prefix}_card_cvv"
                )
            st.checkbox("Securely tokenize card for faster future checkouts", value=True, key=f"{key_prefix}_save_card")

        digits_only = re.sub(r"\D", "", card_num)
        exp_clean = expiry.strip()
        cvv_digits = re.sub(r"\D", "", cvv)

        if len(card_name.strip()) < 2:
            return False, "", "Please enter the cardholder's name."
        if len(digits_only) != 16:
            return False, "", "Please enter a valid 16-digit Debit or Credit card number."
        if not re.match(r"^(0[1-9]|1[0-2])/\d{2}$", exp_clean):
            return False, "", "Please enter a valid expiry date in MM/YY format (e.g., 08/29)."
        if len(cvv_digits) not in (3, 4):
            return False, "", "Please enter a valid 3- or 4-digit CVV."
        return True, f"Card ending •••• {digits_only[-4:]}", ""

    else:
        with st.container(border=True):
            st.caption("🏦 **Instant Bank Transfer** • NEFT / IMPS Direct Gateway")
            b1, b2 = st.columns([1.6, 1.4])
            with b1:
                bank_name = st.selectbox(
                    "Choose Your Bank",
                    [
                        "State Bank of India (SBI)",
                        "HDFC Bank",
                        "ICICI Bank",
                        "Axis Bank",
                        "Bank of Maharashtra",
                        "Kotak Mahindra Bank",
                        "Punjab National Bank (PNB)"
                    ],
                    key=f"{key_prefix}_nb_bank"
                )
            with b2:
                acc_type = st.selectbox(
                    "Account Type",
                    ["Savings Account", "Current Account"],
                    key=f"{key_prefix}_nb_type"
                )
            cust_id = st.text_input(
                "NetBanking User / Customer ID",
                value="",
                placeholder="Enter your Bank User ID",
                key=f"{key_prefix}_nb_user"
            )
            st.caption(f"🔒 Authorizing **₹{advance_amt}** debit from your {bank_name} {acc_type}.")

        if len(cust_id.strip()) < 4:
            return False, "", "Please enter a valid NetBanking User / Customer ID."
        return True, f"{bank_name} ({acc_type})", ""


def render_live_tracker_widget(
    item_key,
    from_city,
    to_city,
    pickup_loc,
    drop_loc,
    vehicle_info,
    ride_type,
    duration_mins,
    progress_val,
    on_ping_callback,
    sos_ride_obj=None,
    is_courier=False
):
    """Renders an interactive Live GPS Tracker card exclusively for a booked ride or sent courier."""
    start_lat, start_lon = CITY_COORDS.get(from_city, (16.8524, 74.5815))
    end_lat, end_lon = CITY_COORDS.get(to_city, (16.8270, 74.6435))
    prog = min(1.0, max(0.05, float(progress_val)))

    live_lat = start_lat + (end_lat - start_lat) * prog
    live_lon = start_lon + (end_lon - start_lon) * prog

    if prog < 0.25:
        status_label = f"Picked Up • Departed {pickup_loc}"
    elif prog < 0.75:
        status_label = f"In Transit • {from_city} → {to_city} Corridor"
    elif prog < 1.0:
        status_label = f"Arriving Soon • Near {drop_loc}"
    else:
        status_label = f"Delivered at {drop_loc} ✅" if is_courier else f"Arrived at {drop_loc} ✅"

    rem_mins = max(0, round(duration_mins * (1.0 - prog)))
    sim_speed = 0 if prog >= 1.0 else (42 if ride_type == "Bike Pool" else 58)

    st.markdown(
        f"""
        <div style="display:flex; justify-content:space-between; align-items:center; margin: 0.4rem 0 0.6rem 0;">
            <span class="live-indicator"><span class="live-dot"></span> LIVE GPS TRACKING</span>
            <span style="font-size:0.84rem; font-weight:600; color:#059669;">{status_label}</span>
        </div>
        """,
        unsafe_allow_html=True
    )

    m1, m2, m3 = st.columns(3)
    m1.metric("Progress", f"{int(prog * 100)}%")
    m2.metric("Live Speed", f"{sim_speed} km/h")
    m3.metric("Est. ETA", "Arrived" if rem_mins == 0 else f"{rem_mins} mins")

    st.progress(prog)

    pin_df = pd.DataFrame([
        {
            "lat": start_lat,
            "lon": start_lon,
            "name": f"Pickup: {pickup_loc}",
            "detail": f"Start • {from_city}",
            "icon_data": make_pin_icon_data("#10B981")
        },
        {
            "lat": live_lat,
            "lon": live_lon,
            "name": f"Live {ride_type}",
            "detail": f"{vehicle_info} • {int(prog * 100)}% complete",
            "icon_data": make_pin_icon_data("#EF4444")
        },
        {
            "lat": end_lat,
            "lon": end_lon,
            "name": f"Drop: {drop_loc}",
            "detail": f"Destination • {to_city}",
            "icon_data": make_pin_icon_data("#2563EB")
        },
    ])

    mid_lat = (start_lat + end_lat) / 2
    mid_lon = (start_lon + end_lon) / 2
    pin_layer = pdk.Layer(
        "IconLayer",
        data=pin_df,
        get_icon="icon_data",
        get_position=["lon", "lat"],
        get_size=4,
        size_scale=13,
        pickable=True,
    )
    st.pydeck_chart(
        pdk.Deck(
            map_style=None,
            initial_view_state=pdk.ViewState(latitude=mid_lat, longitude=mid_lon, zoom=9.5, pitch=0),
            layers=[pin_layer],
            tooltip={"html": "<b>{name}</b><br/>{detail}", "style": {"backgroundColor": "#0F172A", "color": "#FFFFFF"}}
        ),
        height=270
    )
    st.caption(
        f"🟢 **Pickup:** {pickup_loc}   |   🔴 **Live Vehicle:** `{vehicle_info}`   |   🔵 **Drop:** {drop_loc}"
    )

    ac1, ac2, ac3 = st.columns([1.35, 1.45, 1.1])
    with ac1:
        if st.button("📡 Refresh GPS (+20%)", key=f"gps_ping_{item_key}", use_container_width=True):
            on_ping_callback()
            st.rerun()
    with ac2:
        dir_url = (
            f"https://www.google.com/maps/dir/?api=1"
            f"&origin={quote_plus(pickup_loc + ', ' + from_city)}"
            f"&destination={quote_plus(drop_loc + ', ' + to_city)}"
        )
        st.link_button("🗺️ Google Maps Route", dir_url, use_container_width=True)
    with ac3:
        if st.button("🚨 SOS", key=f"gps_sos_{item_key}", type="primary", use_container_width=True):
            open_sos_modal(preset_ride=sos_ride_obj)


# 6. OTP Login Modal (Blank Full Name -> Phone Number -> OTP)
@st.dialog("🔐 OTP Login — SahaPravas")
def open_verification_modal(purpose="peer pooling"):
    st.write(f"Enter your **Full Name**, **Phone Number**, and **OTP** to continue with **{purpose}**.")
    st.caption(f"Prototype demo OTP: `{st.session_state.demo_otp}`")

    if st.button("⚡ Quick Judge Demo Login", use_container_width=True):
        st.session_state.user_profile = {
            "name": "Demo Commuter",
            "phone": "+91 98000 00000",
            "badge_label": "OTP Verified"
        }
        st.session_state.verified_member = True
        st.session_state.otp_sent = False
        st.rerun()

    st.divider()
    full_name = st.text_input("Full Name", value="", key="otp_full_name")
    phone_input = st.text_input("Phone Number", value="", key="otp_phone_input")

    if st.button("Send OTP", key="send_otp_btn"):
        formatted_phone = normalize_phone(phone_input)
        if not full_name.strip():
            st.error("Please enter your full name.")
        elif not formatted_phone:
            st.error("Please enter a valid 10-digit Indian phone number.")
        else:
            st.session_state.otp_sent = True
            st.success(f"OTP sent to {formatted_phone}. Demo OTP: `{st.session_state.demo_otp}`")

    if st.session_state.otp_sent:
        entered_otp = st.text_input("Enter OTP", value="", max_chars=6, key="otp_code_input")
        if st.button("Verify OTP & Login", type="primary", use_container_width=True):
            formatted_phone = normalize_phone(phone_input)
            if not full_name.strip() or not formatted_phone:
                st.error("Please enter your full name and a valid 10-digit phone number.")
            elif entered_otp.strip() == st.session_state.demo_otp:
                st.session_state.user_profile = {
                    "name": full_name.strip(),
                    "phone": formatted_phone,
                    "badge_label": "OTP Verified"
                }
                st.session_state.verified_member = True
                st.session_state.otp_sent = False
                st.rerun()
            else:
                st.error(f"Invalid OTP. Enter `{st.session_state.demo_otp}`.")


# 7A. Emergency SOS Modal Dialog
@st.dialog("🚨 Emergency SOS — Driver & Rider Safety")
def open_sos_modal(preset_ride=None):
    user_info = st.session_state.user_profile or {"name": "Commuter", "phone": "Not verified"}

    st.error("Trigger an immediate Police or Ambulance alert with your live vehicle & route details.")

    ride_options = [
        f"{p['id']} | {p['type']}: {p['from']} → {p['to']} ({p['vehicle']})"
        for p in st.session_state.pools
    ]
    default_idx = 0
    if preset_ride is not None:
        for i, p in enumerate(st.session_state.pools):
            if p["id"] == preset_ride["id"]:
                default_idx = i
                break

    selected_ride_label = st.selectbox("Select Active Car / Bike Pool:", ride_options, index=default_idx)
    selected_ride = st.session_state.pools[ride_options.index(selected_ride_label)]

    reason = st.selectbox(
        "Emergency Type:",
        [
            "Suspicious behavior / Safety threat",
            "Route deviation / Unsafe driving",
            "Courier parcel tamper / safety concern",
            "Road accident / Medical emergency",
            "Vehicle breakdown in isolated area"
        ]
    )
    emergency_contact = st.text_input("Trusted Contact Number (Optional)", value="")

    d1, d2 = st.columns(2)
    with d1:
        st.link_button("📞 Call Police (112)", "tel:112", use_container_width=True)
    with d2:
        st.link_button("📞 Call Ambulance (108)", "tel:108", use_container_width=True)

    st.divider()
    b1, b2, b3 = st.columns(3)
    triggered_service = None
    with b1:
        if st.button("🚓 Police (112)", type="primary", use_container_width=True):
            triggered_service = "Police Support (112 / Local PCR)"
    with b2:
        if st.button("🚑 Ambulance", type="primary", use_container_width=True):
            triggered_service = "Ambulance Response (108)"
    with b3:
        if st.button("🚨 Both", use_container_width=True):
            triggered_service = "Police (112) + Ambulance (108) Joint Dispatch"

    if triggered_service:
        sos_id = f"SOS-{random.randint(1000, 9999)}"
        timestamp = datetime.now().strftime("%I:%M %p")
        st.session_state.sos_alerts.insert(0, {
            "sos_id": sos_id,
            "time": timestamp,
            "service": triggered_service,
            "ride_type": selected_ride["type"],
            "route": f"{selected_ride['from']} → {selected_ride['to']}",
            "travel_date": format_travel_date(selected_ride["date"]),
            "vehicle": selected_ride["vehicle"],
            "reporter": f"{user_info['name']} ({user_info['phone']})",
            "reason": reason,
            "trusted_contact": emergency_contact.strip() or "Not provided"
        })
        st.rerun()


# 7B. 50% Advance Payment Modal Dialog (Seat Booking)
@st.dialog("💳 Confirm Seat & 50% Advance")
def open_payment_modal(ride_index):
    ride = st.session_state.pools[ride_index]
    total_fare = ride["price"]
    advance_amt = round(total_fare * 0.5)
    remaining_amt = total_fare - advance_amt

    st.markdown(f"### {ride['from']} → {ride['to']} ({ride['type']})")
    st.caption(f"Host: **{ride['driver']}** • 📅 {format_travel_date(ride['date'])} at {ride['time']}")
    st.caption(f"📍 {ride['pickup']}  →  🏁 {ride['drop']}")

    b1, b2, b3 = st.columns(3)
    b1.metric("Total Split", f"₹{total_fare}")
    b2.metric("Pay Now (50%)", f"₹{advance_amt}")
    b3.metric("At Pickup", f"₹{remaining_amt}")

    is_valid, method_label, err_msg = render_payment_gateway_block(
        key_prefix=f"seat_{ride['id']}",
        advance_amt=advance_amt
    )

    col_pay, col_cancel = st.columns([2, 1])
    with col_pay:
        if st.button(f"✅ Pay ₹{advance_amt} & Book Seat", type="primary", use_container_width=True):
            if not is_valid:
                st.error(err_msg)
            else:
                txn_id = f"SPG{random.randint(100000, 999999)}"
                st.session_state.pools[ride_index]["seats"] -= 1
                st.session_state.booked_rides[ride["id"]] = {
                    "txn_id": txn_id,
                    "booked_at": datetime.now().strftime("%d %b %Y, %I:%M %p"),
                    "advance_paid": advance_amt,
                    "balance_due": remaining_amt,
                    "method": method_label,
                    "track_progress": 0.25
                }
                st.session_state.celebrate_toast = f"Seat booked via {method_label}! Live GPS tracking unlocked in My Bookings."
                st.rerun()
    with col_cancel:
        if st.button("Cancel", use_container_width=True):
            st.rerun()


# 7C. Courier Dispatch & 50% Advance Modal Dialog
@st.dialog("📦 Confirm Courier & 50% Advance")
def open_courier_modal(ride_index, parcel_tier):
    ride = st.session_state.pools[ride_index]
    total_fee = compute_courier_fee(ride["price"], parcel_tier)
    advance_amt = round(total_fee * 0.5)
    remaining_amt = total_fee - advance_amt

    st.markdown(f"### 📦 {ride['from']} → {ride['to']} ({ride['type']})")
    st.caption(f"Carrier: **{ride['driver']}** • 📅 {format_travel_date(ride['date'])} at {ride['time']}")

    c1, c2 = st.columns(2)
    with c1:
        receiver_name = st.text_input("Receiver Full Name", value="")
        pickup_note = st.text_input("Pickup Location", value=ride["pickup"])
    with c2:
        receiver_phone = st.text_input("Receiver Phone Number", value="")
        drop_note = st.text_input("Drop Location", value=ride["drop"])

    parcel_desc = st.text_input("Package Contents (e.g., Lab journal, charger, lunch box)", value="")

    m1, m2, m3 = st.columns(3)
    m1.metric("Courier Fee", f"₹{total_fee}")
    m2.metric("Pay Now (50%)", f"₹{advance_amt}")
    m3.metric("On Delivery", f"₹{remaining_amt}")

    is_valid, method_label, err_msg = render_payment_gateway_block(
        key_prefix=f"courier_{ride['id']}",
        advance_amt=advance_amt
    )

    b_ok, b_cancel = st.columns([2, 1])
    with b_ok:
        if st.button(f"✅ Pay ₹{advance_amt} & Send Parcel", type="primary", use_container_width=True):
            if not receiver_name.strip() or not receiver_phone.strip() or not parcel_desc.strip():
                st.error("Please fill in receiver name, phone number, and package contents.")
            elif not is_valid:
                st.error(err_msg)
            else:
                tracking_id = f"CRG-{random.randint(10000, 99999)}"
                txn_id = f"SPG{random.randint(100000, 999999)}"
                st.session_state.courier_bookings.insert(0, {
                    "tracking_id": tracking_id,
                    "txn_id": txn_id,
                    "ride_id": ride["id"],
                    "carrier_name": ride["driver"],
                    "carrier_phone": ride["phone"],
                    "vehicle": ride["vehicle"],
                    "type": ride["type"],
                    "duration_mins": ride["duration_mins"],
                    "from": ride["from"],
                    "to": ride["to"],
                    "pickup": pickup_note.strip(),
                    "drop": drop_note.strip(),
                    "date": ride["date"],
                    "time": ride["time"],
                    "parcel_tier": parcel_tier,
                    "parcel_desc": parcel_desc.strip(),
                    "receiver_name": receiver_name.strip(),
                    "receiver_phone": receiver_phone.strip(),
                    "total_fee": total_fee,
                    "advance_paid": advance_amt,
                    "balance_due": remaining_amt,
                    "method": method_label,
                    "track_progress": 0.20
                })
                st.session_state.celebrate_toast = f"Courier {tracking_id} paid via {method_label}! Track it live in My Bookings."
                st.rerun()
    with b_cancel:
        if st.button("Cancel", use_container_width=True):
            st.rerun()


# 8. Animated Hero Banner & Clean Top Action Bar
st.markdown(
    """
    <div class="hero-banner">
        <div class="hero-title">🚀 SahaPravas</div>
        <p class="hero-sub">Bus • Train • Bike & Car Pool • Same-Day Peer Courier • City Explore</p>
    </div>
    """,
    unsafe_allow_html=True
)

profile = st.session_state.user_profile
status_text = (
    f"👋 Hi **{profile['name']}** (`{profile['phone']}`) • **{profile['badge_label']}**"
    if st.session_state.verified_member and profile
    else "✨ Browse routes & explore cities freely • OTP login when booking or sending"
)

bar_left, bar_mid, bar_right = st.columns([3.2, 1.25, 1.05])
with bar_left:
    st.caption(status_text)
with bar_mid:
    if st.button("🚨 Emergency SOS", type="primary", use_container_width=True):
        open_sos_modal()
with bar_right:
    if st.session_state.verified_member:
        if st.button("Sign Out", use_container_width=True):
            st.session_state.verified_member = False
            st.session_state.user_profile = None
            st.session_state.otp_sent = False
            st.rerun()
    else:
        if st.button("OTP Login", use_container_width=True):
            open_verification_modal(purpose="OTP login")

if st.session_state.sos_alerts:
    latest = st.session_state.sos_alerts[0]
    with st.container(border=True):
        st.error(
            f"🚨 **SOS DISPATCHED ({latest['sos_id']} • {latest['time']}) — {latest['service']}**\n\n"
            f"**Route:** {latest['ride_type']} ({latest['route']}) • **Vehicle:** `{latest['vehicle']}` • **Reason:** {latest['reason']}"
        )
        if st.button("✅ Dismiss Alert", key="dismiss_sos"):
            st.session_state.sos_alerts.pop(0)
            st.rerun()

# 9. Clean 6-Tab Navigation
total_my_items = len(st.session_state.booked_rides) + len(st.session_state.courier_bookings)
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🔍 Search & Book",
    "📦 Send Courier",
    "🛵 Offer Pool",
    "🧭 Explore",
    f"🎟️ My Bookings ({total_my_items})",
    "📋 Schedule"
])

# --- TAB 1: UNIFIED SEARCH & BOOK ---
with tab1:
    if "last_posted" in st.session_state:
        st.success(st.session_state.pop("last_posted"))

    col1, col2, col3 = st.columns([1.2, 1.2, 1.1])
    with col1:
        origin = st.selectbox("From", cities, index=cities.index(st.session_state.search_from))
        st.session_state.search_from = origin
    with col2:
        destination = st.selectbox("To", cities, index=cities.index(st.session_state.search_to))
        st.session_state.search_to = destination
    with col3:
        travel_date = st.date_input(
            "Travel Date",
            value=st.session_state.search_date,
            min_value=today_date,
            format="DD/MM/YYYY"
        )
        st.session_state.search_date = travel_date

    selected_date_str = format_travel_date(travel_date)

    if origin == destination:
        st.warning("Choose two different cities to compare routes.")
    else:
        route_transit = (
            transit_df[(transit_df["From"] == origin) & (transit_df["To"] == destination)]
            if not transit_df.empty
            else pd.DataFrame()
        )
        route_pools = [
            p for p in st.session_state.pools
            if p["from"] == origin and p["to"] == destination and p["date"] == travel_date
        ]

        all_options = []
        if not route_transit.empty:
            for _, r in route_transit.iterrows():
                all_options.append({
                    "label": f"{r['Mode']} ({r['Service_Name']})",
                    "fare": int(r["Fare_INR"]),
                    "mins": int(r["Duration_Mins"])
                })
        for p in route_pools:
            if p["seats"] > 0 or p["id"] in st.session_state.booked_rides:
                all_options.append({
                    "label": f"{p['type']} ({p['driver'].split()[0]})",
                    "fare": int(p["price"]),
                    "mins": int(p["duration_mins"])
                })

        if all_options:
            cheapest = min(all_options, key=lambda x: x["fare"])
            fastest = min(all_options, key=lambda x: x["mins"])
            m1, m2 = st.columns(2)
            m1.metric("💰 Cheapest", f"₹{cheapest['fare']}", cheapest["label"])
            m2.metric("⚡ Fastest", f"{fastest['mins']} mins", fastest["label"])

        # Public Transit
        st.markdown(f"#### 🚆🚌 Public Transit • {selected_date_str}")
        transit_filter = st.radio("Transit Mode:", ["All", "Train", "Bus"], horizontal=True, label_visibility="collapsed")

        if route_transit.empty:
            filtered_transit = pd.DataFrame()
        else:
            filtered_transit = (
                route_transit if transit_filter == "All"
                else route_transit[route_transit["Mode"] == transit_filter]
            )

        if filtered_transit.empty:
            st.info(f"No {transit_filter.lower()} routes listed yet for {origin} → {destination}.")
        else:
            for _, row in filtered_transit.iterrows():
                icon = "🚆" if row["Mode"] == "Train" else "🚌"
                with st.container(border=True):
                    c1, c2, c3 = st.columns([2.6, 1.9, 1])
                    c1.markdown(f"{icon} **{row['Departure']}** — {row['Service_Name']}")
                    c1.caption(f"📍 {row['Boarding_Point']}")
                    c2.markdown(f"⏱️ {row['Duration_Text']}")
                    c2.caption(f"🔄 {row['Frequency']}")
                    c3.markdown(f"### ₹{row['Fare_INR']}")

        # Peer-to-Peer Pooling
        st.markdown(f"#### 🛵🚗 Bike & Car Pools • {selected_date_str}")
        f_col1, f_col2 = st.columns([2, 1])
        with f_col1:
            pool_filter = st.radio("Pool Mode:", ["All", "Bike Pool", "Carpool"], horizontal=True, label_visibility="collapsed")
        with f_col2:
            only_verified = st.checkbox("Verified Only", value=False)

        shown_pools = 0
        for idx, ride in enumerate(st.session_state.pools):
            if ride["from"] == origin and ride["to"] == destination and ride["date"] == travel_date:
                if pool_filter != "All" and ride["type"] != pool_filter:
                    continue
                if only_verified and not ride["verified"]:
                    continue

                shown_pools += 1
                pill_cls = "pill-bike" if ride["type"] == "Bike Pool" else "pill-car"
                is_booked = ride["id"] in st.session_state.booked_rides
                adv_preview = round(ride["price"] * 0.5)
                vehicle_display = ride["vehicle"] if is_booked else ride["vehicle"].split("•")[0].strip()

                with st.container(border=True):
                    c1, c2, c3 = st.columns([2.6, 1.9, 1.4])
                    with c1:
                        st.markdown(
                            f"<span class='pill-badge {pill_cls}'>{ride['type']}</span>"
                            f"<span class='pill-badge pill-verified'>✓ Verified</span><br>"
                            f"**{ride['driver']}**",
                            unsafe_allow_html=True
                        )
                        st.caption(f"📍 {ride['pickup']} → 🏁 {ride['drop']}")
                    with c2:
                        st.markdown(f"⏰ **{ride['time']}** • ~{ride['duration_mins']}m")
                        st.caption(f"🚘 {vehicle_display} • 💺 {ride['seats']} left")
                    with c3:
                        st.markdown(f"### ₹{ride['price']}")
                        st.caption(f"50% Adv: ₹{adv_preview}")

                        if is_booked:
                            st.success("Booked ✅")
                        elif ride["seats"] > 0:
                            if st.button("Book Seat", key=f"book_pool_{idx}", type="primary", use_container_width=True):
                                if not st.session_state.verified_member:
                                    open_verification_modal(purpose="seat booking")
                                else:
                                    open_payment_modal(idx)
                        else:
                            st.error("Full")

        if shown_pools == 0:
            st.info(f"No pools listed for {origin} → {destination} on {selected_date_str}. Post yours in **Offer Pool**!")

# --- TAB 2: SEND COURIER ---
with tab2:
    st.markdown("#### 📦 Peer-to-Peer Courier via Active Car & Bike Pools")
    st.caption("Pick your route and parcel size—booked parcels unlock live GPS tracking in **My Bookings**.")

    cr_c1, cr_c2, cr_c3 = st.columns([1.1, 1.1, 1.2])
    with cr_c1:
        c_from = st.selectbox("Pickup City", cities, index=cities.index(st.session_state.search_from), key="courier_from")
    with cr_c2:
        c_to = st.selectbox("Drop City", cities, index=cities.index(st.session_state.search_to), key="courier_to")
    with cr_c3:
        c_date = st.date_input("Delivery Date", value=st.session_state.search_date, min_value=today_date, format="DD/MM/YYYY", key="courier_date")

    parcel_tier = st.radio(
        "Parcel Size:",
        [
            "Small (Documents / Envelope • ≤ 1 kg — Bike & Car)",
            "Medium (Backpack / Box • 1–5 kg — Bike & Car)",
            "Large (Suitcase / Carton • 5–12 kg — Carpool Only)"
        ],
        horizontal=False
    )

    if c_from == c_to:
        st.warning("Select two different cities for courier delivery.")
    else:
        matching_carriers = 0
        for idx, ride in enumerate(st.session_state.pools):
            if ride["from"] == c_from and ride["to"] == c_to and ride["date"] == c_date and ride.get("accepts_courier", True):
                if parcel_tier.startswith("Large") and ride["type"] == "Bike Pool":
                    continue

                matching_carriers += 1
                pill_cls = "pill-bike" if ride["type"] == "Bike Pool" else "pill-car"
                fee = compute_courier_fee(ride["price"], parcel_tier)
                adv_fee = round(fee * 0.5)
                vehicle_short = ride["vehicle"].split("•")[0].strip()

                with st.container(border=True):
                    k1, k2, k3 = st.columns([2.6, 1.9, 1.4])
                    with k1:
                        st.markdown(
                            f"<span class='pill-badge {pill_cls}'>{ride['type']}</span>"
                            f"<span class='pill-badge pill-courier'>📦 Courier Ready</span><br>"
                            f"**{ride['driver']}**",
                            unsafe_allow_html=True
                        )
                        st.caption(f"📍 **Pickup:** {ride['pickup']}")
                        st.caption(f"🏁 **Drop:** {ride['drop']}")
                    with k2:
                        st.markdown(f"⏰ **{ride['time']}**")
                        st.caption(f"📅 {format_travel_date(ride['date'])}")
                        st.caption(f"🚘 {vehicle_short} • ~{ride['duration_mins']}m")
                    with k3:
                        st.markdown(f"### ₹{fee}")
                        st.caption(f"50% Adv: ₹{adv_fee}")
                        if st.button("Send Parcel", key=f"send_courier_{idx}", type="primary", use_container_width=True):
                            if not st.session_state.verified_member:
                                open_verification_modal(purpose="sending a courier")
                            else:
                                open_courier_modal(idx, parcel_tier)

        if matching_carriers == 0:
            st.info(f"No matching carriers for **{c_from} → {c_to}** on **{format_travel_date(c_date)}**.")

# --- TAB 3: OFFER A BIKE OR CAR POOL ---
with tab3:
    st.markdown("#### 🛵 Offer a Bike Pool or Carpool")
    if not st.session_state.verified_member or not profile:
        st.info("Sign in with **OTP Login** to publish a ride and share fuel costs.")
        if st.button("🔐 OTP Login to Offer a Ride", type="primary"):
            open_verification_modal(purpose="offering a ride")
    else:
        # Route selection placed above form so the local bus ticket price cap updates dynamically
        rc_from, rc_to = st.columns(2)
        with rc_from:
            ride_from = st.selectbox("From City", cities, index=0, key="offer_from_city")
        with rc_to:
            ride_to = st.selectbox("To City", cities, index=2, key="offer_to_city")

        max_bus_fare = get_local_bus_fare(ride_from, ride_to, transit_df)
        min_allowed_fare = min(10, max_bus_fare)
        default_split_fare = min(40, max_bus_fare)

        if ride_from == ride_to:
            st.warning("Origin and destination cities cannot be the same.")
        else:
            st.markdown(
                f'<div class="bus-cap-banner">🚌 Local Bus Ticket Price Cap ({ride_from} → {ride_to}): '
                f'<b>₹{max_bus_fare}</b> — Your ride fuel split cannot exceed ₹{max_bus_fare}.</div>',
                unsafe_allow_html=True
            )

        with st.form("offer_pool_form", clear_on_submit=True):
            pool_type = st.radio("Ride Type", ["Bike Pool", "Carpool"], horizontal=True)

            r1_c1, r1_c2 = st.columns(2)
            with r1_c1:
                driver_name = st.text_input("Your Name", value=profile["name"])
            with r1_c2:
                driver_phone = st.text_input("Mobile Number", value=profile["phone"])

            col1, col2 = st.columns(2)
            with col1:
                pickup_point = st.text_input("Exact Pickup Location", value="")
                ride_date = st.date_input("Travel Date", value=today_date, min_value=today_date, format="DD/MM/YYYY")
            with col2:
                drop_point = st.text_input("Exact Drop Location", value="")
                ride_time = st.text_input("Departure Time (e.g., 05:30 PM)", value="")

            vehicle_name = st.text_input("Vehicle & Plate (e.g., Honda Activa • MH-10-AB-1234)", value="")

            col3, col4, col5 = st.columns(3)
            with col3:
                seats_avail = st.number_input("Seats (1 for Bike)", min_value=1, max_value=6, value=1)
            with col4:
                cost_split = st.number_input(
                    f"Fuel Split (Max ₹{max_bus_fare})",
                    min_value=min_allowed_fare,
                    max_value=max_bus_fare,
                    value=default_split_fare,
                    step=5
                )
            with col5:
                est_mins = st.number_input("Duration (mins)", min_value=10, max_value=720, value=30, step=5)

            accepts_courier = st.checkbox("📦 Accept small Courier parcels on this route", value=True)
            submitted = st.form_submit_button("🚀 Publish Ride", type="primary", use_container_width=True)

            if submitted:
                if not driver_name or not driver_phone or not vehicle_name or not ride_time or not pickup_point or not drop_point:
                    st.error("Please fill in all fields including pickup and drop locations.")
                elif ride_from == ride_to:
                    st.error("Origin and destination cities cannot be the same.")
                elif int(cost_split) > max_bus_fare:
                    st.error(f"Ride price (₹{int(cost_split)}) cannot exceed the local bus ticket price (₹{max_bus_fare}) for {ride_from} → {ride_to}.")
                elif pool_type == "Bike Pool" and seats_avail > 1:
                    st.warning("Bike Pool allows a maximum of 1 pillion seat.")
                else:
                    new_id = f"RIDE-{random.randint(200, 999)}"
                    st.session_state.pools.append({
                        "id": new_id,
                        "type": pool_type,
                        "driver": driver_name,
                        "phone": driver_phone,
                        "verified": True,
                        "from": ride_from,
                        "to": ride_to,
                        "date": ride_date,
                        "time": ride_time,
                        "vehicle": vehicle_name,
                        "duration_mins": int(est_mins),
                        "seats": int(seats_avail),
                        "price": int(cost_split),
                        "pickup": pickup_point,
                        "drop": drop_point,
                        "accepts_courier": accepts_courier
                    })
                    st.session_state.search_from = ride_from
                    st.session_state.search_to = ride_to
                    st.session_state.search_date = ride_date
                    st.session_state.last_posted = (
                        f"{pool_type} posted for {ride_from} → {ride_to} at ₹{int(cost_split)} "
                        f"(within ₹{max_bus_fare} bus fare limit)!"
                    )
                    st.rerun()

# --- TAB 4: EXPLORE (COLORFUL LOCATION PINS + GOOGLE MAPS DIRECTIONS) ---
with tab4:
    st.markdown("#### 🧭 Explore Best Food, Places to Visit & Hotels")

    ex_col1, ex_col2 = st.columns([1.2, 1.8])
    with ex_col1:
        explore_city = st.selectbox("Select City:", cities, index=0, key="explore_city_select")
    with ex_col2:
        explore_cat = st.radio(
            "Category:",
            ["All", "Best Food", "Places to Visit", "Hotels to Rest"],
            horizontal=True
        )

    city_places = EXPLORE_PLACES.get(explore_city, [])
    filtered_places = (
        city_places if explore_cat == "All"
        else [p for p in city_places if p["category"] == explore_cat]
    )

    q_food = quote_plus(f"best restaurants and street food in {explore_city}")
    q_visit = quote_plus(f"top tourist places to visit in {explore_city}")
    q_hotels = quote_plus(f"best hotels to stay in {explore_city}")

    g1, g2, g3 = st.columns(3)
    with g1:
        st.link_button("🍽️ Food on Google Maps", f"https://www.google.com/maps/search/?api=1&query={q_food}", use_container_width=True)
    with g2:
        st.link_button("🏛️ Places on Google Maps", f"https://www.google.com/maps/search/?api=1&query={q_visit}", use_container_width=True)
    with g3:
        st.link_button("🏨 Hotels on Google Maps", f"https://www.google.com/maps/search/?api=1&query={q_hotels}", use_container_width=True)

    if filtered_places:
        pin_rows = []
        for p in filtered_places:
            pin_rows.append({
                "lat": p["lat"],
                "lon": p["lon"],
                "name": p["name"],
                "category": p["category"],
                "tag": p["tag"],
                "icon_data": CATEGORY_PIN_ICONS.get(p["category"], CATEGORY_PIN_ICONS["Best Food"]),
            })

        pin_df = pd.DataFrame(pin_rows)
        center_lat, center_lon = CITY_COORDS.get(explore_city, (16.8524, 74.5815))

        explore_pin_layer = pdk.Layer(
            "IconLayer",
            data=pin_df,
            get_icon="icon_data",
            get_position=["lon", "lat"],
            get_size=4,
            size_scale=13,
            pickable=True,
        )

        st.pydeck_chart(
            pdk.Deck(
                map_style=None,
                initial_view_state=pdk.ViewState(
                    latitude=center_lat,
                    longitude=center_lon,
                    zoom=11.8,
                    pitch=0
                ),
                layers=[explore_pin_layer],
                tooltip={
                    "html": "<b>📍 {name}</b><br/><span>{category}</span><br/><i>{tag}</i>",
                    "style": {"backgroundColor": "#0F172A", "color": "#FFFFFF", "borderRadius": "8px"}
                }
            ),
            height=360
        )
        st.caption("📍 **Pin Legend:** 🔴 Red Pin = Best Food   |   🔵 Blue Pin = Places to Visit   |   🟢 Green Pin = Hotels to Rest *(Hover any pin for details)*")

        for p in filtered_places:
            cat_icon = (
                "🍽️" if p["category"] == "Best Food"
                else ("🏛️" if p["category"] == "Places to Visit" else "🏨")
            )
            dest_query = quote_plus(f"{p['name']}, {explore_city}, Maharashtra")
            maps_place_url = f"https://www.google.com/maps/search/?api=1&query={dest_query}"
            maps_dir_url = f"https://www.google.com/maps/dir/?api=1&destination={dest_query}"

            with st.container(border=True):
                pc1, pc2, pc3 = st.columns([2.6, 1.15, 1.25])
                with pc1:
                    st.markdown(f"{cat_icon} **{p['name']}**")
                    st.caption(f"{p['category']} • {p['tag']}")
                with pc2:
                    st.link_button("📍 Map", maps_place_url, use_container_width=True)
                with pc3:
                    st.link_button("🧭 Directions", maps_dir_url, use_container_width=True)

# --- TAB 5: MY BOOKINGS & EXCLUSIVE LIVE TRACKING ---
with tab5:
    has_rides = bool(st.session_state.booked_rides)
    has_couriers = bool(st.session_state.courier_bookings)

    if not has_rides and not has_couriers:
        with st.container(border=True):
            st.markdown("### 🎟️ No Active Rides or Sent Couriers Yet")
            st.write(
                "Once you **Book a Seat** in *Search & Book* or **Send a Parcel** in *Send Courier*, "
                "your confirmed receipts, unlocked contacts, and **Live GPS Tracking** will appear right here."
            )
    else:
        st.markdown("#### 🛵🚗 My Booked Rides & Live Tracking")
        if not has_rides:
            st.caption("No booked Car or Bike Pools yet.")
        else:
            booked_list = [r for r in st.session_state.pools if r["id"] in st.session_state.booked_rides]
            for idx_b, ride in enumerate(booked_list):
                receipt = st.session_state.booked_rides[ride["id"]]
                pill_cls = "pill-bike" if ride["type"] == "Bike Pool" else "pill-car"

                with st.container(border=True):
                    b1, b2 = st.columns([2.5, 1.5])
                    with b1:
                        st.markdown(
                            f"<span class='pill-badge {pill_cls}'>{ride['type']}</span>"
                            f"<span class='pill-badge pill-verified'>Txn: {receipt['txn_id']}</span><br>"
                            f"**{ride['from']} → {ride['to']}** • 📅 {format_travel_date(ride['date'])} at {ride['time']}",
                            unsafe_allow_html=True
                        )
                        st.caption(f"👤 **{ride['driver']}** • 📞 `{ride['phone']}` • 🚘 `{ride['vehicle']}`")
                        st.caption(f"💳 Paid via **{receipt['method']}**")
                    with b2:
                        st.markdown(f"**Paid: ₹{receipt['advance_paid']}** | Due: ₹{receipt['balance_due']}")
                        st.caption(f"📍 {ride['pickup']} → 🏁 {ride['drop']}")

                    with st.expander("🛰️ Live GPS Track This Ride", expanded=(idx_b == 0)):
                        def bump_ride_gps(rid=ride["id"]):
                            cur = st.session_state.booked_rides[rid].get("track_progress", 0.25)
                            nxt = round(cur + 0.20, 2)
                            st.session_state.booked_rides[rid]["track_progress"] = 0.20 if nxt > 1.0 else nxt

                        render_live_tracker_widget(
                            item_key=f"ride_{ride['id']}",
                            from_city=ride["from"],
                            to_city=ride["to"],
                            pickup_loc=ride["pickup"],
                            drop_loc=ride["drop"],
                            vehicle_info=ride["vehicle"],
                            ride_type=ride["type"],
                            duration_mins=ride["duration_mins"],
                            progress_val=receipt.get("track_progress", 0.25),
                            on_ping_callback=bump_ride_gps,
                            sos_ride_obj=ride,
                            is_courier=False
                        )

        st.markdown("---")

        st.markdown("#### 📦 My Sent Couriers & Live Tracking")
        if not has_couriers:
            st.caption("You haven't sent any courier parcels yet.")
        else:
            for c_idx, cb in enumerate(st.session_state.courier_bookings):
                pill_cls = "pill-bike" if cb["type"] == "Bike Pool" else "pill-car"
                parent_ride = next((x for x in st.session_state.pools if x["id"] == cb["ride_id"]), None)

                with st.container(border=True):
                    c1, c2 = st.columns([2.5, 1.5])
                    with c1:
                        st.markdown(
                            f"<span class='pill-badge pill-courier'>📦 {cb['tracking_id']}</span>"
                            f"<span class='pill-badge {pill_cls}'>Via {cb['type']}</span><br>"
                            f"**{cb['parcel_desc']}** ({cb['from']} → {cb['to']})",
                            unsafe_allow_html=True
                        )
                        st.caption(
                            f"👤 Carrier: **{cb['carrier_name']}** (`{cb['carrier_phone']}`) • "
                            f"🎯 Receiver: **{cb['receiver_name']}** (`{cb['receiver_phone']}`)"
                        )
                        st.caption(f"💳 Paid via **{cb.get('method', 'UPI')}**")
                    with c2:
                        st.markdown(f"**Paid: ₹{cb['advance_paid']}** | Due: ₹{cb['balance_due']}")
                        st.caption(f"📍 {cb['pickup']} → 🏁 {cb['drop']}")

                    with st.expander("🛰️ Live GPS Track This Courier", expanded=(c_idx == 0)):
                        def bump_courier_gps(index=c_idx):
                            cur = st.session_state.courier_bookings[index].get("track_progress", 0.20)
                            nxt = round(cur + 0.20, 2)
                            st.session_state.courier_bookings[index]["track_progress"] = 0.20 if nxt > 1.0 else nxt

                        render_live_tracker_widget(
                            item_key=f"courier_{cb['tracking_id']}",
                            from_city=cb["from"],
                            to_city=cb["to"],
                            pickup_loc=cb["pickup"],
                            drop_loc=cb["drop"],
                            vehicle_info=cb["vehicle"],
                            ride_type=cb["type"],
                            duration_mins=cb.get("duration_mins", 30),
                            progress_val=cb.get("track_progress", 0.20),
                            on_ping_callback=bump_courier_gps,
                            sos_ride_obj=parent_ride,
                            is_courier=True
                        )

# --- TAB 6: COMPLETE SCHEDULE TABLE ---
with tab6:
    st.markdown("#### 📋 All Listed MSRTC Buses & Trains")
    if transit_df.empty:
        st.info("No bus or train schedule rows loaded yet.")
    else:
        display_df = transit_df.drop(columns=["Duration_Mins"], errors="ignore")
        st.dataframe(display_df, hide_index=True, use_container_width=True)