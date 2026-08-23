import os
import json
import time
from flask import Flask, render_template, jsonify, request, session, redirect, url_for

app = Flask(__name__)
app.secret_key = "rhythms_fine_arts_cms_secret_key_2026"

# ADMIN & ROLE SECURITY CONFIG
ADMIN_STATE = {
    "username": "Rhythms",
    "password": "2026",
    "q1_answer": "elalatex",  # ElavateX
    "q2_answer": "2026"
}

AUDIT_LOGS = [
    {"timestamp": "2026-08-23 14:00:00", "action": "Multi-Role Portal Initialized", "user": "System"}
]

# FACULTY DATABASE
FACULTY_DB = {
    "FAC-101": {
        "id": "FAC-101",
        "name": "Guru Ramanathan",
        "email": "ramanathan@rhythmsbangalore.com",
        "dept": "Carnatic Vocal & Violin",
        "password": "faculty123",
        "avatar": "/static/images/logo.jpg",
        "students": ["STD-2026-01", "STD-2026-02"]
    }
}

# APPLICANTS DATABASE
APPLICANTS_DB = [
    {
        "id": "APP-1001",
        "temp_password": "app123",
        "date": "2026-08-23 11:30",
        "name": "Aarav Sharma",
        "dob": "2005-04-12",
        "guardian": "Sanjay Sharma",
        "phone": "+91 9876543210",
        "email": "aarav@example.com",
        "course": "Keyboard & Piano",
        "branch": "Sanjaynagar",
        "status": "Pending",
        "id_proof": "Aadhaar Card #8821-4412-9901",
        "photo_avatar": "/static/images/logo.jpg",
        "cert_doc": "Trinity Grade 2 Piano Marksheet",
        "avatar": "/static/images/logo.jpg",
        "admin_notes": [
            {"sender": "Admissions Office", "timestamp": "2026-08-23 11:35", "text": "Application received under preliminary review."}
        ],
        "student_credentials": None
    },
    {
        "id": "APP-1002",
        "temp_password": "app123",
        "date": "2026-08-23 12:45",
        "name": "Meera Iyer",
        "dob": "2004-09-18",
        "guardian": "Ramesh Iyer",
        "phone": "+91 9845012345",
        "email": "meera@example.com",
        "course": "Carnatic Vocal",
        "branch": "Jayanagar",
        "status": "Confirmed",
        "id_proof": "Passport #K8819204",
        "photo_avatar": "/static/images/logo.jpg",
        "cert_doc": "Junior Karnatak Music Vidwat Cert",
        "avatar": "/static/images/logo.jpg",
        "admin_notes": [
            {"sender": "Admissions Office", "timestamp": "2026-08-23 12:50", "text": "Congratulations! Your admission seat is CONFIRMED. Student ID: STD-2026-01 | Initial Password: student123"}
        ],
        "student_credentials": {
            "student_id": "STD-2026-01",
            "student_password": "student123"
        }
    }
]

# STUDENTS DATABASE (Generated from Confirmed Applicants)
STUDENTS_DB = {
    "STD-2026-01": {
        "id": "STD-2026-01",
        "applicant_id": "APP-1002",
        "password": "student123",
        "name": "Meera Iyer",
        "email": "meera@example.com",
        "phone": "+91 9845012345",
        "course": "Carnatic Vocal Diploma",
        "branch": "Jayanagar Branch",
        "batch": "Weekend Morning Batch",
        "attendance": "96%",
        "fee_status": "Paid & Certified",
        "instructor": "Guru Ramanathan",
        "avatar": "/static/images/logo.jpg"
    }
}

# SHARED CATALOG & BRANCHES
COURSES_DATA = [
    {
        "id": 1,
        "name": "Keyboard & Piano",
        "category": "diploma",
        "mode": "Both (In-person & Online)",
        "level": "Beginner to Maestro",
        "certification": "Trinity College London / University Recognized",
        "description": "Comprehensive practical & theoretical training in Western classical, light music, and contemporary piano styles.",
        "icon": "fa-keyboard"
    },
    {
        "id": 2,
        "name": "Carnatic Vocal",
        "category": "diploma",
        "mode": "Both (In-person & Online)",
        "level": "Grade 1 to Post-Graduation",
        "certification": "KSEEB & University Credits",
        "description": "Authentic classical South Indian vocal training covering Raga system, Varnams, Kritis, and Manodharma improvisation.",
        "icon": "fa-microphone-alt"
    },
    {
        "id": 3,
        "name": "Acoustic & Electric Guitar",
        "category": "diversified",
        "mode": "Both (In-person & Online)",
        "level": "Beginner to Advanced",
        "certification": "Trinity Rock & Pop Accredited",
        "description": "Master chords, scales, fingerpicking, rhythm tracks, soloing, and music theory across Rock, Pop, and Blues.",
        "icon": "fa-guitar"
    },
    {
        "id": 4,
        "name": "Bharatanatyam Dance",
        "category": "diploma",
        "mode": "In-person at Branch",
        "level": "Junior, Senior & Vidwat",
        "certification": "Bangiya Sangeet Parishad / KSEEB",
        "description": "Traditional Indian classical dance emphasizing Adavus, Nritta, Abhinaya, and stage performance mastery.",
        "icon": "fa-person-dots-from-line"
    }
]

BRANCHES_DATA = [
    {
        "id": "sanjaynagarr",
        "name": "Sanjaynagar (Head Office)",
        "address": "#91, AECS Layout, Nagashetty Halli, Sanjaynagar, Bangalore - 560094",
        "phone": "+91 9902789600 / 9482009314",
        "email": "admin@rhythmsbangalore.com",
        "facilities": ["Recording Studio", "Jam Room", "120-Seat Auditorium", "Synthesizer Lab"],
        "timing": "Mon - Sun: 9:00 AM - 8:30 PM"
    },
    {
        "id": "jayanagar",
        "name": "Jayanagar Branch",
        "address": "#754, 4th Block, 11th Main, Jayanagar, Bangalore - 560041",
        "phone": "+91 9880123453",
        "email": "jayanagar@rhythmsbangalore.com",
        "facilities": ["Violin & Strings Lab", "Bharatanatyam Floor"],
        "timing": "Mon - Sun: 9:30 AM - 8:30 PM"
    }
]

INQUIRIES_DB = [
    {
        "date": "2026-08-23 10:15",
        "name": "Rohan Gupta",
        "email": "rohan@techcorp.com",
        "type": "Corporate Packages",
        "message": "Looking for music workshop for 50 employees."
    }
]

CERTIFICATES_DB = {
    "RHY-2025-884": {"student": "Ananya Ramachandran", "course": "Carnatic Vocal Diploma", "grade": "Distinction", "issue_date": "15-May-2025", "status": "VERIFIED & AUTHENTIC"}
}

def log_audit(action, user="Admin"):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    AUDIT_LOGS.insert(0, {"timestamp": ts, "action": action, "user": user})

# ==========================================================================
# PUBLIC & UNIFIED LOGIN ROUTES
# ==========================================================================
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/login")
def login_portal():
    return render_template("login.html")

@app.route("/admin")
def admin_page():
    if session.get("role") != "admin":
        return redirect(url_for("login_portal"))
    return render_template("admin.html")

@app.route("/faculty")
def faculty_page():
    if session.get("role") != "faculty":
        return redirect(url_for("login_portal"))
    return render_template("faculty.html")

@app.route("/applicant")
def applicant_page():
    if session.get("role") != "applicant":
        return redirect(url_for("login_portal"))
    return render_template("applicant.html")

@app.route("/student")
def student_page():
    if session.get("role") != "student":
        return redirect(url_for("login_portal"))
    return render_template("student.html")

@app.route("/api/courses", methods=["GET"])
def get_courses():
    return jsonify({"status": "success", "count": len(COURSES_DATA), "courses": COURSES_DATA})

@app.route("/api/branches", methods=["GET"])
def get_branches():
    return jsonify({"status": "success", "branches": BRANCHES_DATA})

@app.route("/api/verify-certificate", methods=["POST"])
def verify_certificate():
    data = request.get_json() or request.form
    code = data.get("cert_id", "").strip().upper()
    if code in CERTIFICATES_DB:
        info = CERTIFICATES_DB[code]
        return jsonify({
            "status": "success",
            "found": True,
            "message": f"Certificate Verified! Issued to {info['student']} for '{info['course']}' ({info['grade']}) on {info['issue_date']}.",
            "details": info
        })
    return jsonify({"status": "success", "found": False, "message": "Certificate not found."})

@app.route("/api/apply", methods=["POST"])
def apply_course():
    data = request.get_json() or request.form
    name = data.get("name", "Applicant")
    course = data.get("course", "Fine Arts")
    branch = data.get("branch", "Sanjaynagar")
    
    app_id = f"APP-{1000 + len(APPLICANTS_DB) + 1}"
    temp_pass = "app123"
    
    app_record = {
        "id": app_id,
        "temp_password": temp_pass,
        "date": time.strftime("%Y-%m-%d %H:%M"),
        "name": name,
        "dob": data.get("dob", "2006-01-01"),
        "guardian": data.get("guardian", "Parent/Guardian"),
        "phone": data.get("phone", ""),
        "email": data.get("email", ""),
        "course": course,
        "branch": branch,
        "status": "Pending",
        "id_proof": data.get("id_proof", "Aadhaar Card Submitted"),
        "photo_avatar": data.get("photo_avatar", "/static/images/logo.jpg"),
        "cert_doc": data.get("cert_doc", "Prior Marksheet / Cert Submitted"),
        "avatar": data.get("photo_avatar", "/static/images/logo.jpg"),
        "admin_notes": [
            {"sender": "Admissions Office", "timestamp": time.strftime("%Y-%m-%d %H:%M"), "text": "Application received and submitted to Academic Board for review."}
        ],
        "student_credentials": None
    }
    APPLICANTS_DB.insert(0, app_record)
    log_audit(f"New Admission Application {app_id} submitted by {name}", user="Applicant")
    
    return jsonify({
        "status": "success",
        "message": f"Thank you {name}! Application received. Your Applicant Reference ID is '{app_id}' and Temp Password is '{temp_pass}'. Login to track your status at /login!",
        "applicant_id": app_id,
        "temp_password": temp_pass
    })

@app.route("/api/inquiry", methods=["POST"])
def submit_inquiry():
    data = request.get_json() or request.form
    name = data.get("name", "Guest")
    inquiry_type = data.get("type", "General Info")
    INQUIRIES_DB.insert(0, {
        "date": time.strftime("%Y-%m-%d %H:%M"),
        "name": name,
        "email": data.get("email", ""),
        "type": inquiry_type,
        "message": data.get("message", "")
    })
    return jsonify({"status": "success", "message": f"Hello {name}, your inquiry has been received."})

# ==========================================================================
# UNIFIED MULTI-ROLE LOGIN API
# ==========================================================================
@app.route("/api/login/role", methods=["POST"])
def role_login():
    data = request.get_json() or request.form
    role = data.get("role", "").lower()
    user_id = data.get("user_id", "").strip()
    password = data.get("password", "").strip()

    # 1. ADMIN LOGIN
    if role == "admin":
        if user_id == ADMIN_STATE["username"] and password == ADMIN_STATE["password"]:
            session["role"] = "admin"
            session["user_id"] = user_id
            log_audit("Admin logged in via unified login", user="Admin")
            return jsonify({"status": "success", "role": "admin", "redirect": "/admin", "message": "Admin Login Successful!"})
        return jsonify({"status": "error", "message": "Invalid Admin Credentials."}), 401

    # 2. FACULTY LOGIN
    elif role == "faculty":
        if user_id in FACULTY_DB and FACULTY_DB[user_id]["password"] == password:
            session["role"] = "faculty"
            session["user_id"] = user_id
            log_audit(f"Faculty '{user_id}' logged in", user="Faculty")
            return jsonify({
                "status": "success", 
                "role": "faculty", 
                "redirect": "/faculty",
                "message": f"Welcome {FACULTY_DB[user_id]['name']}!",
                "data": FACULTY_DB[user_id]
            })
        return jsonify({"status": "error", "message": "Invalid Faculty ID or Password."}), 401

    # 3. APPLICANT LOGIN
    elif role == "applicant":
        app_rec = next((a for a in APPLICANTS_DB if a["id"] == user_id), None)
        if app_rec and app_rec["temp_password"] == password:
            session["role"] = "applicant"
            session["user_id"] = user_id
            log_audit(f"Applicant '{user_id}' logged in", user="Applicant")
            return jsonify({
                "status": "success", 
                "role": "applicant", 
                "redirect": "/applicant",
                "message": f"Welcome {app_rec['name']}!",
                "data": app_rec
            })
        return jsonify({"status": "error", "message": "Invalid Applicant ID or Password."}), 401

    # 4. STUDENT LOGIN
    elif role == "student":
        if user_id in STUDENTS_DB and STUDENTS_DB[user_id]["password"] == password:
            session["role"] = "student"
            session["user_id"] = user_id
            log_audit(f"Student '{user_id}' logged in", user="Student")
            return jsonify({
                "status": "success", 
                "role": "student", 
                "redirect": "/student",
                "message": f"Welcome Student {STUDENTS_DB[user_id]['name']}!",
                "data": STUDENTS_DB[user_id]
            })
        return jsonify({"status": "error", "message": "Invalid Student ID or Password."}), 401

    return jsonify({"status": "error", "message": "Invalid role requested."}), 400

# PASSWORD CHANGE FOR ANY ROLE
@app.route("/api/change-password/role", methods=["POST"])
def change_password_role():
    data = request.get_json() or request.form
    role = data.get("role", "").lower()
    user_id = data.get("user_id", "").strip()
    new_pass = data.get("new_password", "").strip()

    if len(new_pass) < 3:
        return jsonify({"status": "error", "message": "Password must be at least 3 characters."}), 400

    if role == "applicant":
        app_rec = next((a for a in APPLICANTS_DB if a["id"] == user_id), None)
        if app_rec:
            app_rec["temp_password"] = new_pass
            log_audit(f"Applicant '{user_id}' updated password", user="Applicant")
            return jsonify({"status": "success", "message": "Applicant password updated successfully!"})

    elif role == "student":
        if user_id in STUDENTS_DB:
            STUDENTS_DB[user_id]["password"] = new_pass
            log_audit(f"Student '{user_id}' updated password", user="Student")
            return jsonify({"status": "success", "message": "Student password updated successfully!"})

    elif role == "faculty":
        if user_id in FACULTY_DB:
            FACULTY_DB[user_id]["password"] = new_pass
            log_audit(f"Faculty '{user_id}' updated password", user="Faculty")
            return jsonify({"status": "success", "message": "Faculty password updated successfully!"})

    return jsonify({"status": "error", "message": "User account not found."}), 404

# ==========================================================================
# ADMIN CMS APIS (APPLICANT SEAT CONFIRMATION & FACULTY CREATION)
# ==========================================================================
@app.route("/admin/api/applicant/update-status", methods=["POST"])
def admin_update_applicant_status():
    data = request.get_json() or request.form
    app_id = data.get("applicant_id")
    action = data.get("action")  # 'confirm', 'pending', 'cancel'

    app_rec = next((a for a in APPLICANTS_DB if a["id"] == app_id), None)
    if not app_rec:
        return jsonify({"status": "error", "message": "Applicant record not found."}), 404

    if action == "confirm":
        app_rec["status"] = "Confirmed"
        std_id = f"STD-2026-0{len(STUDENTS_DB) + 1}"
        std_pass = "student123"
        
        STUDENTS_DB[std_id] = {
            "id": std_id,
            "applicant_id": app_id,
            "password": std_pass,
            "name": app_rec["name"],
            "email": app_rec["email"],
            "phone": app_rec["phone"],
            "course": app_rec["course"],
            "branch": app_rec["branch"],
            "batch": "Regular Batch 2026",
            "attendance": "100%",
            "fee_status": "Confirmed & Seat Booked",
            "instructor": "Guru Ramanathan",
            "avatar": app_rec.get("avatar", "/static/images/logo.jpg")
        }
        
        app_rec["student_credentials"] = {
            "student_id": std_id,
            "student_password": std_pass
        }
        if "admin_notes" not in app_rec:
            app_rec["admin_notes"] = []
            
        conf_msg = f"CONGRATULATIONS! Your admission seat is CONFIRMED. Your Student Registration ID is '{std_id}' and Initial Password is '{std_pass}'. You can now log into the Student Portal!"
        app_rec["admin_notes"].insert(0, {
            "sender": "Admissions Office",
            "timestamp": time.strftime("%Y-%m-%d %H:%M"),
            "text": conf_msg
        })
        
        log_audit(f"Admin CONFIRMED SEAT for Applicant {app_id}. Created Student Account {std_id} (Pass: {std_pass})", user="Admin")
        return jsonify({
            "status": "success",
            "message": f"Seat Confirmed! Student Account '{std_id}' created with initial password '{std_pass}'. Notification sent to Applicant dashboard.",
            "student_id": std_id,
            "student_password": std_pass
        })

    elif action == "pending":
        app_rec["status"] = "Pending"
        if "admin_notes" not in app_rec: app_rec["admin_notes"] = []
        app_rec["admin_notes"].insert(0, {
            "sender": "Admissions Office",
            "timestamp": time.strftime("%Y-%m-%d %H:%M"),
            "text": "Your application status is set to Pending / Action Required. Please check for specific instructions."
        })
        log_audit(f"Admin set Applicant {app_id} status to Pending", user="Admin")
        return jsonify({"status": "success", "message": f"Applicant {app_id} status updated to Pending."})

    elif action == "cancel":
        app_rec["status"] = "Cancelled"
        if "admin_notes" not in app_rec: app_rec["admin_notes"] = []
        app_rec["admin_notes"].insert(0, {
            "sender": "Admissions Office",
            "timestamp": time.strftime("%Y-%m-%d %H:%M"),
            "text": "Your admission application has been cancelled by the board."
        })
        log_audit(f"Admin CANCELLED Application {app_id}", user="Admin")
        return jsonify({"status": "success", "message": f"Application {app_id} has been cancelled."})

    return jsonify({"status": "error", "message": "Invalid action."}), 400

@app.route("/admin/api/applicant/send-message", methods=["POST"])
def admin_send_applicant_message():
    data = request.get_json() or request.form
    app_id = data.get("applicant_id")
    msg_text = data.get("message", "").strip()

    if not msg_text:
        return jsonify({"status": "error", "message": "Message text cannot be empty."}), 400

    app_rec = next((a for a in APPLICANTS_DB if a["id"] == app_id), None)
    if not app_rec:
        return jsonify({"status": "error", "message": "Applicant record not found."}), 404

    if "admin_notes" not in app_rec:
        app_rec["admin_notes"] = []

    app_rec["admin_notes"].insert(0, {
        "sender": "Admissions Office (Admin Direct Note)",
        "timestamp": time.strftime("%Y-%m-%d %H:%M"),
        "text": msg_text
    })

    log_audit(f"Admin sent message to Applicant {app_id}: '{msg_text[:30]}...'", user="Admin")
    return jsonify({"status": "success", "message": f"Message sent to Applicant {app_id} dashboard successfully!"})

@app.route("/api/applicant/update-profile", methods=["POST"])
def applicant_update_profile():
    if session.get("role") != "applicant":
        return jsonify({"status": "error", "message": "Unauthorized"}), 401
    
    app_id = session.get("user_id")
    app_rec = next((a for a in APPLICANTS_DB if a["id"] == app_id), None)
    if not app_rec:
        return jsonify({"status": "error", "message": "Applicant record not found."}), 404

    data = request.get_json() or request.form
    if "phone" in data and data["phone"]: app_rec["phone"] = data["phone"]
    if "email" in data and data["email"]: app_rec["email"] = data["email"]
    if "guardian" in data and data["guardian"]: app_rec["guardian"] = data["guardian"]
    if "id_proof" in data and data["id_proof"]: app_rec["id_proof"] = data["id_proof"]
    if "cert_doc" in data and data["cert_doc"]: app_rec["cert_doc"] = data["cert_doc"]
    if "photo_avatar" in data and data["photo_avatar"]: 
        app_rec["photo_avatar"] = data["photo_avatar"]
        app_rec["avatar"] = data["photo_avatar"]

    log_audit(f"Applicant {app_id} updated profile details and documents", user="Applicant")
    return jsonify({"status": "success", "message": "Application profile and documents updated successfully!"})

@app.route("/api/user/update-credentials", methods=["POST"])
def user_update_credentials():
    role = session.get("role")
    user_id = session.get("user_id")
    if not role or not user_id:
        return jsonify({"status": "error", "message": "Unauthorized"}), 401

    data = request.get_json() or request.form
    new_user_id = data.get("new_user_id", "").strip()
    new_pass = data.get("new_password", "").strip()

    if new_user_id and len(new_user_id) < 3:
        return jsonify({"status": "error", "message": "User ID must be at least 3 characters."}), 400
    if new_pass and len(new_pass) < 3:
        return jsonify({"status": "error", "message": "Password must be at least 3 characters."}), 400

    if role == "applicant":
        app_rec = next((a for a in APPLICANTS_DB if a["id"] == user_id), None)
        if app_rec:
            if new_user_id and new_user_id != user_id:
                app_rec["id"] = new_user_id
                session["user_id"] = new_user_id
            if new_pass:
                app_rec["temp_password"] = new_pass
            log_audit(f"Applicant updated credentials to ID: '{session['user_id']}'", user="Applicant")
            return jsonify({"status": "success", "message": "Applicant credentials updated successfully!"})

    elif role == "student":
        if user_id in STUDENTS_DB:
            std_rec = STUDENTS_DB[user_id]
            if new_user_id and new_user_id != user_id:
                STUDENTS_DB[new_user_id] = std_rec
                std_rec["id"] = new_user_id
                del STUDENTS_DB[user_id]
                session["user_id"] = new_user_id
            if new_pass:
                std_rec["password"] = new_pass
            log_audit(f"Student updated credentials to ID: '{session['user_id']}'", user="Student")
            return jsonify({"status": "success", "message": "Student credentials updated successfully!"})

    elif role == "faculty":
        if user_id in FACULTY_DB:
            fac_rec = FACULTY_DB[user_id]
            if new_user_id and new_user_id != user_id:
                FACULTY_DB[new_user_id] = fac_rec
                fac_rec["id"] = new_user_id
                del FACULTY_DB[user_id]
                session["user_id"] = new_user_id
            if new_pass:
                fac_rec["password"] = new_pass
            log_audit(f"Faculty updated credentials to ID: '{session['user_id']}'", user="Faculty")
            return jsonify({"status": "success", "message": "Faculty credentials updated successfully!"})

    elif role == "admin":
        if new_user_id:
            ADMIN_STATE["username"] = new_user_id
            session["user_id"] = new_user_id
        if new_pass:
            ADMIN_STATE["password"] = new_pass
        log_audit(f"Admin updated credentials to Username: '{session['user_id']}'", user="Admin")
        return jsonify({"status": "success", "message": "Admin credentials updated successfully!"})

    return jsonify({"status": "error", "message": "User record not found."}), 404

@app.route("/api/user/update-avatar", methods=["POST"])
def user_update_avatar():
    role = session.get("role")
    user_id = session.get("user_id")
    if not role or not user_id:
        return jsonify({"status": "error", "message": "Unauthorized"}), 401

    data = request.get_json() or request.form
    avatar_url = data.get("avatar", "").strip()
    if not avatar_url:
        return jsonify({"status": "error", "message": "Avatar URL/path is required."}), 400

    if role == "applicant":
        app_rec = next((a for a in APPLICANTS_DB if a["id"] == user_id), None)
        if app_rec:
            app_rec["avatar"] = avatar_url
            app_rec["photo_avatar"] = avatar_url
    elif role == "student" and user_id in STUDENTS_DB:
        STUDENTS_DB[user_id]["avatar"] = avatar_url
    elif role == "faculty" and user_id in FACULTY_DB:
        FACULTY_DB[user_id]["avatar"] = avatar_url

    log_audit(f"{role.capitalize()} '{user_id}' updated profile avatar", user=role.capitalize())
    return jsonify({"status": "success", "message": "Profile avatar updated successfully!", "avatar": avatar_url})

@app.route("/admin/api/faculty/create", methods=["POST"])
def admin_create_faculty():
    data = request.get_json() or request.form
    name = data.get("name")
    dept = data.get("dept")
    passw = data.get("password", "faculty123")
    
    fac_id = f"FAC-10{len(FACULTY_DB) + 1}"
    FACULTY_DB[fac_id] = {
        "id": fac_id,
        "name": name,
        "email": data.get("email", f"{fac_id.lower()}@rhythmsbangalore.com"),
        "dept": dept,
        "password": passw,
        "students": []
    }
    log_audit(f"Admin created Faculty Account {fac_id} for {name}", user="Admin")
    return jsonify({"status": "success", "message": f"Faculty Account '{fac_id}' created with password '{passw}'."})

@app.route("/admin/api/stats", methods=["GET"])
def admin_stats():
    return jsonify({
        "status": "success",
        "stats": {
            "applications_count": len(APPLICANTS_DB),
            "inquiries_count": len(INQUIRIES_DB),
            "courses_count": len(COURSES_DATA),
            "branches_count": len(BRANCHES_DATA),
            "faculty_count": len(FACULTY_DB),
            "students_count": len(STUDENTS_DB)
        },
        "applications": APPLICANTS_DB,
        "inquiries": INQUIRIES_DB,
        "courses": COURSES_DATA,
        "branches": BRANCHES_DATA,
        "faculty": list(FACULTY_DB.values()),
        "students": list(STUDENTS_DB.values()),
        "certificates": CERTIFICATES_DB,
        "logs": AUDIT_LOGS
    })

# SESSION AUTH CHECK & LOGOUT
@app.route("/api/me", methods=["GET"])
def get_current_user():
    role = session.get("role")
    user_id = session.get("user_id")
    if not role or not user_id:
        return jsonify({"status": "unauthenticated"}), 401
    
    data = None
    if role == "admin":
        data = {"username": ADMIN_STATE["username"]}
    elif role == "faculty" and user_id in FACULTY_DB:
        data = FACULTY_DB[user_id]
    elif role == "applicant":
        data = next((a for a in APPLICANTS_DB if a["id"] == user_id), None)
    elif role == "student" and user_id in STUDENTS_DB:
        data = STUDENTS_DB[user_id]
        
    return jsonify({"status": "success", "role": role, "user_id": user_id, "data": data})

@app.route("/api/logout", methods=["GET", "POST"])
@app.route("/admin/logout", methods=["GET", "POST"])
def logout():
    user_role = session.get("role", "User")
    user_id = session.get("user_id", "")
    session.clear()
    log_audit(f"{user_role} '{user_id}' logged out", user=user_role)
    return jsonify({"status": "success", "redirect": "/login", "message": "Logged out successfully."})

@app.route("/admin/api/course/add", methods=["POST"])
def admin_add_course():
    data = request.get_json() or request.form
    new_id = max([c["id"] for c in COURSES_DATA], default=0) + 1
    new_course = {
        "id": new_id,
        "name": data.get("name", "New Course"),
        "category": data.get("category", "diploma"),
        "mode": "Both (In-person & Online)",
        "level": data.get("level", "All Levels"),
        "certification": data.get("certification", "Recognized Certification"),
        "description": data.get("description", ""),
        "icon": "fa-music"
    }
    COURSES_DATA.append(new_course)
    log_audit(f"Admin added new course '{new_course['name']}'", user="Admin")
    return jsonify({"status": "success", "message": f"Course '{new_course['name']}' added successfully!"})

@app.route("/admin/api/course/delete/<int:cid>", methods=["POST"])
def admin_delete_course(cid):
    global COURSES_DATA
    COURSES_DATA = [c for c in COURSES_DATA if c["id"] != cid]
    log_audit(f"Admin deleted course ID {cid}", user="Admin")
    return jsonify({"status": "success", "message": f"Course ID {cid} deleted successfully."})

@app.route("/admin/api/branch/add", methods=["POST"])
def admin_add_branch():
    data = request.get_json() or request.form
    name = data.get("name", "New Branch")
    bid = name.lower().replace(" ", "")
    new_branch = {
        "id": bid,
        "name": name,
        "address": data.get("address", ""),
        "phone": data.get("phone", ""),
        "email": data.get("email", ""),
        "facilities": ["Standard Classroom"],
        "timing": "Mon - Sun: 9:00 AM - 8:00 PM"
    }
    BRANCHES_DATA.append(new_branch)
    log_audit(f"Admin added new branch '{name}'", user="Admin")
    return jsonify({"status": "success", "message": f"Branch '{name}' added successfully!"})

@app.route("/admin/api/branch/delete/<bid>", methods=["POST"])
def admin_delete_branch(bid):
    global BRANCHES_DATA
    BRANCHES_DATA = [b for b in BRANCHES_DATA if b["id"] != bid]
    log_audit(f"Admin deleted branch ID '{bid}'", user="Admin")
    return jsonify({"status": "success", "message": f"Branch '{bid}' deleted successfully."})

@app.route("/admin/api/certificate/add", methods=["POST"])
def admin_add_certificate():
    data = request.get_json() or request.form
    code = data.get("cert_code", "").strip().upper()
    if not code:
        return jsonify({"status": "error", "message": "Certificate code is required."}), 400
    CERTIFICATES_DB[code] = {
        "student": data.get("student", ""),
        "course": data.get("course", ""),
        "grade": data.get("grade", "Passed"),
        "issue_date": time.strftime("%d-%b-%Y"),
        "status": "VERIFIED & AUTHENTIC"
    }
    log_audit(f"Admin added certificate record '{code}' for {data.get('student')}", user="Admin")
    return jsonify({"status": "success", "message": f"Certificate record '{code}' saved to registry!"})

@app.route("/admin/api/forgot-password", methods=["POST"])
def admin_forgot_password():
    data = request.get_json() or request.form
    q1 = data.get("q1", "").strip().lower()
    q2 = data.get("q2", "").strip().lower()
    if q1 == ADMIN_STATE["q1_answer"].lower() and q2 == ADMIN_STATE["q2_answer"].lower():
        session["role"] = "admin"
        session["user_id"] = ADMIN_STATE["username"]
        log_audit("Admin identity verified via security questions", user="Admin")
        return jsonify({"status": "success", "message": f"Security verified! Admin session activated. Username: '{ADMIN_STATE['username']}'."})
    return jsonify({"status": "error", "message": "Incorrect answers to security questions."}), 401

@app.route("/admin/api/change-password", methods=["POST"])
def admin_change_password():
    data = request.get_json() or request.form
    new_pass = data.get("new_password", "").strip()
    if len(new_pass) < 3:
        return jsonify({"status": "error", "message": "Password must be at least 3 characters."}), 400
    ADMIN_STATE["password"] = new_pass
    log_audit("Admin updated password", user="Admin")
    return jsonify({"status": "success", "message": "Admin password updated successfully!"})

# FACULTY DASHBOARD DATA APIs
@app.route("/api/faculty/data", methods=["GET"])
def get_faculty_data():
    if session.get("role") != "faculty":
        return jsonify({"status": "error", "message": "Unauthorized"}), 401
    fac_id = session.get("user_id")
    fac = FACULTY_DB.get(fac_id)
    if not fac:
        return jsonify({"status": "error", "message": "Faculty not found"}), 404
    
    assigned_students = [STUDENTS_DB[sid] for sid in fac.get("students", []) if sid in STUDENTS_DB]
    schedules = [
        {"id": "SCH-101", "course": "Carnatic Vocal & Violin", "batch": "Weekend Morning", "timing": "Sat & Sun 10:00 AM - 12:00 PM", "room": "Studio A", "branch": "Jayanagar Branch"},
        {"id": "SCH-102", "course": "Violin Advanced", "batch": "Weekday Evening", "timing": "Tue & Thu 05:00 PM - 07:00 PM", "room": "Strings Lab", "branch": "Sanjaynagar"}
    ]
    return jsonify({
        "status": "success",
        "faculty": fac,
        "students": assigned_students,
        "schedules": schedules
    })

@app.route("/api/faculty/update-student", methods=["POST"])
def faculty_update_student():
    if session.get("role") != "faculty":
        return jsonify({"status": "error", "message": "Unauthorized"}), 401
    data = request.get_json() or request.form
    std_id = data.get("student_id")
    attendance = data.get("attendance")
    if std_id in STUDENTS_DB:
        if attendance:
            STUDENTS_DB[std_id]["attendance"] = attendance
        log_audit(f"Faculty updated student '{std_id}' attendance to {attendance}", user="Faculty")
        return jsonify({"status": "success", "message": f"Student '{std_id}' updated successfully!"})
    return jsonify({"status": "error", "message": "Student not found"}), 404

# APPLICANT DASHBOARD DATA API
@app.route("/api/applicant/data", methods=["GET"])
def get_applicant_data():
    if session.get("role") != "applicant":
        return jsonify({"status": "error", "message": "Unauthorized"}), 401
    app_id = session.get("user_id")
    app_rec = next((a for a in APPLICANTS_DB if a["id"] == app_id), None)
    if not app_rec:
        return jsonify({"status": "error", "message": "Applicant not found"}), 404
    
    branch_info = next((b for b in BRANCHES_DATA if b["name"].lower() in app_rec["branch"].lower() or app_rec["branch"].lower() in b["name"].lower()), BRANCHES_DATA[0])
    
    return jsonify({
        "status": "success",
        "applicant": app_rec,
        "branch": branch_info,
        "timeline": [
            {"step": "Application Submitted", "date": app_rec["date"], "done": True},
            {"step": "Academic Board Review", "date": "2026-08-23", "done": True},
            {"step": "Seat Confirmation & Allocation", "date": "In Progress", "done": app_rec["status"] == "Confirmed"},
            {"step": "Student ID & LMS Credentials Issue", "date": "Pending Confirmation", "done": app_rec["status"] == "Confirmed"}
        ]
    })

# STUDENT DASHBOARD DATA API
@app.route("/api/student/data", methods=["GET"])
def get_student_data():
    if session.get("role") != "student":
        return jsonify({"status": "error", "message": "Unauthorized"}), 401
    std_id = session.get("user_id")
    std = STUDENTS_DB.get(std_id)
    if not std:
        return jsonify({"status": "error", "message": "Student not found"}), 404
    
    cert = next((CERTIFICATES_DB[code] for code in CERTIFICATES_DB if CERTIFICATES_DB[code]["student"].lower() == std["name"].lower()), None)
    
    curriculum = [
        {"module": "Module 1: Fundamental Ragas & Pitch Control", "status": "Completed", "score": "100%"},
        {"module": "Module 2: Varnam Speed Practice & Rhythm Patterns", "status": "In Progress", "score": "92%"},
        {"module": "Module 3: Kritis & Manodharma Improvisation", "status": "Upcoming", "score": "--"}
    ]
    
    return jsonify({
        "status": "success",
        "student": std,
        "certificate": cert,
        "curriculum": curriculum
    })

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
