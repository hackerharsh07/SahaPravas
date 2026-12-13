"""SahaPravas — Interactive Dialog Modals (Auth, Judge Demo Login, College ID, Payment, Courier, Receipt, SOS, Terms)."""

import random
from datetime import datetime

import streamlit as st

from data import TERMS_AND_CONDITIONS_SECTIONS
from helpers import activate_judge_demo_login, compute_courier_fee, format_travel_date


@st.dialog("🔐 OTP & College ID Verification")
def open_verification_modal(purpose: str = "account access"):
    """Modal for mobile OTP login, optional College ID student verification, and 1-Click Judge Demo Login."""
    st.caption(f"Verify your mobile number to unlock **{purpose}**.")

    if st.button("⚡ Judge Demo Login (1-Click • Skip OTP)", type="primary", width="stretch"):
        activate_judge_demo_login()
        st.rerun()

    st.markdown("---")
    st.caption("Or sign in manually with Mobile OTP & College ID:")

    name = st.text_input("Full Name", value="Harsh Bhosale")
    phone = st.text_input("Mobile Number", value="+91 98765 43210")

    is_student = st.checkbox("🎓 I am a College Student (Add Student Verified Badge)", value=True)
    college_name = ""
    college_id = ""
    if is_student:
        c1, c2 = st.columns(2)
        with c1:
            college_name = st.text_input("College / University", value="WCE Sangli")
        with c2:
            college_id = st.text_input("PRN / College ID", value="266100070")

    if not st.session_state.otp_sent:
        if st.button("📲 Send 4-Digit OTP", width="stretch"):
            if not name.strip() or not phone.strip():
                st.error("Please enter your name and mobile number.")
            else:
                st.session_state.otp_sent = True
                st.rerun()
    else:
        st.info("Demo OTP sent to your phone: **1234**")
        otp_val = st.text_input("Enter 4-Digit OTP", value="1234", max_chars=4)
        if st.button("✅ Verify & Sign In", type="primary", width="stretch"):
            if otp_val.strip() != "1234":
                st.error("Invalid OTP. Use demo code 1234.")
            else:
                st.session_state.verified_member = True
                st.session_state.user_profile = {
                    "name": name.strip(),
                    "phone": phone.strip(),
                    "is_student": is_student,
                    "college_name": college_name.strip() if is_student else "",
                    "college_id": college_id.strip() if is_student else "",
                }
                st.session_state.otp_sent = False
                st.session_state.celebrate_toast = f"Welcome, {name.strip()}! Account verified."
                st.rerun()


@st.dialog("🎓 Verify College Student ID")
def open_student_id_modal():
    """Allows signed-in users to add a verified student badge to their profile."""
    profile = st.session_state.user_profile or {"name": "Student", "phone": ""}
    st.caption("Students with verified College IDs get higher trust and campus ride priority.")
    clg = st.text_input("College / Institute Name", value=profile.get("college_name") or "WCE Sangli")
    prn = st.text_input("PRN / Student Roll ID", value=profile.get("college_id") or "266100070")
    if st.button("🎓 Activate Student Badge", type="primary", width="stretch"):
        if not clg.strip() or not prn.strip():
            st.error("Please enter both your college name and PRN / Roll ID.")
        else:
            st.session_state.user_profile["is_student"] = True
            st.session_state.user_profile["college_name"] = clg.strip()
            st.session_state.user_profile["college_id"] = prn.strip()
            st.session_state.celebrate_toast = f"College ID verified for {clg.strip()}!"
            st.rerun()


@st.dialog("💳 Confirm Seat & 50% Advance Payment")
def open_payment_modal(pool_idx: int):
    """Modal for reserving a seat on a Carpool or Bike Pool."""
    ride = st.session_state.pools[pool_idx]
    total_fare = int(ride["price"])
    adv_amt = round(total_fare * 0.5)
    bal_amt = total_fare - adv_amt

    st.markdown(f"### {ride['from']} → {ride['to']} ({ride['type']})")
    st.caption(f"👤 Host: **{ride['driver']}** • 📅 {format_travel_date(ride['date'])} at **{ride['time']}**")
    st.caption(f"📍 {ride['pickup']} → 🏁 {ride['drop']}")

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Split", f"₹{total_fare}")
    c2.metric("Pay Now (50%)", f"₹{adv_amt}")
    c3.metric("At Pickup", f"₹{bal_amt}")

    pay_method = st.radio("Payment Method", ["UPI (GPay / PhonePe / Paytm)", "Debit / Credit Card", "Campus Wallet"], horizontal=False)
    st.markdown(
        '<div class="terms-warning-box">⚠️ <b>Non-Refundable Advance:</b> The 50% advance booking fee is strictly non-refundable '
        "per SahaPravas Terms & Conditions.</div>",
        unsafe_allow_html=True,
    )
    agree = st.checkbox("I understand and accept the Non-Refundable Advance Policy.", value=True)

    if st.button(f"✅ Pay ₹{adv_amt} & Lock Seat", type="primary", width="stretch"):
        if not agree:
            st.error("Please accept the booking policy to continue.")
        elif ride["seats"] <= 0:
            st.error("Sorry, this ride just filled up!")
        else:
            st.session_state.pools[pool_idx]["seats"] -= 1
            txn_id = f"TXN-{random.randint(100000, 999999)}"
            st.session_state.booked_rides[ride["id"]] = {
                "txn_id": txn_id,
                "booked_at": datetime.now().strftime("%d %b %Y, %I:%M %p"),
                "method": pay_method,
                "advance_paid": adv_amt,
                "balance_due": bal_amt,
                "track_progress": 0.25,
            }
            st.session_state.active_tab = "bookings"
            st.session_state.celebrate_toast = f"Seat confirmed ({txn_id})! Live GPS tracking unlocked."
            st.rerun()


@st.dialog("📦 Dispatch Peer-to-Peer Courier")
def open_courier_modal(pool_idx: int, parcel_tier: str):
    """Modal for sending a parcel via a verified commuter pool."""
    ride = st.session_state.pools[pool_idx]
    total_fee = compute_courier_fee(ride["price"], parcel_tier)
    adv_fee = round(total_fee * 0.5)
    bal_fee = total_fee - adv_fee

    st.markdown(f"### 📦 {ride['from']} → {ride['to']} via {ride['type']}")
    st.caption(f"👤 Carrier: **{ride['driver']}** • ⏰ {format_travel_date(ride['date'])} at {ride['time']}")

    parcel_desc = st.text_input("Parcel Description", value="College Lab Record & Books")
    r1, r2 = st.columns(2)
    with r1:
        receiver_name = st.text_input("Receiver Name", value="Chaitanya Kumbhar")
    with r2:
        receiver_phone = st.text_input("Receiver Phone", value="+91 98221 77410")

    pay_method = st.selectbox("Payment Mode", ["UPI (GPay / PhonePe)", "Card", "Campus Wallet"])
    no_prohibited = st.checkbox("I confirm this parcel contains no cash, liquids, or prohibited items.", value=True)

    if st.button(f"🚀 Pay ₹{adv_fee} & Book Courier", type="primary", width="stretch"):
        if not parcel_desc.strip() or not receiver_name.strip() or not receiver_phone.strip():
            st.error("Please fill in parcel contents and receiver contact details.")
        elif not no_prohibited:
            st.error("Please confirm the parcel safety declaration.")
        else:
            tracking_id = f"PKG-{random.randint(10000, 99999)}"
            txn_id = f"TXN-{random.randint(100000, 999999)}"
            st.session_state.courier_bookings.insert(0, {
                "tracking_id": tracking_id,
                "txn_id": txn_id,
                "ride_id": ride["id"],
                "type": ride["type"],
                "from": ride["from"],
                "to": ride["to"],
                "pickup": ride["pickup"],
                "drop": ride["drop"],
                "vehicle": ride["vehicle"],
                "duration_mins": ride["duration_mins"],
                "carrier_name": ride["driver"],
                "carrier_phone": ride["phone"],
                "receiver_name": receiver_name.strip(),
                "receiver_phone": receiver_phone.strip(),
                "parcel_desc": parcel_desc.strip(),
                "parcel_tier": parcel_tier.split("(")[0].strip(),
                "method": pay_method,
                "advance_paid": adv_fee,
                "balance_due": bal_fee,
                "track_progress": 0.20,
            })
            st.session_state.active_tab = "bookings"
            st.session_state.celebrate_toast = f"Courier booked ({tracking_id})! Track live in My Bookings."
            st.rerun()


@st.dialog("🧾 Official SahaPravas Receipt")
def open_receipt_modal(title: str, rows: list):
    """Displays a clean itemized booking/courier receipt."""
    st.markdown(f"### {title}")
    for label, val in rows:
        c1, c2 = st.columns([1.4, 2.0])
        with c1:
            st.caption(label)
        with c2:
            st.markdown(f"**{val}**")
    st.markdown(
        '<div class="terms-warning-box">50% advance payment is non-refundable. Present this receipt ID at pickup/delivery.</div>',
        unsafe_allow_html=True,
    )
    if st.button("Close Receipt", type="primary", width="stretch"):
        st.rerun()


@st.dialog("🚨 Emergency SOS Dispatch")
def open_sos_modal(preset_ride=None):
    """Emergency alert dialog sharing live route and vehicle details."""
    st.error("Triggering SOS shares your live GPS coordinates, vehicle number, and trip log with Emergency Contacts & Local Police (112).")

    default_route = f"{preset_ride['from']} → {preset_ride['to']}" if preset_ride else "Sangli → Miraj Corridor"
    default_vehicle = preset_ride["vehicle"] if preset_ride else "Active Commute / Stand Location"
    default_type = preset_ride["type"] if preset_ride else "Commuter Safety"

    service = st.selectbox(
        "Emergency Response Team",
        [
            "Maharashtra Police Emergency (112) + Trusted Contacts",
            "Campus Security Rapid Response (WCE / College)",
            "Highway Ambulance & Medical Assist (108)",
        ],
    )
    reason = st.selectbox(
        "Situation",
        [
            "Route Deviation / Unsafe Driving",
            "Vehicle Breakdown in Isolated Area",
            "Medical Emergency",
            "Harassment / Immediate Help Needed",
        ],
    )
    route_txt = st.text_input("Current Route / Landmark", value=default_route)
    veh_txt = st.text_input("Vehicle / Details", value=default_vehicle)

    if st.button("🚨 DISPATCH SOS ALERT NOW", type="primary", width="stretch"):
        sos_id = f"SOS-{random.randint(1000, 9999)}"
        st.session_state.sos_alerts.insert(0, {
            "sos_id": sos_id,
            "time": datetime.now().strftime("%I:%M %p"),
            "service": service,
            "reason": reason,
            "route": route_txt,
            "vehicle": veh_txt,
            "ride_type": default_type,
        })
        st.rerun()


@st.dialog("📜 SahaPravas Terms & Conditions")
def open_terms_modal():
    """Displays complete Terms & Conditions in a modal popup."""
    for heading, body in TERMS_AND_CONDITIONS_SECTIONS:
        st.markdown(f"**{heading}**")
        st.write(body)
    if st.button("I Understand", type="primary", width="stretch"):
        st.rerun()