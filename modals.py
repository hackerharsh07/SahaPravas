"""Streamlit modal dialogs: OTP & Student College ID Verification, Emergency SOS, Checkout, Receipts & Terms."""

import random
import re
from datetime import datetime

import streamlit as st

from data import TERMS_AND_CONDITIONS_SECTIONS
from helpers import (
    compute_courier_fee,
    format_travel_date,
    normalize_phone,
    render_brand_logo_html,
)

COLLEGE_LIST = [
    "Walchand College of Engineering (WCE), Sangli",
    "Rajarambapu Institute of Technology (RIT), Islampur",
    "KIT's College of Engineering, Kolhapur",
    "DKTE Society's Textile & Engg. Institute, Ichalkaranji",
    "COEP Technological University, Pune",
    "Vishwakarma Institute of Technology (VIT), Pune",
    "VJTI Mumbai",
    "Other College / University",
]


def render_modal_brand_header(subtitle):
    """Renders the circular Sahapravas logo alongside a clean modal subheader."""
    logo_html = render_brand_logo_html(size_px=46, css_class="modal-logo-img")
    st.markdown(
        f"""
        <div style="display:flex; align-items:center; gap:12px; margin-bottom:0.55rem;
                    padding-bottom:0.55rem; border-bottom:1px solid rgba(148, 163, 184, 0.25);">
            {logo_html}
            <div>
                <div style="font-size:1.05rem; font-weight:800; color:#0B2545; line-height:1.15;">SahaPravas</div>
                <div style="font-size:0.8rem; color:#64748B;">{subtitle}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def validate_student_id_fields(college_choice, custom_college, student_id_num, college_email, id_file):
    """Validates Student College ID verification inputs and returns (is_valid, college_name, clean_id, err_msg)."""
    final_college = custom_college.strip() if college_choice == "Other College / University" else college_choice
    clean_id = student_id_num.strip().upper()
    clean_email = college_email.strip().lower()

    if len(final_college) < 3:
        return False, "", "", "Please select or enter your College / University name."
    if len(clean_id) < 4:
        return False, "", "", "Please enter a valid College Student ID / PRN number (at least 4 characters)."

    has_valid_edu_email = bool(
        re.match(r"^[^@\s]+@[^@\s]+\.(edu|ac\.in|edu\.in|org)$", clean_email)
    )
    has_uploaded_card = id_file is not None

    if not has_valid_edu_email and not has_uploaded_card:
        return (
            False,
            "",
            "",
            "Please upload a photo/PDF of your College ID Card OR enter a valid college email (.ac.in / .edu).",
        )
    return True, final_college, clean_id, ""


def render_payment_gateway_block(key_prefix, advance_amt):
    """Renders UPI, Debit/Credit Card, and NetBanking inputs and returns (is_valid, label, error_msg)."""
    pay_method = st.radio(
        "Select Payment Option:",
        ["UPI (GPay / PhonePe / Paytm)", "Debit / Credit Card", "NetBanking"],
        horizontal=True,
        key=f"{key_prefix}_pay_method",
    )

    if pay_method.startswith("UPI"):
        with st.container(border=True):
            u1, u2 = st.columns([1.2, 1.8])
            with u1:
                upi_app = st.selectbox(
                    "UPI App",
                    ["Google Pay", "PhonePe", "Paytm", "BHIM UPI"],
                    key=f"{key_prefix}_upi_app",
                )
            with u2:
                upi_id = st.text_input(
                    "Enter UPI ID",
                    value="",
                    placeholder="e.g., harsh@okaxis or 9823045120@ybl",
                    key=f"{key_prefix}_upi_id",
                )
            st.caption(f"📲 A collect request of **₹{advance_amt}** will be sent to your {upi_app} handle.")

        clean_upi = upi_id.strip()
        if not clean_upi or "@" not in clean_upi or len(clean_upi) < 5:
            return False, "", "Please enter a valid UPI ID (for example: name@okaxis)."
        return True, f"{upi_app} ({clean_upi})", ""

    if pay_method.startswith("Debit"):
        with st.container(border=True):
            st.caption("💳 **Supported Cards:** Visa • Mastercard • RuPay  |  256-bit SSL Secured")
            card_name = st.text_input("Cardholder Name", value="", placeholder="Name as printed on card", key=f"{key_prefix}_card_name")
            card_num = st.text_input("Card Number (16 Digits)", value="", max_chars=19, placeholder="4532 8910 2345 6789", key=f"{key_prefix}_card_num")
            c_exp, c_cvv = st.columns(2)
            with c_exp:
                expiry = st.text_input("Expiry Date (MM/YY)", value="", max_chars=5, placeholder="08/29", key=f"{key_prefix}_card_exp")
            with c_cvv:
                cvv = st.text_input("CVV", value="", max_chars=4, type="password", placeholder="•••", key=f"{key_prefix}_card_cvv")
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
                    "Punjab National Bank (PNB)",
                ],
                key=f"{key_prefix}_nb_bank",
            )
        with b2:
            acc_type = st.selectbox("Account Type", ["Savings Account", "Current Account"], key=f"{key_prefix}_nb_type")
        cust_id = st.text_input("NetBanking User / Customer ID", value="", placeholder="Enter your Bank User ID", key=f"{key_prefix}_nb_user")
        st.caption(f"🔒 Authorizing **₹{advance_amt}** debit from your {bank_name} {acc_type}.")

    if len(cust_id.strip()) < 4:
        return False, "", "Please enter a valid NetBanking User / Customer ID."
    return True, f"{bank_name} ({acc_type})", ""


@st.dialog("🔐 OTP & Student ID Verification")
def open_verification_modal(purpose="peer pooling"):
    render_modal_brand_header("Mobile OTP & College Student ID Verification")
    st.write(f"Verify your **Phone Number** (and optional **College ID**) to continue with **{purpose}**.")
    st.caption(f"Prototype demo OTP: `{st.session_state.demo_otp}`")

    d1, d2 = st.columns(2)
    with d1:
        if st.button("⚡ Demo Commuter Login", width="stretch"):
            st.session_state.user_profile = {
                "name": "Demo Commuter",
                "phone": "+91 98000 00000",
                "badge_label": "OTP Verified",
                "is_student": False,
                "college_name": "",
                "college_id": "",
            }
            st.session_state.verified_member = True
            st.session_state.otp_sent = False
            st.rerun()
    with d2:
        if st.button("🎓 Demo Student (WCE)", type="primary", width="stretch"):
            st.session_state.user_profile = {
                "name": "Harsh Bhosale (WCE)",
                "phone": "+91 98230 11223",
                "badge_label": "OTP + 🎓 College ID Verified",
                "is_student": True,
                "college_name": "WCE Sangli",
                "college_id": "2026BIT019",
            }
            st.session_state.verified_member = True
            st.session_state.otp_sent = False
            st.rerun()

    st.divider()
    full_name = st.text_input("Full Name", value="", placeholder="e.g., Harsh Bhosale", key="otp_full_name")
    phone_input = st.text_input("Phone Number", value="", placeholder="10-digit Indian mobile number", key="otp_phone_input")

    # Student College ID Verification Toggle
    is_student_opt = st.checkbox("🎓 I am a College Student (Verify College ID for Campus Badge)", value=False, key="otp_is_student")
    college_choice = COLLEGE_LIST[0]
    custom_college = ""
    student_id_num = ""
    college_email = ""
    id_file = None

    if is_student_opt:
        with st.container(border=True):
            st.caption("🎓 **Student College ID Verification** — Unlocks the verified campus badge on rides & bookings.")
            college_choice = st.selectbox("Select College / University", COLLEGE_LIST, key="otp_clg_select")
            if college_choice == "Other College / University":
                custom_college = st.text_input("Enter College / University Name", value="", key="otp_clg_custom")
            c_id1, c_id2 = st.columns(2)
            with c_id1:
                student_id_num = st.text_input("Student ID / PRN No.", value="", placeholder="e.g., 2026BIT045", key="otp_clg_prn")
            with c_id2:
                college_email = st.text_input("College Email (.ac.in / .edu)", value="", placeholder="name@walchandsangli.ac.in", key="otp_clg_email")
            id_file = st.file_uploader(
                "Upload College ID Card (Photo or PDF)",
                type=["jpg", "jpeg", "png", "pdf"],
                key="otp_clg_file",
            )

    if st.button("Send OTP", key="send_otp_btn"):
        formatted_phone = normalize_phone(phone_input)
        if not full_name.strip():
            st.error("Please enter your full name.")
        elif not formatted_phone:
            st.error("Please enter a valid 10-digit Indian phone number.")
        elif is_student_opt:
            ok_clg, _, _, clg_err = validate_student_id_fields(
                college_choice, custom_college, student_id_num, college_email, id_file
            )
            if not ok_clg:
                st.error(clg_err)
            else:
                st.session_state.otp_sent = True
                st.success(f"OTP sent to {formatted_phone}. Demo OTP: `{st.session_state.demo_otp}`")
        else:
            st.session_state.otp_sent = True
            st.success(f"OTP sent to {formatted_phone}. Demo OTP: `{st.session_state.demo_otp}`")

    if st.session_state.otp_sent:
        entered_otp = st.text_input("Enter OTP", value="", max_chars=6, key="otp_code_input")
        if st.button("Verify & Complete Login", type="primary", width="stretch"):
            formatted_phone = normalize_phone(phone_input)
            if not full_name.strip() or not formatted_phone:
                st.error("Please enter your full name and a valid 10-digit phone number.")
            elif entered_otp.strip() != st.session_state.demo_otp:
                st.error(f"Invalid OTP. Enter `{st.session_state.demo_otp}`.")
            else:
                if is_student_opt:
                    ok_clg, final_clg, clean_id, clg_err = validate_student_id_fields(
                        college_choice, custom_college, student_id_num, college_email, id_file
                    )
                    if not ok_clg:
                        st.error(clg_err)
                        return
                    short_clg = final_clg.split(",")[0][:24]
                    st.session_state.user_profile = {
                        "name": full_name.strip(),
                        "phone": formatted_phone,
                        "badge_label": f"OTP + 🎓 {short_clg} ({clean_id})",
                        "is_student": True,
                        "college_name": short_clg,
                        "college_id": clean_id,
                    }
                else:
                    st.session_state.user_profile = {
                        "name": full_name.strip(),
                        "phone": formatted_phone,
                        "badge_label": "OTP Verified",
                        "is_student": False,
                        "college_name": "",
                        "college_id": "",
                    }
                st.session_state.verified_member = True
                st.session_state.otp_sent = False
                st.rerun()


@st.dialog("🎓 Student College ID Verification")
def open_student_id_modal():
    """Allows an already logged-in user to verify their College ID anytime."""
    render_modal_brand_header("Instant Campus Student Verification")
    profile = st.session_state.user_profile or {"name": "Student", "phone": ""}
    st.write(f"Verifying student credentials for **{profile['name']}**.")

    college_choice = st.selectbox("Select College / University", COLLEGE_LIST, key="standalone_clg_sel")
    custom_college = ""
    if college_choice == "Other College / University":
        custom_college = st.text_input("Enter College / University Name", value="", key="standalone_clg_custom")

    c1, c2 = st.columns(2)
    with c1:
        student_id_num = st.text_input("Student ID / PRN No.", value="", placeholder="e.g., 2026BIT045", key="standalone_clg_prn")
    with c2:
        college_email = st.text_input("College Email (.ac.in / .edu)", value="", placeholder="name@walchandsangli.ac.in", key="standalone_clg_email")

    id_file = st.file_uploader(
        "Upload College ID Card (JPG, PNG, or PDF)",
        type=["jpg", "jpeg", "png", "pdf"],
        key="standalone_clg_file",
    )

    b1, b2 = st.columns([2, 1])
    with b1:
        if st.button("✅ Verify College ID", type="primary", width="stretch"):
            ok_clg, final_clg, clean_id, clg_err = validate_student_id_fields(
                college_choice, custom_college, student_id_num, college_email, id_file
            )
            if not ok_clg:
                st.error(clg_err)
            else:
                short_clg = final_clg.split(",")[0][:24]
                st.session_state.user_profile["is_student"] = True
                st.session_state.user_profile["college_name"] = short_clg
                st.session_state.user_profile["college_id"] = clean_id
                st.session_state.user_profile["badge_label"] = f"OTP + 🎓 {short_clg} ({clean_id})"
                st.toast(f"🎓 College ID ({clean_id}) verified!", icon="🎓")
                st.rerun()
    with b2:
        if st.button("Cancel", width="stretch"):
            st.rerun()


@st.dialog("🚨 Emergency SOS — Driver & Rider Safety")
def open_sos_modal(preset_ride=None):
    render_modal_brand_header("24x7 Emergency Response & Safety Dispatch")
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
            "Vehicle breakdown in isolated area",
        ],
    )
    emergency_contact = st.text_input("Trusted Contact Number (Optional)", value="")

    d1, d2 = st.columns(2)
    with d1:
        st.link_button("📞 Call Police (112)", "tel:112", width="stretch")
    with d2:
        st.link_button("📞 Call Ambulance (108)", "tel:108", width="stretch")

    st.divider()
    b1, b2, b3 = st.columns(3)
    triggered_service = None
    with b1:
        if st.button("🚓 Police (112)", type="primary", width="stretch"):
            triggered_service = "Police Support (112 / Local PCR)"
    with b2:
        if st.button("🚑 Ambulance", type="primary", width="stretch"):
            triggered_service = "Ambulance Response (108)"
    with b3:
        if st.button("🚨 Both", width="stretch"):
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
            "trusted_contact": emergency_contact.strip() or "Not provided",
        })
        st.rerun()


@st.dialog("💳 Confirm Seat & 50% Advance")
def open_payment_modal(ride_index):
    render_modal_brand_header("Secure Seat Reservation Checkout")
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
        advance_amt=advance_amt,
    )

    st.markdown(
        '<div class="terms-warning-box">'
        "⚠️ <b>Important Policy Notice:</b> All advance payments are <b>strictly NON-REFUNDABLE</b>. "
        "SahaPravas acts solely as a peer-to-peer platform and is <b>not responsible or liable if the ride gets cancelled</b>, delayed, or rescheduled by the host."
        "</div>",
        unsafe_allow_html=True,
    )
    agreed_terms = st.checkbox(
        "I agree to SahaPravas Terms & Conditions (No Refund & Ride Cancellation Disclaimer).",
        value=False,
        key=f"seat_terms_{ride['id']}",
    )

    col_pay, col_cancel = st.columns([2, 1])
    with col_pay:
        if st.button(f"✅ Pay ₹{advance_amt} & Book Seat", type="primary", width="stretch"):
            if not is_valid:
                st.error(err_msg)
            elif not agreed_terms:
                st.error("Please accept the Terms & Conditions (including the No Refund & Cancellation Liability policy) to proceed.")
            else:
                txn_id = f"SPG{random.randint(100000, 999999)}"
                st.session_state.pools[ride_index]["seats"] -= 1
                st.session_state.booked_rides[ride["id"]] = {
                    "txn_id": txn_id,
                    "booked_at": datetime.now().strftime("%d %b %Y, %I:%M %p"),
                    "advance_paid": advance_amt,
                    "balance_due": remaining_amt,
                    "method": method_label,
                    "track_progress": 0.25,
                }
                st.session_state.celebrate_toast = f"Seat booked via {method_label}! Live GPS tracking unlocked in My Bookings."
                st.rerun()
    with col_cancel:
        if st.button("Cancel", width="stretch"):
            st.rerun()


@st.dialog("📦 Confirm Courier & 50% Advance")
def open_courier_modal(ride_index, parcel_tier):
    render_modal_brand_header("Same-Day Peer Courier Dispatch")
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
        advance_amt=advance_amt,
    )

    st.markdown(
        '<div class="terms-warning-box">'
        "⚠️ <b>Important Policy Notice:</b> Courier advance fees are <b>strictly NON-REFUNDABLE</b>. "
        "No prohibited/hazardous items allowed. SahaPravas is <b>not responsible if the host cancels or delays the ride</b>."
        "</div>",
        unsafe_allow_html=True,
    )
    agreed_courier_terms = st.checkbox(
        "I confirm the parcel contains no prohibited items and agree to SahaPravas Terms & Conditions (No Refund & Cancellation Policy).",
        value=False,
        key=f"courier_terms_{ride['id']}",
    )

    b_ok, b_cancel = st.columns([2, 1])
    with b_ok:
        if st.button(f"✅ Pay ₹{advance_amt} & Send Parcel", type="primary", width="stretch"):
            if not receiver_name.strip() or not receiver_phone.strip() or not parcel_desc.strip():
                st.error("Please fill in receiver name, phone number, and package contents.")
            elif not is_valid:
                st.error(err_msg)
            elif not agreed_courier_terms:
                st.error("Please accept the Terms & Conditions (including No Refund & Cancellation Policy) to proceed.")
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
                    "track_progress": 0.20,
                })
                st.session_state.celebrate_toast = f"Courier {tracking_id} paid via {method_label}! Track it live in My Bookings."
                st.rerun()
    with b_cancel:
        if st.button("Cancel", width="stretch"):
            st.rerun()


@st.dialog("🧾 SahaPravas Receipt")
def open_receipt_modal(title, rows):
    render_modal_brand_header("Official Digital Booking & Payment Receipt")
    st.markdown(f"#### {title}")
    with st.container(border=True):
        for label, val in rows:
            c1, c2 = st.columns([1.2, 1.8])
            c1.caption(label)
            c2.markdown(f"**{val}**")
    st.caption(
        "Note: Per SahaPravas Terms & Conditions, advance payments are non-refundable and SahaPravas is not responsible if a peer host cancels the ride."
    )
    receipt_text = (
        "SahaPravas — Plan • Travel • Explore • Stay • Stay Safe\n"
        f"{title}\n"
        + "=" * 52
        + "\n"
        + "\n".join(f"{k}: {v}" for k, v in rows)
        + "\n"
        + "=" * 52
        + "\nTerms: Advance payments are strictly non-refundable. SahaPravas is not responsible if the ride gets cancelled.\n"
    )
    st.download_button(
        "⬇️ Download Receipt (.txt)",
        data=receipt_text,
        file_name=f"sahapravas_receipt_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
        mime="text/plain",
        width="stretch",
    )


@st.dialog("📜 SahaPravas Terms & Conditions")
def open_terms_modal():
    render_modal_brand_header("Platform Policies, Safety Rules & Legal Disclaimers")
    for heading, body in TERMS_AND_CONDITIONS_SECTIONS:
        with st.container(border=True):
            st.markdown(f"**{heading}**")
            st.caption(body)
    if st.button("Close", type="primary", width="stretch"):
        st.rerun()