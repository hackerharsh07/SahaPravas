"""Static regional routes, coordinates, explore places, terms, and initial pools."""

from datetime import timedelta

CITIES = ["Sangli", "Miraj", "Kolhapur", "Ichalkaranji", "Pune", "Mumbai"]

# Official Public Transit Booking Portals
MSRTC_BOOKING_URL = "https://npublic.msrtcors.com/"
IRCTC_BOOKING_URL = "https://www.irctc.co.in/"

CITY_COORDS = {
    "Sangli": (16.8524, 74.5815),
    "Miraj": (16.8270, 74.6435),
    "Kolhapur": (16.7050, 74.2433),
    "Ichalkaranji": (16.6912, 74.4605),
    "Pune": (18.5204, 73.8567),
    "Mumbai": (19.0760, 72.8777),
}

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

# Built-in MSRTC Bus & Indian Railways Schedule with Seat Availability
DEFAULT_TRANSIT_ROWS = [
    {"Mode": "Bus", "From": "Sangli", "To": "Miraj", "Departure": "07:15 AM", "Service_Name": "MSRTC City Shuttle", "Boarding_Point": "Sangli ST Stand", "Duration_Text": "25 mins", "Duration_Mins": 25, "Fare_INR": 25, "Frequency": "Every 15 mins", "Seats_Available": "28 seats available"},
    {"Mode": "Train", "From": "Sangli", "To": "Miraj", "Departure": "08:05 AM", "Service_Name": "11029 Koyna Express", "Boarding_Point": "Sangli Railway Station", "Duration_Text": "15 mins", "Duration_Mins": 15, "Fare_INR": 30, "Frequency": "Daily", "Seats_Available": "44 seats (AVL)"},
    {"Mode": "Bus", "From": "Sangli", "To": "Miraj", "Departure": "10:00 AM", "Service_Name": "MSRTC Hirkani", "Boarding_Point": "Vishrambag Bus Stop", "Duration_Text": "25 mins", "Duration_Mins": 25, "Fare_INR": 25, "Frequency": "Every 20 mins", "Seats_Available": "19 seats available"},
    {"Mode": "Bus", "From": "Miraj", "To": "Sangli", "Departure": "08:30 AM", "Service_Name": "MSRTC City Shuttle", "Boarding_Point": "Miraj ST Stand", "Duration_Text": "25 mins", "Duration_Mins": 25, "Fare_INR": 25, "Frequency": "Every 15 mins", "Seats_Available": "31 seats available"},
    {"Mode": "Train", "From": "Miraj", "To": "Sangli", "Departure": "05:45 PM", "Service_Name": "11030 Koyna Express", "Boarding_Point": "Miraj Junction", "Duration_Text": "16 mins", "Duration_Mins": 16, "Fare_INR": 30, "Frequency": "Daily", "Seats_Available": "38 seats (AVL)"},

    {"Mode": "Bus", "From": "Sangli", "To": "Kolhapur", "Departure": "07:30 AM", "Service_Name": "MSRTC Lal Pari", "Boarding_Point": "Sangli ST Stand", "Duration_Text": "1h 15m", "Duration_Mins": 75, "Fare_INR": 85, "Frequency": "Every 30 mins", "Seats_Available": "22 seats available"},
    {"Mode": "Train", "From": "Sangli", "To": "Kolhapur", "Departure": "09:40 AM", "Service_Name": "01545 Miraj–KOP DEMU", "Boarding_Point": "Sangli Railway Station", "Duration_Text": "1h 20m", "Duration_Mins": 80, "Fare_INR": 35, "Frequency": "Daily", "Seats_Available": "65 seats (Unreserved/2S)"},
    {"Mode": "Bus", "From": "Kolhapur", "To": "Sangli", "Departure": "04:15 PM", "Service_Name": "MSRTC Shivshahi", "Boarding_Point": "Kolhapur CBS", "Duration_Text": "1h 10m", "Duration_Mins": 70, "Fare_INR": 110, "Frequency": "Every 45 mins", "Seats_Available": "14 seats available"},

    {"Mode": "Bus", "From": "Sangli", "To": "Ichalkaranji", "Departure": "08:15 AM", "Service_Name": "MSRTC Ordinary", "Boarding_Point": "Sangli ST Stand", "Duration_Text": "55 mins", "Duration_Mins": 55, "Fare_INR": 50, "Frequency": "Every 30 mins", "Seats_Available": "26 seats available"},
    {"Mode": "Bus", "From": "Ichalkaranji", "To": "Sangli", "Departure": "06:00 PM", "Service_Name": "MSRTC Ordinary", "Boarding_Point": "Ichalkaranji Bus Stand", "Duration_Text": "55 mins", "Duration_Mins": 55, "Fare_INR": 50, "Frequency": "Every 30 mins", "Seats_Available": "21 seats available"},

    {"Mode": "Bus", "From": "Sangli", "To": "Pune", "Departure": "06:00 AM", "Service_Name": "MSRTC Shivshahi AC", "Boarding_Point": "Sangli ST Stand", "Duration_Text": "4h 50m", "Duration_Mins": 290, "Fare_INR": 360, "Frequency": "Hourly", "Seats_Available": "12 seats available"},
    {"Mode": "Train", "From": "Sangli", "To": "Pune", "Departure": "08:10 AM", "Service_Name": "11030 Koyna Express", "Boarding_Point": "Sangli Railway Station", "Duration_Text": "5h 15m", "Duration_Mins": 315, "Fare_INR": 135, "Frequency": "Daily", "Seats_Available": "18 seats (2S/CC AVL)"},
    {"Mode": "Train", "From": "Sangli", "To": "Pune", "Departure": "10:45 PM", "Service_Name": "11024 Sahyadri / Mahalaxmi", "Boarding_Point": "Sangli Railway Station", "Duration_Text": "5h 05m", "Duration_Mins": 305, "Fare_INR": 195, "Frequency": "Daily", "Seats_Available": "9 seats (SL RAC 4)"},
    {"Mode": "Bus", "From": "Pune", "To": "Sangli", "Departure": "07:00 AM", "Service_Name": "MSRTC Shivneri / Shivshahi", "Boarding_Point": "Swargate Bus Stand", "Duration_Text": "4h 45m", "Duration_Mins": 285, "Fare_INR": 360, "Frequency": "Hourly", "Seats_Available": "16 seats available"},

    {"Mode": "Bus", "From": "Sangli", "To": "Mumbai", "Departure": "09:30 PM", "Service_Name": "MSRTC Sleeper / Semi-Luxury", "Boarding_Point": "Sangli ST Stand", "Duration_Text": "8h 30m", "Duration_Mins": 510, "Fare_INR": 600, "Frequency": "Nightly", "Seats_Available": "8 berths available"},
    {"Mode": "Train", "From": "Sangli", "To": "Mumbai", "Departure": "10:45 PM", "Service_Name": "17412 Mahalaxmi Express", "Boarding_Point": "Sangli Railway Station", "Duration_Text": "8h 40m", "Duration_Mins": 520, "Fare_INR": 295, "Frequency": "Daily", "Seats_Available": "15 seats (SL/3A AVL)"},
    {"Mode": "Train", "From": "Mumbai", "To": "Sangli", "Departure": "08:20 PM", "Service_Name": "17411 Mahalaxmi Express", "Boarding_Point": "CSMT Mumbai", "Duration_Text": "8h 35m", "Duration_Mins": 515, "Fare_INR": 295, "Frequency": "Daily", "Seats_Available": "22 seats (SL/3A AVL)"},

    {"Mode": "Bus", "From": "Kolhapur", "To": "Pune", "Departure": "06:30 AM", "Service_Name": "MSRTC Shivshahi AC", "Boarding_Point": "Kolhapur CBS", "Duration_Text": "4h 30m", "Duration_Mins": 270, "Fare_INR": 380, "Frequency": "Every 45 mins", "Seats_Available": "17 seats available"},
    {"Mode": "Train", "From": "Kolhapur", "To": "Pune", "Departure": "08:15 AM", "Service_Name": "11030 Koyna Express", "Boarding_Point": "SCSMT Kolhapur", "Duration_Text": "5h 40m", "Duration_Mins": 340, "Fare_INR": 145, "Frequency": "Daily", "Seats_Available": "29 seats (2S/CC AVL)"},
    {"Mode": "Bus", "From": "Pune", "To": "Mumbai", "Departure": "07:00 AM", "Service_Name": "MSRTC Shivneri Volvo", "Boarding_Point": "Swargate / Dadar Link", "Duration_Text": "3h 30m", "Duration_Mins": 210, "Fare_INR": 350, "Frequency": "Every 20 mins", "Seats_Available": "11 seats available"},
    {"Mode": "Train", "From": "Pune", "To": "Mumbai", "Departure": "07:15 AM", "Service_Name": "12124 Deccan Queen", "Boarding_Point": "Pune Junction", "Duration_Text": "3h 10m", "Duration_Mins": 190, "Fare_INR": 115, "Frequency": "Daily", "Seats_Available": "34 seats (2S/CC AVL)"},

    {"Mode": "Bus", "From": "Miraj", "To": "Pune", "Departure": "07:00 AM", "Service_Name": "MSRTC Semi-Luxury", "Boarding_Point": "Miraj ST Stand", "Duration_Text": "5h 00m", "Duration_Mins": 300, "Fare_INR": 360, "Frequency": "Every 2 hours", "Seats_Available": "20 seats available"},
    {"Mode": "Train", "From": "Miraj", "To": "Mumbai", "Departure": "09:50 PM", "Service_Name": "17412 Mahalaxmi Express", "Boarding_Point": "Miraj Junction", "Duration_Text": "9h 15m", "Duration_Mins": 555, "Fare_INR": 305, "Frequency": "Daily", "Seats_Available": "14 seats (SL/3A AVL)"},
    {"Mode": "Bus", "From": "Kolhapur", "To": "Ichalkaranji", "Departure": "09:00 AM", "Service_Name": "KMT / MSRTC Shuttle", "Boarding_Point": "Kolhapur CBS", "Duration_Text": "50 mins", "Duration_Mins": 50, "Fare_INR": 45, "Frequency": "Every 25 mins", "Seats_Available": "30 seats available"},
]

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

# Comprehensive Platform Terms & Conditions
TERMS_AND_CONDITIONS_SECTIONS = [
    (
        "1. Strictly No Refund Policy",
        "All 50% advance payments, seat reservation splits, and peer-to-peer courier facilitation fees paid through SahaPravas are strictly NON-REFUNDABLE once confirmed. No refunds or credits will be issued for rider cancellations, no-shows, late arrivals, or changes in personal travel plans."
    ),
    (
        "2. No Platform Liability for Ride Cancellations or Delays",
        "SahaPravas operates solely as a peer-to-peer discovery and coordination platform connecting independent commuters and students. SahaPravas is NOT responsible or liable if a host/driver cancels, reschedules, delays, alters the route, or fails to complete a ride or courier delivery, nor for any missed trains, buses, exams, or indirect losses."
    ),
    (
        "3. Non-Commercial Peer Fuel-Cost Sharing",
        "All Bike Pool and Carpool contributions are strictly capped at or below the local MSRTC bus ticket fare for the route to ensure non-commercial fuel-cost sharing only. Commercial taxi operations on private plates are strictly prohibited."
    ),
    (
        "4. Authentic Identity & Student College ID Verification",
        "Users must register with valid mobile numbers and authentic College ID credentials. Submitting forged student IDs, impersonating another student, or providing inaccurate vehicle registration numbers will result in immediate permanent suspension."
    ),
    (
        "5. Peer-to-Peer Courier & Parcel Restrictions",
        "Senders bear complete legal responsibility for declared parcel contents. Shipping illegal, contraband, flammable, hazardous, perishable, or high-value cash/jewelry items is strictly prohibited. Hosts retain the right to inspect unsealed packages before pickup."
    ),
    (
        "6. Road Safety, Helmets & Legal Compliance",
        "Ride hosts must possess a valid Driving License, Registration Certificate (RC), PUC, and active motor insurance. Two-wheeler riders and pillion passengers must wear ISI-certified helmets, and car occupants must wear seatbelts in compliance with the Indian Motor Vehicles Act."
    ),
    (
        "7. Third-Party Public Transit Bookings (MSRTC & IRCTC)",
        "External booking buttons redirect users to official MSRTC (npublic.msrtcors.com) and Indian Railways IRCTC (irctc.co.in) portals. Ticket issuance, live berth/seat allocation, and railway/bus refunds are governed exclusively by MSRTC and Indian Railways policies."
    ),
]


def get_initial_pools(today_date):
    """Returns initial peer-to-peer Bike & Car Pool listings."""
    tomorrow_date = today_date + timedelta(days=1)
    return [
        {
            "id": "RIDE-101",
            "type": "Bike Pool",
            "driver": "Omkar Jadhav (WCE IT)",
            "rating": 4.9,
            "trips": 34,
            "phone": "+91 98230 45120",
            "verified": True,
            "student_verified": True,
            "college_name": "WCE Sangli",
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
            "accepts_courier": True,
        },
        {
            "id": "RIDE-102",
            "type": "Bike Pool",
            "driver": "Pratiksha Shinde (WCE)",
            "rating": 4.8,
            "trips": 19,
            "phone": "+91 97641 88219",
            "verified": True,
            "student_verified": True,
            "college_name": "WCE Sangli",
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
            "accepts_courier": True,
        },
        {
            "id": "RIDE-103",
            "type": "Carpool",
            "driver": "Aarav Patil (WCE Alumni)",
            "rating": 4.9,
            "trips": 52,
            "phone": "+91 94220 71345",
            "verified": True,
            "student_verified": False,
            "college_name": "",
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
            "accepts_courier": True,
        },
        {
            "id": "RIDE-104",
            "type": "Carpool",
            "driver": "Sneha Kulkarni",
            "rating": 4.7,
            "trips": 27,
            "phone": "+91 98502 63910",
            "verified": True,
            "student_verified": False,
            "college_name": "",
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
            "accepts_courier": True,
        },
    ]