import sqlite3
import random
from datetime import datetime, timedelta

DB_PATH = "health.db"

DEPARTMENTS = ["Cardiology", "Neurology", "Orthopedics", "Pediatrics", "Emergency", "Oncology", "General Practice"]

DOCTORS = {
    "Cardiology":      ["Dr. Amara Osei", "Dr. Emmanuel Park"],
    "Neurology":       ["Dr. Adeoluwa Timileyhin", "Dr. Sofia Mendes"],
    "Orthopedics":     ["Dr. James Okafor", "Dr Rachel Adams"],
    "Pediatrics":      ["Dr. Fatima Bello", "Dr. Tom Nguyen"],
    "Emergency":       ["Dr. Yusuf Musa", "Dr. Claire Dupont"],
    "Oncology":        ["Dr. Samuel Adeola", "Dr. Nora Eriksson"],
    "General Practice":["Dr. Emeka Nwosu", "Dr. Priya Sharma"],

}

DIAGNOSES = {
    "Cardiology":      ["Hypertension", "Arrhythmia", "Heart Failure", "Coronary Artery Disease"],
    "Neurology":       ["Migraine", "Epilepsy", "Stroke", "Parkinson's Disease"],
    "Orthopedics":     ["Fracture", "Arthritis", "Spinal Stenosis", "Torn Ligament"],
    "Pediatrics":      ["Asthma", "Fever", "Ear Infection", "Growth Disorder"],
    "Emergency":       ["Trauma", "Appendicitis", "Severe Laceration", "Poisoning"],
    "Oncology":        ["Breast Cancer", "Lung Cancer", "Leukemia", "Lymphoma"],
    "General Practice":["Diabetes", "Flu", "Hypertension", "Anemia"],
}

STATUSES = ["Discharged", "Admitted", "Under Observation", "Referred"]
GENDERS = ["Male", "Female"]
BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]

def random_date(start_year=2020, end_year=2026):
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 12, 31)
    return start + timedelta(days=random.randint(0, (end - start).days))
def create_tables(conn):
    cur = conn.cursor()
    cur.executescript("""
        DROP TABLE IF EXISTS fact_visits;
        DROP TABLE IF EXISTS dim_patients;
        DROP TABLE IF EXISTS dim_doctors;
        DROP TABLE IF EXISTS dim_departments;
        DROP TABLE IF EXISTS dim_dates;
        
        CREATE TABLE dim_departments (
            department_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            department_name TEXT NOT NULL,
            floor           INTEGER,
            capacity        INTEGER    
        );
        
        CREATE TABLE dim_doctors (
            doctor_id      INTEGER PRIMARY KEY AUTOINCREMENT,
            doctor_name    TEXT NOT NULL,
            specialization  TEXT,
            department_id  INTEGER,
            years_exp      INTEGER,
            FOREIGN KEY (department_id) REFERENCES dim_departments (department_id)
        );
        
        CREATE TABLE dim_patients (
            patient_id      INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name       TEXT NOT NULL,
            age             INTEGER,
            gender          TEXT,
            blood_group     TEXT,
            city            TEXT
        );
        
        CREATE TABLE dim_dates (
            date_id      INTEGER PRIMARY KEY AUTOINCREMENT,
            full_date    TEXT NOT NULL,
            day          INTEGER,
            month        INTEGER,
            month_name   TEXT,
            quarter      INTEGER,
            year         INTEGER,
            weekday_name  TEXT
        );
        
        CREATE TABLE fact_visits (
            visit_id        INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id      INTEGER,
            doctor_id       INTEGER,
            department_id   INTEGER,
            date_id         INTEGER,
            diagnosis       TEXT,
            status          TEXT,
            wait_time_mins  INTEGER,
            stay_days       INTEGER,
            bill_amount     REAL,
            FOREIGN KEY (patient_id) REFERENCES dim_patients (patient_id),
            FOREIGN KEY (doctor_id) REFERENCES dim_doctors (doctor_id),
            FOREIGN KEY (department_id) REFERENCES dim_departments (department_id),
            FOREIGN KEY (date_id) REFERENCES dim_dates (date_id)
        );
    """)
    conn.commit()
    print("✅ Tables created.")

def seed_departments(conn):
    cur = conn.cursor()
    dept_map = {}
    for i, dept in enumerate(DEPARTMENTS):
        cur.execute(
            "INSERT INTO dim_departments (department_name, floor, capacity) VALUES (?, ?, ?)",
            (dept, random.randint(1, 6), random.randint(20,80))
        )
        dept_map[dept] = cur.lastrowid
    conn.commit()
    print(f"✅ Seeded {len(DEPARTMENTS)} departments.")
    return dept_map

def seed_doctors(conn, dept_map):
    cur = conn.cursor()
    doctor_map = {}
    for dept, docs in DOCTORS.items():
        for doc in docs:
            cur.execute(
                "INSERT INTO dim_doctors (doctor_name, specialization, department_id, years_exp) VALUES (?, ?, ?, ?)",
                (doc, dept, dept_map[dept], random.randint(3, 25))
            )
            doctor_map[doc] = (cur.lastrowid, dept_map[dept])
    conn.commit()
    print(f"✅ Seeded {sum(len(v) for v in DOCTORS.values())} doctors.")
    return doctor_map

CITIES = ["Lagos", "Abuja", "Kano", "Ibadan", "Port Harcourt", "Enugu", "Kaduna", "Benin City"]
MALE_FIRST_NAMES = ["Chidi", "Emeka", "Yusuf", "Daniel", "Tunde",
                    "Samuel", "Victor", "Kunle", "Biodun", "Ibrahim"]

FEMALE_FIRST_NAMES = ["Amare", "Fatima", "Grace", "Joy", "Aisha",
                      "Blessing", "Chioma", "Ngozi", "Funke", "Sade"]
LAST_NAMES = ["Okonkwo", "Bello", "Adeyemi", "Musa", "Eze", "Okafor", "Nwosu", "Garba",
              "Suleiman", "Adesanya", "Obi", "Danjuma", "Ogundele", "Lawal", "Uche"]

def seed_patients(conn, n=1000):
    cur = conn.cursor()
    patient_ids = []
    for _ in range(n):
        gender = random.choice(GENDERS)
        if gender == "Male":
            first = random.choice(MALE_FIRST_NAMES)
        else:
            first = random.choice(FEMALE_FIRST_NAMES)
        name = f"{first} {random.choice(LAST_NAMES)}"
        cur.execute(
            "INSERT INTO dim_patients (full_name, age, gender, blood_group, city) VALUES (?, ?, ?, ?, ?)",
            (name, random.randint(1, 90), gender,
             random.choice(BLOOD_GROUPS), random.choice(CITIES))
        )
        patient_ids.append(cur.lastrowid)
    conn.commit()
    print(f"✅ Seeded {n} patients.")
    return patient_ids


def seed_dates(conn):
    cur = conn.cursor()
    date_map = {}
    start = datetime(2020, 1, 1)
    end = datetime(2026,12, 31)
    current = start
    MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    while current < end:
        month_name = MONTH_NAMES[current.month - 1]
        quarter = (current.month - 1) // 3 + 1
        weekday = current.strftime("%A")
        full_date = current.strftime("%Y-%m-%d")
        cur.execute(
            "INSERT INTO dim_dates (full_date, day, month, month_name, quarter, year, weekday_name) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (full_date, current.day, current.month, month_name, quarter, current.year, weekday)
        )

        date_map[full_date] = cur.lastrowid
        current += timedelta(days=1)
    conn.commit()
    print(f"✅ Seeded {len(date_map)} date records.")
    return date_map

def seed_visits(conn, patient_ids, doctor_map, dept_map, date_map, n=5000):
    cur = conn.cursor()
    date_keys = list(date_map.keys())
    doctor_list = list(doctor_map.items())

    for _ in range(n):
        patient_id = random.choice(patient_ids)
        doc_name, (doctor_id, dept_id) = random.choice(doctor_list)

        dept_name = next(k for k, v in dept_map.items() if v == dept_id)
        diagnosis = random.choice(DIAGNOSES[dept_name])

        date_str = random.choice(date_keys)
        date_id = date_map[date_str]
        status = random.choice(STATUSES)

        wait_time = random.randint(5, 180)
        stay_days = random.randint(0, 14) if status == "Admitted" else random.randint(0, 2)
        bill      = round(random.uniform(5000, 5000000), 2)

        cur.execute("""
           INSERT INTO fact_visits
               (patient_id, doctor_id, department_id, date_id, diagnosis, status, wait_time_mins, stay_days, bill_amount)
               values (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (patient_id, doctor_id, dept_id, date_id, diagnosis, status, wait_time, stay_days, bill))
    conn.commit()
    print(f"✅ Seeded {n} patient visits.")

def main():
    conn = sqlite3.connect(DB_PATH)
    print("🏥 Seeding HealthTrack BI database... \n")
    create_tables(conn)
    dept_map = seed_departments(conn)
    doctor_map = seed_doctors(conn, dept_map)
    patient_ids = seed_patients(conn, n=1000)
    date_map = seed_dates(conn)
    seed_visits(conn, patient_ids, doctor_map, dept_map, date_map, n=5000)
    conn.close()
    print("\n🎉 Database seeded successfully.")

if __name__ == "__main__":
    main()


