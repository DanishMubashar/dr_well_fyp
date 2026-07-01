# database.py
import sqlite3
import os
from datetime import datetime
from contextlib import contextmanager

DATABASE_PATH = "drwell.db"

# Remove existing database to start fresh (optional - comment this out if you want to keep existing data)
if os.path.exists(DATABASE_PATH):
    os.remove(DATABASE_PATH)

@contextmanager
def get_db_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()

def init_database():
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                user_type TEXT CHECK(user_type IN ('patient', 'doctor')) NOT NULL,
                full_name TEXT,
                phone TEXT,
                address TEXT,
                about TEXT,
                medical_history TEXT,
                is_profile_complete BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Doctors info table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS doctors_info (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER UNIQUE,
                specialty TEXT,
                qualification TEXT,
                experience_years INTEGER,
                consultation_fee REAL,
                available_days TEXT,
                available_time_start TEXT,
                available_time_end TEXT,
                clinic_name TEXT,
                clinic_address TEXT,
                city TEXT,
                state TEXT,
                zip_code TEXT,
                phone TEXT,
                email TEXT,
                rating REAL DEFAULT 4.5,
                total_reviews INTEGER DEFAULT 0,
                about TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        
        # Patients info
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS patients_info (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER UNIQUE,
                weight REAL,
                height REAL,
                allergies TEXT,
                blood_group TEXT,
                city TEXT,
                ongoing_conditions TEXT,
                current_medications TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        
        # Smart Medications table (auto-added)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS medications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                name TEXT,
                dosage TEXT,
                frequency TEXT,
                timing TEXT,
                duration_days INTEGER,
                food_restrictions TEXT,
                prescribed_by TEXT,
                status TEXT DEFAULT 'Active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        
        # Chat Sessions (Memory)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                session_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        
        # Chat Memory (Full conversation history)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_memory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                session_id TEXT,
                role TEXT,
                content TEXT,
                symptoms TEXT,
                diagnosis TEXT,
                medications TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        
        # Appointments
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER,
                doctor_id INTEGER,
                doctor_name TEXT,
                specialty TEXT,
                date TEXT,
                time TEXT,
                status TEXT DEFAULT 'Pending',
                symptoms TEXT,
                diagnosis TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (patient_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (doctor_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        
        # Insert sample doctors (Pakistani doctors, simple specialties, PKR fee)
        doctors_data = [
            ("dr_ayesha", "ayesha.raza@gmail.com", "pass123", "doctor", "Ayesha Raza",
             "Heart Specialist", "MBBS, FCPS Cardiology", 15, 3000,
             "Mon,Tue,Wed,Thu,Fri", "09:00", "17:00",
             "Karachi Heart Care Clinic", "Block 6, P.E.C.H.S", "Karachi", "Sindh", "75400",
             "+92 300 1234567", "ayesha.raza@gmail.com", 4.9, 128,
             "Expert heart specialist. Handles chest pain, heart attacks, high blood pressure."),
            ("dr_bilal", "bilal.ahmed@gmail.com", "pass123", "doctor", "Bilal Ahmed",
             "Heart Specialist", "MBBS, MD Cardiology", 12, 2500,
             "Mon,Tue,Wed,Thu,Fri,Sat", "10:00", "18:00",
             "City Heart Institute", "Gulberg III", "Lahore", "Punjab", "54000",
             "+92 301 2345678", "bilal.ahmed@gmail.com", 4.8, 95,
             "Heart specialist. Expert in cardiac emergencies and preventive cardiology."),
            ("dr_sana", "sana.tariq@gmail.com", "pass123", "doctor", "Sana Tariq",
             "Skin Specialist", "MBBS, MD Dermatology", 10, 2000,
             "Mon,Tue,Wed,Thu,Fri", "10:00", "18:00",
             "Glow Skin Care Center", "Clifton Block 5", "Karachi", "Sindh", "75600",
             "+92 302 3456789", "sana.tariq@gmail.com", 4.7, 87,
             "Skin specialist. Treats acne, eczema, allergies, and cosmetic issues."),
            ("dr_usman", "usman.farooq@gmail.com", "pass123", "doctor", "Usman Farooq",
             "Skin Specialist", "MBBS, FCPS Dermatology", 9, 1800,
             "Mon,Tue,Wed,Thu", "11:00", "17:00",
             "Capital Skin Clinic", "F-8 Markaz", "Islamabad", "Islamabad", "44000",
             "+92 303 4567890", "usman.farooq@gmail.com", 4.6, 70,
             "Skin specialist for acne, eczema, psoriasis and hair fall."),
            ("dr_mariam", "mariam.iqbal@gmail.com", "pass123", "doctor", "Mariam Iqbal",
             "Brain Specialist", "MBBS, MD Neurology", 11, 2800,
             "Mon,Tue,Wed,Thu", "09:00", "16:00",
             "Lahore Neuro Clinic", "Model Town", "Lahore", "Punjab", "54700",
             "+92 304 5678901", "mariam.iqbal@gmail.com", 4.9, 203,
             "Brain and nerve specialist. Expert in headaches, migraines, epilepsy, stroke."),
            ("dr_hassan", "hassan.sheikh@gmail.com", "pass123", "doctor", "Hassan Sheikh",
             "Bone Specialist", "MBBS, MS Orthopedics", 18, 3200,
             "Mon,Tue,Wed,Thu,Fri", "08:00", "15:00",
             "Rawalpindi Bone & Joint Care", "Satellite Town", "Rawalpindi", "Punjab", "46300",
             "+92 305 6789012", "hassan.sheikh@gmail.com", 4.8, 312,
             "Bone and joint specialist. Expert in fractures, back pain, and sports injuries."),
            ("dr_nida", "nida.khalid@gmail.com", "pass123", "doctor", "Nida Khalid",
             "Child Specialist", "MBBS, MD Pediatrics", 8, 1500,
             "Mon,Tue,Wed,Thu,Fri", "09:00", "17:00",
             "Little Stars Kids Clinic", "North Nazimabad", "Karachi", "Sindh", "74700",
             "+92 306 7890123", "nida.khalid@gmail.com", 4.9, 234,
             "Child specialist. Expert in kids' health, vaccination, and growth."),
            ("dr_faisal", "faisal.mehmood@gmail.com", "pass123", "doctor", "Faisal Mehmood",
             "Eye Specialist", "MBBS, FCPS Ophthalmology", 13, 2200,
             "Mon,Tue,Wed,Thu,Fri,Sat", "10:00", "19:00",
             "Multan Eye Care Hospital", "Cantt Area", "Multan", "Punjab", "60000",
             "+92 307 8901234", "faisal.mehmood@gmail.com", 4.7, 150,
             "Eye specialist. Treats cataracts, vision problems, and eye infections."),
            ("dr_sadia", "sadia.yousuf@gmail.com", "pass123", "doctor", "Sadia Yousuf",
             "ENT Specialist", "MBBS, FCPS ENT", 10, 1900,
             "Mon,Tue,Wed,Thu,Fri", "10:00", "17:00",
             "Peshawar ENT Clinic", "University Road", "Peshawar", "KPK", "25000",
             "+92 308 9012345", "sadia.yousuf@gmail.com", 4.6, 99,
             "Ear, nose and throat specialist. Treats sinus, hearing, and throat issues."),
            ("dr_saima", "saima.aslam@gmail.com", "pass123", "doctor", "Saima Aslam",
             "Women's Specialist", "MBBS, FCPS Gynecology", 14, 2500,
             "Mon,Tue,Wed,Thu,Fri", "10:00", "18:00",
             "Karachi Women's Health Center", "Gulshan-e-Iqbal", "Karachi", "Sindh", "75300",
             "+92 309 0123456", "saima.aslam@gmail.com", 4.9, 280,
             "Women's health specialist. Expert in pregnancy care and gynecological issues."),
            ("dr_tariq", "tariq.mahmood@gmail.com", "pass123", "doctor", "Tariq Mahmood",
             "General Physician", "MBBS", 20, 1200,
             "Mon,Tue,Wed,Thu,Fri,Sat", "09:00", "21:00",
             "City General Clinic", "Saddar", "Karachi", "Sindh", "74400",
             "+92 310 1234567", "tariq.mahmood@gmail.com", 4.6, 456,
             "Family doctor for all general health issues and routine checkups."),
            ("dr_kamran", "kamran.aziz@gmail.com", "pass123", "doctor", "Kamran Aziz",
             "General Physician", "MBBS, FCPS Medicine", 16, 1300,
             "Mon,Tue,Wed,Thu,Fri,Sat", "09:00", "20:00",
             "Lahore General Hospital Clinic", "Garden Town", "Lahore", "Punjab", "54600",
             "+92 311 2345678", "kamran.aziz@gmail.com", 4.7, 320,
             "General physician for fever, flu, infections and routine checkups."),
            ("dr_adeel", "adeel.anjum@gmail.com", "pass123", "doctor", "Adeel Anjum",
             "Mental Health Specialist", "MBBS, FCPS Psychiatry", 9, 2000,
             "Mon,Tue,Wed,Thu", "11:00", "18:00",
             "Mind Care Clinic Islamabad", "Blue Area", "Islamabad", "Islamabad", "44010",
             "+92 312 3456789", "adeel.anjum@gmail.com", 4.8, 110,
             "Mental health specialist. Helps with stress, anxiety, depression and sleep issues."),
            ("dr_hina", "hina.shah@gmail.com", "pass123", "doctor", "Hina Shah",
             "Dentist", "BDS, RDS", 7, 1500,
             "Mon,Tue,Wed,Thu,Fri,Sat", "10:00", "19:00",
             "Bright Smile Dental Clinic", "DHA Phase 5", "Karachi", "Sindh", "75500",
             "+92 313 4567890", "hina.shah@gmail.com", 4.7, 140,
             "Dentist for cavities, root canal, cleaning and dental cosmetic care."),
            ("dr_zubair", "zubair.khan@gmail.com", "pass123", "doctor", "Zubair Khan",
             "Heart Specialist", "MBBS, MD Cardiology", 10, 2200,
             "Mon,Tue,Wed,Thu,Fri", "09:00", "17:00",
             "Quetta Heart Clinic", "Jinnah Town", "Quetta", "Balochistan", "87300",
             "+92 314 5678901", "zubair.khan@gmail.com", 4.6, 60,
             "Heart specialist serving Quetta and nearby areas."),
        ]
        
        for doc in doctors_data:
            cursor.execute('''
                INSERT OR IGNORE INTO users (username, email, password, user_type, full_name, about, is_profile_complete)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (doc[0], doc[1], doc[2], doc[3], doc[4], doc[18] if len(doc) > 18 else "Experienced doctor", 1))
            user_id = cursor.lastrowid
            
            if user_id:  # Only insert if user was created
                cursor.execute('''
                    INSERT OR IGNORE INTO doctors_info 
                    (user_id, specialty, qualification, experience_years, consultation_fee, 
                     available_days, available_time_start, available_time_end, 
                     clinic_name, clinic_address, city, state, zip_code, phone, email, rating, total_reviews, about)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (user_id, doc[5], doc[6], doc[7], doc[8], doc[9], doc[10], doc[11], 
                      doc[12], doc[13], doc[14], doc[15], doc[16], doc[17], doc[1], 
                      doc[19] if len(doc) > 19 else 4.8, doc[20] if len(doc) > 20 else 100, 
                      doc[21] if len(doc) > 21 else doc[18] if len(doc) > 18 else "Experienced medical professional"))
        
        # Test patient
        cursor.execute('''
            INSERT OR IGNORE INTO users (username, email, password, user_type, full_name, is_profile_complete)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', ("test_patient", "test.patient@gmail.com", "test1234", "patient", "Test Patient", 1))

init_database()

# ========== USER FUNCTIONS ==========
def create_user(username, email, password, user_type, full_name=None, phone=None, address=None, about=None):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO users (username, email, password, user_type, full_name, phone, address, about)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (username, email, password, user_type, full_name, phone, address, about))
            return cursor.lastrowid
        except Exception as e:
            print(f"Error creating user: {e}")
            return None

def authenticate_user(username, password):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE (username = ? OR email = ?) AND password = ?', 
                      (username, username, password))
        user = cursor.fetchone()
        return dict(user) if user else None

def get_user_by_id(user_id):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
        user = cursor.fetchone()
        return dict(user) if user else None

def update_user_profile(user_id, full_name, phone, address, about):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE users SET full_name = ?, phone = ?, address = ?, about = ?, is_profile_complete = 1 WHERE id = ?
        ''', (full_name, phone, address, about, user_id))

def is_profile_complete(user_id):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT is_profile_complete FROM users WHERE id = ?', (user_id,))
        result = cursor.fetchone()
        return result['is_profile_complete'] == 1 if result else False

# ========== DOCTOR FUNCTIONS ==========
def get_all_doctors():
    """Get all doctors with their complete information"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT u.*, d.* FROM users u
            JOIN doctors_info d ON u.id = d.user_id
            WHERE u.user_type = 'doctor'
            ORDER BY d.rating DESC
        ''')
        return [dict(row) for row in cursor.fetchall()]

def get_doctors_by_specialty(specialty, patient_city=None):
    """Get doctors filtered by specialty. If patient_city is given, doctors in
    the same city are shown first (location-aware recommendation)."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT u.*, d.* FROM users u
            JOIN doctors_info d ON u.id = d.user_id
            WHERE u.user_type = 'doctor' AND d.specialty = ?
            ORDER BY d.rating DESC
        ''', (specialty,))
        doctors = [dict(row) for row in cursor.fetchall()]

    if patient_city:
        pc = patient_city.strip().lower()
        # Same-city doctors first, then everyone else (rating order kept within each group)
        doctors.sort(key=lambda d: 0 if (d.get('city') or '').strip().lower() == pc else 1)

    return doctors

def get_doctor_by_id(doctor_id):
    """Get single doctor by ID"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT u.*, d.* FROM users u
            JOIN doctors_info d ON u.id = d.user_id
            WHERE u.user_type = 'doctor' AND u.id = ?
        ''', (doctor_id,))
        result = cursor.fetchone()
        return dict(result) if result else None

def save_doctor_info(user_id, specialty, qualification, experience, fee, days, time_start, time_end, 
                     clinic_name, clinic_address, city, state, zip_code, phone, email, about):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO doctors_info 
            (user_id, specialty, qualification, experience_years, consultation_fee, 
             available_days, available_time_start, available_time_end, 
             clinic_name, clinic_address, city, state, zip_code, phone, email, about)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, specialty, qualification, experience, fee, days, time_start, time_end, 
              clinic_name, clinic_address, city, state, zip_code, phone, email, about))
        cursor.execute('UPDATE users SET about = ?, is_profile_complete = 1 WHERE id = ?', (about, user_id))

# ========== CHAT MEMORY FUNCTIONS ==========
def create_chat_session(user_id):
    import uuid
    session_id = str(uuid.uuid4())
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO chat_sessions (user_id, session_id)
            VALUES (?, ?)
        ''', (user_id, session_id))
    return session_id

def get_chat_history(user_id, session_id=None, limit=50):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        if session_id:
            cursor.execute('''
                SELECT * FROM chat_memory 
                WHERE user_id = ? AND session_id = ?
                ORDER BY created_at ASC
                LIMIT ?
            ''', (user_id, session_id, limit))
        else:
            cursor.execute('''
                SELECT * FROM chat_memory 
                WHERE user_id = ?
                ORDER BY created_at DESC
                LIMIT ?
            ''', (user_id, limit))
        return [dict(row) for row in cursor.fetchall()]

def save_chat_message(user_id, session_id, role, content, symptoms=None, diagnosis=None, medications=None):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO chat_memory (user_id, session_id, role, content, symptoms, diagnosis, medications)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, session_id, role, content, symptoms, diagnosis, medications))

def get_all_sessions(user_id):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, session_id, created_at FROM chat_sessions 
            WHERE user_id = ?
            ORDER BY created_at DESC
        ''', (user_id,))
        return [dict(row) for row in cursor.fetchall()]

# ========== PATIENT FUNCTIONS ==========
def save_patient_info(user_id, weight, height, allergies, blood_group, city, about):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO patients_info (user_id, weight, height, allergies, blood_group, city)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (user_id, weight, height, allergies, blood_group, city))
        cursor.execute('UPDATE users SET about = ?, is_profile_complete = 1 WHERE id = ?', (about, user_id))

def get_patient_info(user_id):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM patients_info WHERE user_id = ?', (user_id,))
        result = cursor.fetchone()
        return dict(result) if result else None

# ========== SMART MEDICATION FUNCTIONS ==========
def save_medication(user_id, name, dosage, frequency, timing, duration_days, food_restrictions, prescribed_by):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO medications (user_id, name, dosage, frequency, timing, duration_days, food_restrictions, prescribed_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, name, dosage, frequency, timing, duration_days, food_restrictions, prescribed_by))
        return cursor.lastrowid

def get_medications(user_id):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM medications WHERE user_id = ? AND status = "Active" ORDER BY created_at DESC', (user_id,))
        return [dict(row) for row in cursor.fetchall()]

def update_medication_status(medication_id, status):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('UPDATE medications SET status = ? WHERE id = ?', (status, medication_id))

# ========== APPOINTMENT FUNCTIONS ==========
def save_appointment(patient_id, doctor_id, doctor_name, specialty, date, time, symptoms, diagnosis):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO appointments (patient_id, doctor_id, doctor_name, specialty, date, time, symptoms, diagnosis)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (patient_id, doctor_id, doctor_name, specialty, date, time, symptoms, diagnosis))
        return cursor.lastrowid

def get_appointments(user_id):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM appointments WHERE patient_id = ? ORDER BY date DESC', (user_id,))
        return [dict(row) for row in cursor.fetchall()]

def update_appointment_status(appointment_id, status):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('UPDATE appointments SET status = ? WHERE id = ?', (status, appointment_id))

def get_doctor_appointments(doctor_id):
    """Get all appointments booked with a specific doctor, along with patient info."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT a.*, u.full_name AS patient_name, u.phone AS patient_phone, u.email AS patient_email
            FROM appointments a
            JOIN users u ON a.patient_id = u.id
            WHERE a.doctor_id = ?
            ORDER BY a.date ASC, a.time ASC
        ''', (doctor_id,))
        return [dict(row) for row in cursor.fetchall()]

# ========== UTILITY FUNCTIONS ==========
def check_database():
    """Get database statistics"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM users")
        users = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM doctors_info")
        doctors = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM medications")
        medications = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM appointments")
        appointments = cursor.fetchone()[0]
        return {
            "users": users, 
            "doctors": doctors,
            "medications": medications,
            "appointments": appointments
        }

def search_doctors(query):
    """Search doctors by name, specialty, or city"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT u.*, d.* FROM users u
            JOIN doctors_info d ON u.id = d.user_id
            WHERE u.user_type = 'doctor' 
            AND (u.full_name LIKE ? OR d.specialty LIKE ? OR d.city LIKE ?)
            ORDER BY d.rating DESC
        ''', (f'%{query}%', f'%{query}%', f'%{query}%'))
        return [dict(row) for row in cursor.fetchall()]

# ========== EXPORT ALL FUNCTIONS ==========
__all__ = [
    'get_db_connection',
    'init_database',
    'create_user',
    'authenticate_user',
    'get_user_by_id',
    'update_user_profile',
    'is_profile_complete',
    'get_all_doctors',
    'get_doctors_by_specialty',
    'get_doctor_by_id',
    'save_doctor_info',
    'create_chat_session',
    'get_chat_history',
    'save_chat_message',
    'get_all_sessions',
    'save_patient_info',
    'get_patient_info',
    'save_medication',
    'get_medications',
    'update_medication_status',
    'save_appointment',
    'get_appointments',
    'get_doctor_appointments',
    'update_appointment_status',
    'check_database',
    'search_doctors'
]