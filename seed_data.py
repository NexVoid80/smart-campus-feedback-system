"""
Seed Data Script for Campus Service Feedback System (PS-18)
Initializes services catalog and generates realistic sample feedback and responses.
"""
import random
from datetime import datetime, timedelta
import models

SERVICES = [
    {
        "name": "Dining Services & Cafeterias",
        "category": "Food & Dining",
        "description": "Main dining halls, food courts, and campus cafes offering meal plans and daily dining options.",
        "icon": "fa-utensils",
        "location": "Student Center & West Campus Hall",
        "contact_email": "dining@campus.edu",
        "operating_hours": "Mon-Sun: 7:00 AM - 10:00 PM"
    },
    {
        "name": "University Library & Study Spaces",
        "category": "Academics",
        "description": "Central library, private study pods, research databases, book lending, and 24/7 quiet study zones.",
        "icon": "fa-book-open",
        "location": "Central Quad Building B",
        "contact_email": "library@campus.edu",
        "operating_hours": "Open 24/7 for students"
    },
    {
        "name": "IT & Tech Support Helpdesk",
        "category": "Technology",
        "description": "Campus Wi-Fi connectivity, software licensing, student email, printing services, and hardware troubleshooting.",
        "icon": "fa-laptop-code",
        "location": "Tech Hub, Room 104",
        "contact_email": "itsupport@campus.edu",
        "operating_hours": "Mon-Fri: 8:00 AM - 8:00 PM, Sat: 10:00 AM - 4:00 PM"
    },
    {
        "name": "Facilities & Maintenance",
        "category": "Campus Operations",
        "description": "Campus cleanliness, classroom repair, HVAC, restroom upkeep, lighting, and general building maintenance.",
        "icon": "fa-tools",
        "location": "Physical Plant Bldg 3",
        "contact_email": "facilities@campus.edu",
        "operating_hours": "Emergency Dispatch 24/7"
    },
    {
        "name": "Campus Housing & Residence Life",
        "category": "Residential",
        "description": "Dormitory accommodations, roommate matching, resident assistant support, and hall community events.",
        "icon": "fa-building",
        "location": "ResLife Office, North Tower",
        "contact_email": "housing@campus.edu",
        "operating_hours": "Mon-Fri: 8:30 AM - 5:00 PM"
    },
    {
        "name": "Health & Counseling Services",
        "category": "Wellness",
        "description": "Primary healthcare, mental health therapy, urgent health clinic, immunizations, and wellness workshops.",
        "icon": "fa-heart-pulse",
        "location": "Student Wellness Center",
        "contact_email": "healthcenter@campus.edu",
        "operating_hours": "Mon-Fri: 8:00 AM - 6:00 PM"
    },
    {
        "name": "Campus Transportation & Shuttles",
        "category": "Transit",
        "description": "Campus shuttle buses, commuter parking permits, bike share stations, and evening safe ride services.",
        "icon": "fa-bus",
        "location": "Transit Center, Lot 4",
        "contact_email": "shuttle@campus.edu",
        "operating_hours": "Daily: 6:30 AM - 1:30 AM"
    },
    {
        "name": "Career & Internship Center",
        "category": "Student Success",
        "description": "Resume reviews, mock interviews, campus job fairs, employer networking, and career advising appointments.",
        "icon": "fa-briefcase",
        "location": "Career Pavilion, 2nd Floor",
        "contact_email": "careers@campus.edu",
        "operating_hours": "Mon-Fri: 9:00 AM - 5:00 PM"
    }
]

SAMPLE_FEEDBACK = [
    # Dining
    {"service": "Dining Services & Cafeterias", "rating": 4, "cleanliness": 4, "speed": 3, "staff": 5, "accessibility": 5, "tag": "Food Quality", "comments": "The salad bar is always fresh, and staff are very friendly. However, wait times during 12:30 PM peak lunch rush can be quite long.", "days_ago": 1, "status": "In Progress", "response": "Thank you for your review! We are deploying an additional cashier during the 12:00-1:30 PM rush starting next week."},
    {"service": "Dining Services & Cafeterias", "rating": 2, "cleanliness": 2, "speed": 2, "staff": 3, "accessibility": 4, "tag": "Cleanliness", "comments": "Several tables in the west dining hall were dirty and trash bins were overflowing yesterday evening.", "days_ago": 3, "status": "Resolved", "response": "We have increased the evening custodial rounds schedule to every 30 minutes in the west dining hall."},
    {"service": "Dining Services & Cafeterias", "rating": 5, "cleanliness": 5, "speed": 4, "staff": 5, "accessibility": 5, "tag": "Menu Variety", "comments": "Love the new vegan options introduced this semester! Great job to the culinary team.", "days_ago": 5, "status": "New", "response": None},
    {"service": "Dining Services & Cafeterias", "rating": 3, "cleanliness": 3, "speed": 3, "staff": 4, "accessibility": 4, "tag": "Pricing & Value", "comments": "Coffee prices are good, but portion sizes for hot meal combos feel slightly small for the price.", "days_ago": 8, "status": "Under Review", "response": "Our dining committee is currently reviewing combo portions with the catering provider."},

    # Library
    {"service": "University Library & Study Spaces", "rating": 5, "cleanliness": 5, "speed": 5, "staff": 5, "accessibility": 5, "tag": "Study Space", "comments": "The 3rd floor quiet zone is phenomenal for studying. Power outlets at every desk are a lifesaver.", "days_ago": 2, "status": "Resolved", "response": "Glad you find the 3rd floor study space helpful! More ergonomic chairs are coming next month."},
    {"service": "University Library & Study Spaces", "rating": 4, "cleanliness": 4, "speed": 4, "staff": 5, "accessibility": 4, "tag": "Resources", "comments": "Research librarians are extraordinarily helpful with citation styling. Would be great to have 2 more group study rooms.", "days_ago": 4, "status": "In Progress", "response": "We are currently converting room 204 into two additional reservable study rooms."},
    {"service": "University Library & Study Spaces", "rating": 2, "cleanliness": 3, "speed": 2, "staff": 3, "accessibility": 2, "tag": "Noise Levels", "comments": "Group conversations in the designated quiet zone on Floor 2 were very loud and not enforced by staff.", "days_ago": 6, "status": "Under Review", "response": "Student monitors have been briefed to do more frequent noise compliance walk-throughs."},
    {"service": "University Library & Study Spaces", "rating": 5, "cleanliness": 5, "speed": 5, "staff": 5, "accessibility": 5, "tag": "Equipment", "comments": "Dual-monitor workstations in the digital lab work seamlessly. Thank you!", "days_ago": 9, "status": "New", "response": None},

    # IT Support
    {"service": "IT & Tech Support Helpdesk", "rating": 5, "cleanliness": 5, "speed": 5, "staff": 5, "accessibility": 5, "tag": "Helpdesk Support", "comments": "Alex at the walk-in tech desk fixed my Eduroam Wi-Fi configuration within 5 minutes. Outstanding service!", "days_ago": 1, "status": "Resolved", "response": "Thank you! We will pass your commendation to Alex and our student support desk."},
    {"service": "IT & Tech Support Helpdesk", "rating": 1, "cleanliness": 4, "speed": 1, "staff": 2, "accessibility": 3, "tag": "Network / Wi-Fi", "comments": "Wi-Fi in Science Hall room 301 keeps dropping every 10 minutes during lectures. Makes taking notes impossible.", "days_ago": 2, "status": "In Progress", "response": "Our network engineers identified a degraded wireless access point in Sci 301 and have dispatched replacement hardware."},
    {"service": "IT & Tech Support Helpdesk", "rating": 4, "cleanliness": 4, "speed": 4, "staff": 5, "accessibility": 4, "tag": "Printing Services", "comments": "Campus printing software is very easy to use from my phone. Occasionally out of toner in the art building.", "days_ago": 7, "status": "Resolved", "response": "Art building printers have been refilled with high-capacity cartridges."},

    # Facilities
    {"service": "Facilities & Maintenance", "rating": 1, "cleanliness": 1, "speed": 1, "staff": 3, "accessibility": 1, "tag": "HVAC / Temperature", "comments": "Classroom B12 heating is stuck on high. It is over 80 degrees in the room and difficult to focus during 2-hour exams.", "days_ago": 1, "status": "In Progress", "response": "Work order #4829 has been created for HVAC technicians to calibrate the thermostat valve today."},
    {"service": "Facilities & Maintenance", "rating": 4, "cleanliness": 4, "speed": 4, "staff": 4, "accessibility": 5, "tag": "Cleanliness", "comments": "Campus walkways were cleared of snow and salted very early in the morning. Appreciate the safety care.", "days_ago": 5, "status": "New", "response": None},
    {"service": "Facilities & Maintenance", "rating": 2, "cleanliness": 2, "speed": 2, "staff": 3, "accessibility": 2, "tag": "Restroom Maintenance", "comments": "Hand dryer in Engineering Bldg 1st floor mens restroom has been broken for two weeks.", "days_ago": 8, "status": "Resolved", "response": "Replacement dryer unit installed on August 15th."},

    # Housing
    {"service": "Campus Housing & Residence Life", "rating": 4, "cleanliness": 4, "speed": 3, "staff": 5, "accessibility": 4, "tag": "RA Support", "comments": "Resident advisors on floor 4 are awesome and organized great welcome events. Laundry room app works smoothly.", "days_ago": 3, "status": "New", "response": None},
    {"service": "Campus Housing & Residence Life", "rating": 2, "cleanliness": 2, "speed": 2, "staff": 3, "accessibility": 3, "tag": "Maintenance Requests", "comments": "Submitted a request for a leaky sink 5 days ago and still waiting on a repair slot.", "days_ago": 6, "status": "In Progress", "response": "Plumbing contractor is scheduled to inspect South Hall rooms tomorrow morning."},

    # Health & Counseling
    {"service": "Health & Counseling Services", "rating": 5, "cleanliness": 5, "speed": 5, "staff": 5, "accessibility": 5, "tag": "Counseling", "comments": "The counselor was compassionate and gave me practical strategies for managing exam stress. Highly recommend.", "days_ago": 2, "status": "Resolved", "response": "We are proud of our mental health counseling team and glad you felt supported."},
    {"service": "Health & Counseling Services", "rating": 3, "cleanliness": 5, "speed": 2, "staff": 5, "accessibility": 4, "tag": "Appointment Availability", "comments": "Staff and doctors are very kind, but booking a non-urgent appointment took almost 2 weeks due to full slots.", "days_ago": 7, "status": "Under Review", "response": "We are expanding walk-in triage hours starting next Monday."},

    # Transportation
    {"service": "Campus Transportation & Shuttles", "rating": 4, "cleanliness": 4, "speed": 4, "staff": 4, "accessibility": 4, "tag": "Shuttle Tracking", "comments": "The live GPS bus tracker in the app is super accurate and makes commuting to North Campus much easier.", "days_ago": 1, "status": "New", "response": None},
    {"service": "Campus Transportation & Shuttles", "rating": 2, "cleanliness": 3, "speed": 1, "staff": 3, "accessibility": 3, "tag": "Schedule Adherence", "comments": "Route 3 evening shuttle was skipped twice on Tuesday night leaving several students waiting in the rain.", "days_ago": 4, "status": "In Progress", "response": "Transit supervisor is investigating the GPS log for Route 3 Tuesday night shifts."},

    # Career Center
    {"service": "Career & Internship Center", "rating": 5, "cleanliness": 5, "speed": 5, "staff": 5, "accessibility": 5, "tag": "Resume Review", "comments": "Had my resume reviewed by Sarah. She gave actionable feedback that helped me land a summer internship interview!", "days_ago": 3, "status": "Resolved", "response": "Congratulations on landing your interview! Wishing you the best of luck."},
    {"service": "Career & Internship Center", "rating": 4, "cleanliness": 5, "speed": 4, "staff": 5, "accessibility": 4, "tag": "Career Fair", "comments": "The STEM career fair was well organized with top companies. Would like a digital map of company booths next time.", "days_ago": 9, "status": "Under Review", "response": "We are implementing an interactive floor plan for the upcoming Spring Fair."}
]

def seed_database():
    models.init_db()
    conn = models.get_db_connection()
    cursor = conn.cursor()

    # Clear existing data to ensure clean idempotency
    cursor.execute('DELETE FROM feedback_responses')
    cursor.execute('DELETE FROM feedback')
    cursor.execute('DELETE FROM services')
    conn.commit()

    service_name_to_id = {}
    for s in SERVICES:
        cursor.execute('''
        INSERT INTO services (name, category, description, icon, location, contact_email, operating_hours, is_active)
        VALUES (?, ?, ?, ?, ?, ?, ?, 1)
        ''', (s["name"], s["category"], s["description"], s["icon"], s["location"], s["contact_email"], s["operating_hours"]))
        service_name_to_id[s["name"]] = cursor.lastrowid

    # Insert sample feedbacks
    now = datetime.utcnow()
    for fb in SAMPLE_FEEDBACK:
        service_id = service_name_to_id[fb["service"]]
        created_time = now - timedelta(days=fb["days_ago"], hours=random.randint(1, 12), minutes=random.randint(5, 55))
        created_time_str = created_time.strftime('%Y-%m-%d %H:%M:%S')
        resolved_time_str = (created_time + timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S') if fb["status"] == "Resolved" else None

        sentiment = 'positive' if fb["rating"] >= 4 else ('negative' if fb["rating"] <= 2 else 'neutral')
        is_urgent = 1 if fb["rating"] <= 2 else 0

        code = f"FB-{random.randint(10000000, 99999999)}"

        cursor.execute('''
        INSERT INTO feedback (
            tracking_code, service_id, rating, aspect_cleanliness, aspect_speed,
            aspect_staff, aspect_accessibility, comments, category_tag,
            sentiment, is_urgent, status, created_at, resolved_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            code, service_id, fb["rating"], fb["cleanliness"], fb["speed"],
            fb["staff"], fb["accessibility"], fb["comments"], fb["tag"],
            sentiment, is_urgent, fb["status"], created_time_str, resolved_time_str
        ))
        feedback_id = cursor.lastrowid

        if fb.get("response"):
            resp_time = (created_time + timedelta(hours=random.randint(2, 18))).strftime('%Y-%m-%d %H:%M:%S')
            cursor.execute('''
            INSERT INTO feedback_responses (feedback_id, responder_name, responder_role, message, created_at)
            VALUES (?, ?, ?, ?, ?)
            ''', (feedback_id, "Campus Service Management", "Service Manager", fb["response"], resp_time))

    # Generate additional randomized historical feedback over the past 30 days for rich analytics
    categories_by_service = {
        "Dining Services & Cafeterias": ["Food Quality", "Speed of Service", "Cleanliness", "Menu Variety", "Staff", "Dietary Needs"],
        "University Library & Study Spaces": ["Quiet Study", "Resource Availability", "Wi-Fi", "Hours", "Seating", "Lighting"],
        "IT & Tech Support Helpdesk": ["Response Time", "Wi-Fi Quality", "Account Support", "Hardware", "Printing", "Classroom Tech"],
        "Facilities & Maintenance": ["HVAC / Heating", "Restrooms", "Classroom Cleanliness", "Lighting", "Trash Disposal", "Repairs"],
        "Campus Housing & Residence Life": ["Noise Levels", "RA Assistance", "Room Condition", "Laundry", "Common Areas", "Check-in"],
        "Health & Counseling Services": ["Wait Time", "Doctor Care", "Counseling", "Pharmacy", "Scheduling", "Staff"],
        "Campus Transportation & Shuttles": ["Punctuality", "Bus Condition", "Route Coverage", "App Tracking", "Safety", "Crowding"],
        "Career & Internship Center": ["Advising Quality", "Job Listings", "Workshops", "Fair Organization", "Resource Access"]
    }

    positive_comments = [
        "Prompt service and very helpful staff.",
        "Very clean and well maintained facility today.",
        "Smooth experience without any hassle.",
        "Really appreciate the student-centric approach.",
        "Great improvement compared to last semester!",
        "Excellent support when I was stuck."
    ]

    negative_comments = [
        "Waited longer than expected during peak hours.",
        "Could use more frequent restocking and cleaning.",
        "Staff was overwhelmed and lines were long.",
        "Technical glitch took too long to get resolved.",
        "Lighting was dim and need faster attention."
    ]

    for day_offset in range(1, 30):
        # 1 to 4 reviews per day
        for _ in range(random.randint(1, 4)):
            service_name = random.choice(list(service_name_to_id.keys()))
            service_id = service_name_to_id[service_name]
            rating = random.choices([1, 2, 3, 4, 5], weights=[0.08, 0.12, 0.20, 0.35, 0.25])[0]
            
            aspect_clean = min(5, max(1, rating + random.randint(-1, 1)))
            aspect_spd = min(5, max(1, rating + random.randint(-1, 1)))
            aspect_stf = min(5, max(1, rating + random.randint(-1, 1)))
            aspect_acc = min(5, max(1, rating + random.randint(-1, 1)))

            tag = random.choice(categories_by_service.get(service_name, ["General"]))
            
            if rating >= 4:
                comment = random.choice(positive_comments)
                sentiment = 'positive'
                is_urgent = 0
                status = random.choice(['New', 'Resolved', 'In Progress'])
            elif rating <= 2:
                comment = random.choice(negative_comments)
                sentiment = 'negative'
                is_urgent = 1
                status = random.choice(['New', 'In Progress', 'Under Review', 'Resolved'])
            else:
                comment = "Average experience overall, moderate satisfaction."
                sentiment = 'neutral'
                is_urgent = 0
                status = random.choice(['New', 'Resolved', 'In Progress'])

            code = f"FB-{random.randint(10000000, 99999999)}"
            c_time = now - timedelta(days=day_offset, hours=random.randint(1, 23), minutes=random.randint(1, 59))
            c_str = c_time.strftime('%Y-%m-%d %H:%M:%S')
            r_str = (c_time + timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S') if status == 'Resolved' else None

            cursor.execute('''
            INSERT INTO feedback (
                tracking_code, service_id, rating, aspect_cleanliness, aspect_speed,
                aspect_staff, aspect_accessibility, comments, category_tag,
                sentiment, is_urgent, status, created_at, resolved_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                code, service_id, rating, aspect_clean, aspect_spd,
                aspect_stf, aspect_acc, comment, tag,
                sentiment, is_urgent, status, c_str, r_str
            ))

    conn.commit()
    conn.close()
    print("Database successfully initialized and seeded with rich campus feedback data.")

if __name__ == "__main__":
    seed_database()
