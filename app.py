"""SahaPravas — Smart Commute, Courier & Explore (Main Streamlit Entry Point)."""

import random
from datetime import date, timedelta
from urllib.parse import quote_plus

import pandas as pd
import pydeck as pdk
import streamlit as st

from data import (
    CITIES,
    CITY_COORDS,
    EXPLORE_PLACES,
    IRCTC_BOOKING_URL,
    MSRTC_BOOKING_URL,
    TERMS_AND_CONDITIONS_SECTIONS,
)
from helpers import (
    CATEGORY_PIN_ICONS,
    build_maps_route_url,
    compute_courier_fee,
    find_logo_path,
    format_travel_date,
    get_local_bus_fare,
    init_session_state,
    load_custom_css,
    load_transit,
    make_pin_icon_data,
    parse_time_to_minutes,
    render_brand_logo_html,
    reset_demo_state,
    trigger_confetti_burst,
)
from modals import (
    open_courier_modal,
    open_payment_modal,
    open_receipt_modal,
    open_sos_modal,
    open_student_id_modal,
    open_terms_modal,
    open_verification_modal,
)

# 1. Page Configuration (Uses attached Sahapravas logo as browser tab favicon)
logo_file = find_logo_path()
st.set_page_config(
    page_title="SahaPravas - Plan • Travel • Explore • Stay • Stay Safe",
    page_icon=logo_file if logo_file else "🧭",
    layout="centered",
)

if logo_file:
    st.logo(logo_file)

# 2. Load External Styles & Initialize State
load_custom_css("style.css")
today_date = date.today()
tomorrow_date = today_date + timedelta(days=1)
init_session_state(today_date)
transit_df = load_transit()

if "celebrate_toast" in st.session_state:
    trigger_confetti_burst()
    st.toast(st.session_state.pop("celebrate_toast"), icon="✨")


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
    is_courier=False,
):
    """Renders an interactive Live GPS Tracker card for a booked ride or sent courier."""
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
        unsafe_allow_html=True,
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
            "icon_data": make_pin_icon_data("#10B981"),
        },
        {
            "lat": live_lat,
            "lon": live_lon,
            "name": f"Live {ride_type}",
            "detail": f"{vehicle_info} • {int(prog * 100)}% complete",
            "icon_data": make_pin_icon_data("#EF4444"),
        },
        {
            "lat": end_lat,
            "lon": end_lon,
            "name": f"Drop: {drop_loc}",
            "detail": f"Destination • {to_city}",
            "icon_data": make_pin_icon_data("#2563EB"),
        },
    ])

    route_paths_df = pd.DataFrame([
        {"path": [[start_lon, start_lat], [live_lon, live_lat]], "color": [16, 185, 129]},
        {"path": [[live_lon, live_lat], [end_lon, end_lat]], "color": [11, 37, 69]},
    ])

    mid_lat = (start_lat + end_lat) / 2
    mid_lon = (start_lon + end_lon) / 2
    path_layer = pdk.Layer(
        "PathLayer",
        data=route_paths_df,
        get_path="path",
        get_color="color",
        width_scale=20,
        width_min_pixels=3,
    )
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
            layers=[path_layer, pin_layer],
            tooltip={"html": "<b>{name}</b><br/>{detail}", "style": {"backgroundColor": "#0F172A", "color": "#FFFFFF"}},
        ),
        height=270,
        width="stretch",
    )
    st.caption(
        f"🟢 **Pickup:** {pickup_loc}   |   🔴 **Live Vehicle:** `{vehicle_info}`   |   🔵 **Drop:** {drop_loc}"
    )

    ac1, ac2, ac3 = st.columns([1.35, 1.45, 1.1])
    with ac1:
        if st.button("📡 Refresh GPS (+20%)", key=f"gps_ping_{item_key}", width="stretch"):
            on_ping_callback()
            st.rerun()
    with ac2:
        dir_url = build_maps_route_url(pickup_loc, from_city, drop_loc, to_city)
        st.link_button("🗺️ Google Maps Route", dir_url, width="stretch")
    with ac3:
        if st.button("🚨 SOS", key=f"gps_sos_{item_key}", type="primary", width="stretch"):
            open_sos_modal(preset_ride=sos_ride_obj)


# 3. Animated Hero Banner with Attached Sahapravas Logo & Top Action Bar
hero_logo_html = render_brand_logo_html(size_px=80, css_class="hero-logo-img")
st.markdown(
    f"""
    <div class="hero-banner">
        <div class="hero-flex">
            {hero_logo_html}
            <div>
                <div class="hero-title">SahaPravas</div>
                <p class="hero-sub">Plan • Travel • Explore • Stay • Stay Safe</p>
                <p class="hero-sub-secondary">MSRTC Bus • Indian Railways • Bike & Car Pool • Peer Courier</p>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

profile = st.session_state.user_profile
status_text = (
    f"👋 Hi **{profile['name']}** (`{profile['phone']}`) • **{profile['badge_label']}**"
    if st.session_state.verified_member and profile
    else "✨ Browse routes freely • OTP & College ID verification available for booking or pooling"
)

if st.session_state.verified_member and profile and not profile.get("is_student", False):
    bar_left, bar_clg, bar_reset, bar_sos, bar_auth = st.columns([2.25, 1.15, 0.85, 1.15, 0.95])
    with bar_left:
        st.caption(status_text)
    with bar_clg:
        if st.button("🎓 Verify Clg ID", help="Verify your College Student ID", width="stretch"):
            open_student_id_modal()
    with bar_reset:
        if st.button("↺ Reset", help="Reset demo rides, bookings & alerts", width="stretch"):
            reset_demo_state(today_date)
            st.toast("Demo data reset!", icon="↺")
            st.rerun()
    with bar_sos:
        if st.button("🚨 SOS", type="primary", width="stretch"):
            open_sos_modal()
    with bar_auth:
        if st.button("Sign Out", width="stretch"):
            st.session_state.verified_member = False
            st.session_state.user_profile = None
            st.session_state.otp_sent = False
            st.rerun()
else:
    bar_left, bar_reset, bar_sos, bar_auth = st.columns([2.75, 0.9, 1.25, 1.1])
    with bar_left:
        st.caption(status_text)
    with bar_reset:
        if st.button("↺ Reset", help="Reset demo rides, bookings & alerts", width="stretch"):
            reset_demo_state(today_date)
            st.toast("Demo data reset!", icon="↺")
            st.rerun()
    with bar_sos:
        if st.button("🚨 Emergency SOS", type="primary", width="stretch"):
            open_sos_modal()
    with bar_auth:
        if st.session_state.verified_member:
            if st.button("Sign Out", width="stretch"):
                st.session_state.verified_member = False
                st.session_state.user_profile = None
                st.session_state.otp_sent = False
                st.rerun()
        else:
            if st.button("OTP / Clg ID", width="stretch"):
                open_verification_modal(purpose="OTP & College ID login")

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

# 4. 6-Tab Navigation
total_my_items = len(st.session_state.booked_rides) + len(st.session_state.courier_bookings)
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🔍 Search & Book",
    "📦 Send Courier",
    "🛵 Offer Pool",
    "🧭 Explore",
    f"🎟️ My Bookings ({total_my_items})",
    "📋 Schedule",
])

# --- TAB 1: UNIFIED SEARCH & BOOK ---
with tab1:
    if "last_posted" in st.session_state:
        st.success(st.session_state.pop("last_posted"))

    col1, col_swap, col2, col3 = st.columns([1.2, 0.35, 1.2, 1.1])
    with col1:
        origin = st.selectbox("From", CITIES, index=CITIES.index(st.session_state.search_from))
        st.session_state.search_from = origin
    with col_swap:
        st.markdown("<div style='height:1.72rem;'></div>", unsafe_allow_html=True)
        if st.button("⇄", key="swap_search", help="Swap From and To cities", width="stretch"):
            st.session_state.search_from, st.session_state.search_to = (
                st.session_state.search_to,
                st.session_state.search_from,
            )
            st.rerun()
    with col2:
        destination = st.selectbox("To", CITIES, index=CITIES.index(st.session_state.search_to))
        st.session_state.search_to = destination
    with col3:
        travel_date = st.date_input(
            "Travel Date",
            value=st.session_state.search_date,
            min_value=today_date,
            format="DD/MM/YYYY",
        )
        st.session_state.search_date = travel_date

    # Quick Popular Route Shortcuts
    qc1, qc2, qc3, qc4 = st.columns(4)
    quick_routes = [
        ("Sangli → Miraj", "Sangli", "Miraj", today_date),
        ("Sangli → Kolhapur", "Sangli", "Kolhapur", today_date),
        ("Sangli → Pune", "Sangli", "Pune", tomorrow_date),
        ("Sangli → Ichalkaranji", "Sangli", "Ichalkaranji", tomorrow_date),
    ]
    for q_col, (q_label, q_from, q_to, q_date) in zip([qc1, qc2, qc3, qc4], quick_routes):
        with q_col:
            if st.button(q_label, key=f"quick_{q_from}_{q_to}", width="stretch"):
                st.session_state.search_from = q_from
                st.session_state.search_to = q_to
                st.session_state.search_date = q_date
                st.rerun()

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
                    "mins": int(r["Duration_Mins"]),
                })
        for p in route_pools:
            if p["seats"] > 0 or p["id"] in st.session_state.booked_rides:
                all_options.append({
                    "label": f"{p['type']} ({p['driver'].split()[0]})",
                    "fare": int(p["price"]),
                    "mins": int(p["duration_mins"]),
                })

        if all_options:
            cheapest = min(all_options, key=lambda x: x["fare"])
            fastest = min(all_options, key=lambda x: x["mins"])
            m1, m2 = st.columns(2)
            m1.metric("💰 Cheapest", f"₹{cheapest['fare']}", cheapest["label"])
            m2.metric("⚡ Fastest", f"{fastest['mins']} mins", fastest["label"])

        # Public Transit (Timings + Seat Availability + Official MSRTC / IRCTC Booking Hyperlinks)
        st.markdown(f"#### 🚆🚌 Public Transit • {selected_date_str}")
        pt_col1, pt_col2, pt_col3 = st.columns([1.4, 1.3, 1.3])
        with pt_col1:
            transit_filter = st.radio("Transit Mode:", ["All", "Train", "Bus"], horizontal=True, label_visibility="collapsed")
        with pt_col2:
            st.link_button("🚌 Official MSRTC Booking ↗", MSRTC_BOOKING_URL, width="stretch")
        with pt_col3:
            st.link_button("🚆 Official IRCTC Booking ↗", IRCTC_BOOKING_URL, width="stretch")

        filtered_transit = (
            pd.DataFrame() if route_transit.empty
            else (route_transit if transit_filter == "All" else route_transit[route_transit["Mode"] == transit_filter])
        )

        if filtered_transit.empty:
            st.info(f"No {transit_filter.lower()} routes listed yet for {origin} → {destination}. Use the official MSRTC / IRCTC buttons above to check live schedules.")
        else:
            for _, row in filtered_transit.iterrows():
                is_train = str(row["Mode"]).strip().lower() == "train"
                icon = "🚆" if is_train else "🚌"
                booking_url = IRCTC_BOOKING_URL if is_train else MSRTC_BOOKING_URL
                book_btn_text = "🎫 Book IRCTC ↗" if is_train else "🎫 Book MSRTC ↗"
                seats_label = str(row.get("Seats_Available", "24 seats available"))
                low_seats = any(k in seats_label.lower() for k in ["rac", "wl", "8 ", "9 ", "limited"])
                seat_pill_cls = "pill-seats-low" if low_seats else "pill-seats"

                with st.container(border=True):
                    c1, c2, c3 = st.columns([2.5, 1.85, 1.35])
                    with c1:
                        st.markdown(f"{icon} **{row['Departure']}** — {row['Service_Name']}")
                        st.caption(f"📍 {row['Boarding_Point']}")
                    with c2:
                        st.markdown(f"⏱️ {row['Duration_Text']} • 🔄 {row['Frequency']}")
                        st.markdown(
                            f"<span class='pill-badge {seat_pill_cls}'>💺 {seats_label}</span>",
                            unsafe_allow_html=True,
                        )
                    with c3:
                        st.markdown(f"### ₹{row['Fare_INR']}")
                        st.link_button(book_btn_text, booking_url, width="stretch")

        # Peer-to-Peer Pooling
        st.markdown(f"#### 🛵🚗 Bike & Car Pools • {selected_date_str}")
        f_col1, f_col2, f_col3, f_col4 = st.columns([1.65, 0.85, 0.95, 1.0])
        with f_col1:
            pool_filter = st.radio("Pool Mode:", ["All", "Bike Pool", "Carpool"], horizontal=True, label_visibility="collapsed")
        with f_col2:
            only_verified = st.checkbox("Verified", value=False)
        with f_col3:
            only_students = st.checkbox("🎓 Clg ID", value=False)
        with f_col4:
            pool_sort = st.selectbox("Sort", ["Earliest", "Lowest Fare", "Fastest"], label_visibility="collapsed")

        matching_pools = []
        for idx, ride in enumerate(st.session_state.pools):
            if ride["from"] == origin and ride["to"] == destination and ride["date"] == travel_date:
                if pool_filter != "All" and ride["type"] != pool_filter:
                    continue
                if only_verified and not ride["verified"]:
                    continue
                if only_students and not ride.get("student_verified", False):
                    continue
                matching_pools.append((idx, ride))

        if pool_sort == "Lowest Fare":
            matching_pools.sort(key=lambda item: item[1]["price"])
        elif pool_sort == "Fastest":
            matching_pools.sort(key=lambda item: item[1]["duration_mins"])
        else:
            matching_pools.sort(key=lambda item: parse_time_to_minutes(item[1]["time"]))

        if not matching_pools:
            st.info(f"No pools listed for {origin} → {destination} on {selected_date_str}. Post yours in **Offer Pool**!")
        else:
            for idx, ride in matching_pools:
                pill_cls = "pill-bike" if ride["type"] == "Bike Pool" else "pill-car"
                is_booked = ride["id"] in st.session_state.booked_rides
                adv_preview = round(ride["price"] * 0.5)
                vehicle_display = ride["vehicle"] if is_booked else ride["vehicle"].split("•")[0].strip()
                rating_line = f"⭐ {ride.get('rating', 4.9)} ({ride.get('trips', 12)} trips)"
                student_badge = (
                    f"<span class='pill-badge pill-student'>🎓 {ride.get('college_name') or 'Student Verified'}</span>"
                    if ride.get("student_verified", False)
                    else ""
                )
                seat_text = (
                    "🔴 Full (0 seats)"
                    if ride["seats"] <= 0
                    else (f"💺 {ride['seats']} seat available" if ride["seats"] == 1 else f"💺 {ride['seats']} seats available")
                )

                with st.container(border=True):
                    c1, c2, c3 = st.columns([2.6, 1.9, 1.4])
                    with c1:
                        st.markdown(
                            f"<span class='pill-badge {pill_cls}'>{ride['type']}</span>"
                            f"<span class='pill-badge pill-verified'>✓ Verified</span>"
                            f"{student_badge}<br>"
                            f"**{ride['driver']}** • {rating_line}",
                            unsafe_allow_html=True,
                        )
                        st.caption(f"📍 {ride['pickup']} → 🏁 {ride['drop']}")
                    with c2:
                        st.markdown(f"⏰ **{ride['time']}** • ~{ride['duration_mins']}m")
                        st.caption(f"🚘 {vehicle_display}")
                        st.caption(seat_text)
                    with c3:
                        st.markdown(f"### ₹{ride['price']}")
                        st.caption(f"50% Adv: ₹{adv_preview}")

                        if is_booked:
                            st.success("Booked ✅")
                        elif ride["seats"] > 0:
                            if st.button("Book Seat", key=f"book_pool_{idx}", type="primary", width="stretch"):
                                if not st.session_state.verified_member:
                                    open_verification_modal(purpose="seat booking")
                                else:
                                    open_payment_modal(idx)
                        else:
                            st.error("Full")

# --- TAB 2: SEND COURIER ---
with tab2:
    st.markdown("#### 📦 Peer-to-Peer Courier via Active Car & Bike Pools")
    st.caption("Pick your route and parcel size—booked parcels unlock live GPS tracking in **My Bookings**.")

    cr_c1, cr_swap, cr_c2, cr_c3 = st.columns([1.1, 0.35, 1.1, 1.2])
    with cr_c1:
        c_from = st.selectbox("Pickup City", CITIES, index=CITIES.index(st.session_state.courier_from), key="courier_from_sel")
        st.session_state.courier_from = c_from
    with cr_swap:
        st.markdown("<div style='height:1.72rem;'></div>", unsafe_allow_html=True)
        if st.button("⇄", key="swap_courier", help="Swap Pickup and Drop cities", width="stretch"):
            st.session_state.courier_from, st.session_state.courier_to = (
                st.session_state.courier_to,
                st.session_state.courier_from,
            )
            st.rerun()
    with cr_c2:
        c_to = st.selectbox("Drop City", CITIES, index=CITIES.index(st.session_state.courier_to), key="courier_to_sel")
        st.session_state.courier_to = c_to
    with cr_c3:
        c_date = st.date_input("Delivery Date", value=st.session_state.courier_date, min_value=today_date, format="DD/MM/YYYY", key="courier_date_sel")
        st.session_state.courier_date = c_date

    parcel_tier = st.radio(
        "Parcel Size:",
        [
            "Small (Documents / Envelope • ≤ 1 kg — Bike & Car)",
            "Medium (Backpack / Box • 1–5 kg — Bike & Car)",
            "Large (Suitcase / Carton • 5–12 kg — Carpool Only)",
        ],
        horizontal=False,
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
                student_badge = (
                    "<span class='pill-badge pill-student'>🎓 Student Verified</span>"
                    if ride.get("student_verified", False)
                    else ""
                )

                with st.container(border=True):
                    k1, k2, k3 = st.columns([2.6, 1.9, 1.4])
                    with k1:
                        st.markdown(
                            f"<span class='pill-badge {pill_cls}'>{ride['type']}</span>"
                            f"<span class='pill-badge pill-courier'>📦 Courier Ready</span>"
                            f"{student_badge}<br>"
                            f"**{ride['driver']}**",
                            unsafe_allow_html=True,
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
                        if st.button("Send Parcel", key=f"send_courier_{idx}", type="primary", width="stretch"):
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
        st.info("Sign in with **OTP Login** (and optional **College ID Verification**) to publish a ride and share fuel costs.")
        if st.button("🔐 OTP & College ID Login to Offer a Ride", type="primary"):
            open_verification_modal(purpose="offering a ride")
    else:
        if profile.get("is_student", False):
            st.success(f"🎓 Publishing with verified campus badge: **{profile.get('college_name')}** (`{profile.get('college_id')}`)")
        else:
            c_banner1, c_banner2 = st.columns([2.6, 1.2])
            with c_banner1:
                st.caption("🎓 Are you a college student? Verify your College ID to earn a trusted Student badge on your rides.")
            with c_banner2:
                if st.button("🎓 Verify College ID", key="offer_verify_clg", width="stretch"):
                    open_student_id_modal()

        rc_from, rc_to = st.columns(2)
        with rc_from:
            ride_from = st.selectbox("From City", CITIES, index=CITIES.index(st.session_state.offer_from_city), key="offer_from_sel")
            st.session_state.offer_from_city = ride_from
        with rc_to:
            ride_to = st.selectbox("To City", CITIES, index=CITIES.index(st.session_state.offer_to_city), key="offer_to_sel")
            st.session_state.offer_to_city = ride_to

        max_bus_fare = get_local_bus_fare(ride_from, ride_to, transit_df)
        min_allowed_fare = min(10, max_bus_fare)
        default_split_fare = min(40, max_bus_fare)

        if ride_from == ride_to:
            st.warning("Origin and destination cities cannot be the same.")
        else:
            st.markdown(
                f'<div class="bus-cap-banner">🚌 Local Bus Ticket Price Cap ({ride_from} → {ride_to}): '
                f"<b>₹{max_bus_fare}</b> — Your ride fuel split cannot exceed ₹{max_bus_fare}.</div>",
                unsafe_allow_html=True,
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
                    step=5,
                )
            with col5:
                est_mins = st.number_input("Duration (mins)", min_value=10, max_value=720, value=30, step=5)

            accepts_courier = st.checkbox("📦 Accept small Courier parcels on this route", value=True)
            agreed_offer_terms = st.checkbox(
                "I agree to SahaPravas Terms & Conditions (non-commercial fuel split, valid license/RC/insurance, and platform cancellation policy).",
                value=False,
            )
            submitted = st.form_submit_button("🚀 Publish Ride", type="primary", width="stretch")

            if submitted:
                if not driver_name or not driver_phone or not vehicle_name or not ride_time or not pickup_point or not drop_point:
                    st.error("Please fill in all fields including pickup and drop locations.")
                elif ride_from == ride_to:
                    st.error("Origin and destination cities cannot be the same.")
                elif int(cost_split) > max_bus_fare:
                    st.error(f"Ride price (₹{int(cost_split)}) cannot exceed the local bus ticket price (₹{max_bus_fare}) for {ride_from} → {ride_to}.")
                elif pool_type == "Bike Pool" and seats_avail > 1:
                    st.warning("Bike Pool allows a maximum of 1 pillion seat.")
                elif not agreed_offer_terms:
                    st.error("Please agree to the SahaPravas Terms & Conditions before publishing your ride.")
                else:
                    new_id = f"RIDE-{random.randint(200, 999)}"
                    st.session_state.pools.append({
                        "id": new_id,
                        "type": pool_type,
                        "driver": driver_name,
                        "rating": 5.0,
                        "trips": 1,
                        "phone": driver_phone,
                        "verified": True,
                        "student_verified": profile.get("is_student", False),
                        "college_name": profile.get("college_name", ""),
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
                        "accepts_courier": accepts_courier,
                    })
                    st.session_state.search_from = ride_from
                    st.session_state.search_to = ride_to
                    st.session_state.search_date = ride_date
                    st.session_state.last_posted = (
                        f"{pool_type} posted for {ride_from} → {ride_to} at ₹{int(cost_split)} "
                        f"(within ₹{max_bus_fare} bus fare limit)!"
                    )
                    st.rerun()

# --- TAB 4: EXPLORE (COLORFUL LOCATION PINS + SAVED SPOTS + GOOGLE MAPS) ---
with tab4:
    st.markdown("#### 🧭 Explore Best Food, Places to Visit & Hotels")

    ex_col1, ex_col2 = st.columns([1.0, 2.2])
    with ex_col1:
        explore_city = st.selectbox("Select City:", CITIES, index=CITIES.index(st.session_state.explore_city_select), key="explore_city_sel")
        st.session_state.explore_city_select = explore_city
    with ex_col2:
        saved_count = len(st.session_state.saved_places)
        saved_opt = f"★ Saved ({saved_count})"
        explore_cat = st.radio(
            "Category:",
            ["All", "Best Food", "Places to Visit", "Hotels to Rest", saved_opt],
            horizontal=True,
        )

    city_places = EXPLORE_PLACES.get(explore_city, [])
    if explore_cat == "All":
        filtered_places = city_places
    elif explore_cat.startswith("★ Saved"):
        filtered_places = [p for p in city_places if p["name"] in st.session_state.saved_places]
    else:
        filtered_places = [p for p in city_places if p["category"] == explore_cat]

    q_food = quote_plus(f"best restaurants and street food in {explore_city}")
    q_visit = quote_plus(f"top tourist places to visit in {explore_city}")
    q_hotels = quote_plus(f"best hotels to stay in {explore_city}")

    g1, g2, g3 = st.columns(3)
    with g1:
        st.link_button("🍽️ Food on Google Maps", f"https://www.google.com/maps/search/?api=1&query={q_food}", width="stretch")
    with g2:
        st.link_button("🏛️ Places on Google Maps", f"https://www.google.com/maps/search/?api=1&query={q_visit}", width="stretch")
    with g3:
        st.link_button("🏨 Hotels on Google Maps", f"https://www.google.com/maps/search/?api=1&query={q_hotels}", width="stretch")

    if not filtered_places:
        st.info(f"No spots match this filter in {explore_city} yet.")
    else:
        pin_rows = [
            {
                "lat": p["lat"],
                "lon": p["lon"],
                "name": p["name"],
                "category": p["category"],
                "tag": p["tag"],
                "icon_data": CATEGORY_PIN_ICONS.get(p["category"], CATEGORY_PIN_ICONS["Best Food"]),
            }
            for p in filtered_places
        ]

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
                initial_view_state=pdk.ViewState(latitude=center_lat, longitude=center_lon, zoom=11.8, pitch=0),
                layers=[explore_pin_layer],
                tooltip={
                    "html": "<b>📍 {name}</b><br/><span>{category}</span><br/><i>{tag}</i>",
                    "style": {"backgroundColor": "#0F172A", "color": "#FFFFFF", "borderRadius": "8px"},
                },
            ),
            height=360,
            width="stretch",
        )
        st.caption("📍 **Pin Legend:** 🔴 Red Pin = Best Food   |   🔵 Blue Pin = Places to Visit   |   🟢 Green Pin = Hotels to Rest *(Hover any pin for details)*")

        for p_idx, p in enumerate(filtered_places):
            cat_icon = "🍽️" if p["category"] == "Best Food" else ("🏛️" if p["category"] == "Places to Visit" else "🏨")
            dest_query = quote_plus(f"{p['name']}, {explore_city}, Maharashtra")
            maps_place_url = f"https://www.google.com/maps/search/?api=1&query={dest_query}"
            maps_dir_url = f"https://www.google.com/maps/dir/?api=1&destination={dest_query}"
            is_saved = p["name"] in st.session_state.saved_places

            with st.container(border=True):
                pc1, pc_save, pc_ride, pc2, pc3 = st.columns([2.2, 0.85, 1.0, 0.85, 1.05])
                with pc1:
                    st.markdown(f"{cat_icon} **{p['name']}**")
                    st.caption(f"{p['category']} • {p['tag']}")
                with pc_save:
                    if st.button("★ Saved" if is_saved else "☆ Save", key=f"save_place_{explore_city}_{p_idx}", width="stretch"):
                        if is_saved:
                            st.session_state.saved_places.remove(p["name"])
                        else:
                            st.session_state.saved_places.append(p["name"])
                            st.toast(f"Saved '{p['name']}'!", icon="⭐")
                        st.rerun()
                with pc_ride:
                    if st.button("🛵 Ride", key=f"ride_to_{explore_city}_{p_idx}", help="Pre-fill destination in Search & Book", width="stretch"):
                        st.session_state.search_to = explore_city
                        if st.session_state.search_from == explore_city:
                            st.session_state.search_from = "Miraj" if explore_city == "Sangli" else "Sangli"
                        st.toast(f"Destination set to {explore_city} in Search & Book!", icon="🔍")
                with pc2:
                    st.link_button("📍 Map", maps_place_url, width="stretch")
                with pc3:
                    st.link_button("🧭 Go", maps_dir_url, width="stretch")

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
        st.caption(
            "⚠️ **Policy Reminder:** Advance payments are **strictly non-refundable**, and SahaPravas is not responsible if a host cancels or reschedules a ride."
        )
        st.markdown("#### 🛵🚗 My Booked Rides & Live Tracking")
        if not has_rides:
            st.caption("No booked Car or Bike Pools yet.")
        else:
            booked_list = [(i, r) for i, r in enumerate(st.session_state.pools) if r["id"] in st.session_state.booked_rides]
            for idx_b, (pool_idx, ride) in enumerate(booked_list):
                receipt = st.session_state.booked_rides[ride["id"]]
                pill_cls = "pill-bike" if ride["type"] == "Bike Pool" else "pill-car"
                tel_href = ride["phone"].replace(" ", "")

                with st.container(border=True):
                    b1, b2 = st.columns([2.4, 1.6])
                    with b1:
                        st.markdown(
                            f"<span class='pill-badge {pill_cls}'>{ride['type']}</span>"
                            f"<span class='pill-badge pill-verified'>Txn: {receipt['txn_id']}</span><br>"
                            f"**{ride['from']} → {ride['to']}** • 📅 {format_travel_date(ride['date'])} at {ride['time']}",
                            unsafe_allow_html=True,
                        )
                        st.caption(f"👤 **{ride['driver']}** • 📞 [{ride['phone']}](tel:{tel_href}) • 🚘 `{ride['vehicle']}`")
                        st.caption(f"💳 Paid via **{receipt['method']}**")
                    with b2:
                        st.markdown(f"**Paid: ₹{receipt['advance_paid']}** | Due: ₹{receipt['balance_due']}")
                        st.caption(f"📍 {ride['pickup']} → 🏁 {ride['drop']}")
                        act_r1, act_r2 = st.columns(2)
                        with act_r1:
                            if st.button("🧾 Receipt", key=f"receipt_ride_{ride['id']}", width="stretch"):
                                open_receipt_modal("Ride Booking Receipt", [
                                    ("Transaction ID", receipt["txn_id"]),
                                    ("Booked At", receipt["booked_at"]),
                                    ("Route", f"{ride['from']} → {ride['to']}"),
                                    ("Travel Date", f"{format_travel_date(ride['date'])} at {ride['time']}"),
                                    ("Service", f"{ride['type']} ({ride['driver']})"),
                                    ("Vehicle", ride["vehicle"]),
                                    ("Pickup → Drop", f"{ride['pickup']} → {ride['drop']}"),
                                    ("Payment Method", receipt["method"]),
                                    ("Advance Paid (50% Non-Refundable)", f"₹{receipt['advance_paid']}"),
                                    ("Balance Due at Pickup", f"₹{receipt['balance_due']}"),
                                ])
                        with act_r2:
                            if st.button("Release Seat", key=f"cancel_ride_{ride['id']}", help="Release seat (No Refund per Terms)", width="stretch"):
                                st.session_state.pools[pool_idx]["seats"] += 1
                                paid_amt = receipt["advance_paid"]
                                del st.session_state.booked_rides[ride["id"]]
                                st.toast(
                                    f"Seat released. Per SahaPravas Terms & Conditions, ₹{paid_amt} advance is non-refundable.",
                                    icon="⚠️",
                                )
                                st.rerun()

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
                            is_courier=False,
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
                    c1, c2 = st.columns([2.4, 1.6])
                    with c1:
                        st.markdown(
                            f"<span class='pill-badge pill-courier'>📦 {cb['tracking_id']}</span>"
                            f"<span class='pill-badge {pill_cls}'>Via {cb['type']}</span><br>"
                            f"**{cb['parcel_desc']}** ({cb['from']} → {cb['to']})",
                            unsafe_allow_html=True,
                        )
                        st.caption(
                            f"👤 Carrier: **{cb['carrier_name']}** (`{cb['carrier_phone']}`) • "
                            f"🎯 Receiver: **{cb['receiver_name']}** (`{cb['receiver_phone']}`)"
                        )
                        st.caption(f"💳 Paid via **{cb.get('method', 'UPI')}**")
                    with c2:
                        st.markdown(f"**Paid: ₹{cb['advance_paid']}** | Due: ₹{cb['balance_due']}")
                        st.caption(f"📍 {cb['pickup']} → 🏁 {cb['drop']}")
                        if st.button("🧾 Receipt", key=f"receipt_courier_{cb['tracking_id']}", width="stretch"):
                            open_receipt_modal("Courier Dispatch Receipt", [
                                ("Tracking ID", cb["tracking_id"]),
                                ("Transaction ID", cb["txn_id"]),
                                ("Parcel Contents", cb["parcel_desc"]),
                                ("Parcel Tier", cb["parcel_tier"]),
                                ("Route", f"{cb['from']} → {cb['to']}"),
                                ("Carrier", f"{cb['carrier_name']} ({cb['carrier_phone']})"),
                                ("Receiver", f"{cb['receiver_name']} ({cb['receiver_phone']})"),
                                ("Payment Method", cb.get("method", "UPI")),
                                ("Advance Paid (50% Non-Refundable)", f"₹{cb['advance_paid']}"),
                                ("Balance Due on Delivery", f"₹{cb['balance_due']}"),
                            ])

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
                            is_courier=True,
                        )

# --- TAB 6: COMPLETE SCHEDULE TABLE + OFFICIAL PORTAL LINKS ---
with tab6:
    st.markdown("#### 📋 All Listed MSRTC Buses & Indian Railways Schedules")
    lk1, lk2 = st.columns(2)
    with lk1:
        st.link_button("🚌 Book Bus Tickets on Official MSRTC ↗", MSRTC_BOOKING_URL, width="stretch")
    with lk2:
        st.link_button("🚆 Book Train Tickets on Official IRCTC ↗", IRCTC_BOOKING_URL, width="stretch")

    if transit_df.empty:
        st.info("No bus or train schedule rows loaded yet.")
    else:
        sc1, sc2, sc3 = st.columns([2.0, 1.0, 1.2])
        with sc1:
            sched_query = st.text_input("Search Route, Express, or Stand", value="", placeholder="e.g., Sangli, Koyna, Shivshahi")
        with sc2:
            sched_mode = st.selectbox("Mode", ["All", "Bus", "Train"])
        with sc3:
            sched_sort = st.selectbox("Sort By", ["Departure Time", "Lowest Fare", "Shortest Duration"])

        sched_df = transit_df.copy()
        if sched_mode != "All":
            sched_df = sched_df[sched_df["Mode"] == sched_mode]
        if sched_query.strip():
            q_lower = sched_query.strip().lower()
            mask = sched_df.apply(
                lambda r: q_lower in f"{r['From']} {r['To']} {r['Service_Name']} {r['Boarding_Point']} {r['Mode']}".lower(),
                axis=1,
            )
            sched_df = sched_df[mask]

        if sched_sort == "Lowest Fare":
            sched_df = sched_df.sort_values(by="Fare_INR", ascending=True)
        elif sched_sort == "Shortest Duration":
            sched_df = sched_df.sort_values(by="Duration_Mins", ascending=True)
        else:
            sched_df = sched_df.assign(_dep_mins=sched_df["Departure"].map(parse_time_to_minutes)).sort_values("_dep_mins").drop(columns=["_dep_mins"])

        display_df = sched_df.drop(columns=["Duration_Mins"], errors="ignore")
        st.dataframe(display_df, hide_index=True, width="stretch")

        if not sched_df.empty:
            route_pairs = sorted({f"{r['From']} → {r['To']}" for _, r in sched_df.iterrows()})
            jp1, jp2 = st.columns([2.2, 1.2])
            with jp1:
                chosen_pair = st.selectbox("Quick Compare Route in Search & Book:", route_pairs, label_visibility="collapsed")
            with jp2:
                if st.button("🔍 Compare Pools", width="stretch"):
                    f_city, t_city = [x.strip() for x in chosen_pair.split("→")]
                    st.session_state.search_from = f_city
                    st.session_state.search_to = t_city
                    st.rerun()

# 5. Branded Footer & Terms & Conditions
st.markdown("---")
footer_logo_html = render_brand_logo_html(size_px=40, css_class="footer-logo-img")
f_left, f_right = st.columns([3.0, 1.2])
with f_left:
    st.markdown(
        f"""
        <div style="display:flex; align-items:center; gap:10px;">
            {footer_logo_html}
            <div>
                <div style="font-weight:800; font-size:0.95rem; color:#0B2545;">SahaPravas • Plan • Travel • Explore • Stay • Stay Safe</div>
                <div style="font-size:0.78rem; color:#64748B;">
                    Strictly No Refund on advance bookings • SahaPravas is not responsible if a peer ride gets cancelled.
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with f_right:
    if st.button("📜 Terms & Conditions", width="stretch"):
        open_terms_modal()

with st.expander("📜 Read Full SahaPravas Terms & Conditions (No Refund & Cancellation Liability Policy)"):
    for heading, body in TERMS_AND_CONDITIONS_SECTIONS:
        st.markdown(f"**{heading}**")
        st.caption(body)