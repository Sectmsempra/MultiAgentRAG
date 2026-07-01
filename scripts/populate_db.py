"""
Generate and populate MedCore Health patient database
"""
import sqlite3
import os
from datetime import datetime, timedelta
import random

# Ensure output directory exists
output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "db")
os.makedirs(output_dir, exist_ok=True)
db_path = os.path.join(output_dir, "patients.db")

# Remove existing database if it exists
if os.path.exists(db_path):
    os.remove(db_path)
    print(f"Removed existing database: {db_path}")

# Connect to SQLite database
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Create patients table
cursor.execute('''
CREATE TABLE patients (
    patient_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    age INTEGER NOT NULL,
    diagnosis TEXT NOT NULL,
    medication TEXT NOT NULL,
    dosage TEXT NOT NULL,
    last_visit TEXT NOT NULL,
    doctor TEXT NOT NULL,
    risk_level TEXT NOT NULL
)
''')

# Define realistic patient data
first_names = ["James", "Mary", "Robert", "Patricia", "Michael", "Jennifer", "William", "Linda",
               "David", "Barbara", "Richard", "Elizabeth", "Joseph", "Susan", "Thomas", "Jessica",
               "Charles", "Sarah", "Daniel", "Karen"]

last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
              "Rodriguez", "Martinez", "Hernandez", "Lopez", "Wilson", "Anderson", "Thomas",
              "Taylor", "Moore", "Jackson", "Martin", "Lee"]

doctors = [
    "Dr. Sarah Chen",
    "Dr. Michael Patel",
    "Dr. Emily Rodriguez",
    "Dr. James Thompson",
    "Dr. Rachel Kim",
    "Dr. David Martinez"
]

# Generate dates within the last 6 months
def random_date_last_6_months():
    """Generate a random date within the past 6 months"""
    today = datetime.now()
    days_ago = random.randint(1, 180)  # 0 to 6 months
    visit_date = today - timedelta(days=days_ago)
    return visit_date.strftime("%Y-%m-%d")

# Patient templates with realistic data
patients_data = [
    # Diabetes patients (8 patients)
    {
        "patient_id": "P001",
        "name": f"{random.choice(first_names)} {random.choice(last_names)}",
        "age": 58,
        "diagnosis": "Type 2 Diabetes Mellitus",
        "medication": "Metformin",
        "dosage": "1000mg twice daily",
        "last_visit": random_date_last_6_months(),
        "doctor": random.choice(doctors),
        "risk_level": "medium"
    },
    {
        "patient_id": "P002",
        "name": f"{random.choice(first_names)} {random.choice(last_names)}",
        "age": 64,
        "diagnosis": "Type 2 Diabetes Mellitus, Hyperlipidemia",
        "medication": "Metformin, Atorvastatin",
        "dosage": "1000mg twice daily, 20mg once daily",
        "last_visit": random_date_last_6_months(),
        "doctor": random.choice(doctors),
        "risk_level": "high"
    },
    {
        "patient_id": "P003",
        "name": f"{random.choice(first_names)} {random.choice(last_names)}",
        "age": 52,
        "diagnosis": "Type 2 Diabetes Mellitus",
        "medication": "Metformin",
        "dosage": "500mg once daily",
        "last_visit": random_date_last_6_months(),
        "doctor": random.choice(doctors),
        "risk_level": "low"
    },
    {
        "patient_id": "P004",
        "name": f"{random.choice(first_names)} {random.choice(last_names)}",
        "age": 71,
        "diagnosis": "Type 2 Diabetes Mellitus, Hypertension",
        "medication": "Metformin, Lisinopril",
        "dosage": "1000mg twice daily, 20mg once daily",
        "last_visit": random_date_last_6_months(),
        "doctor": random.choice(doctors),
        "risk_level": "high"
    },
    {
        "patient_id": "P005",
        "name": f"{random.choice(first_names)} {random.choice(last_names)}",
        "age": 49,
        "diagnosis": "Type 2 Diabetes Mellitus",
        "medication": "Metformin",
        "dosage": "850mg three times daily",
        "last_visit": random_date_last_6_months(),
        "doctor": random.choice(doctors),
        "risk_level": "medium"
    },
    {
        "patient_id": "P006",
        "name": f"{random.choice(first_names)} {random.choice(last_names)}",
        "age": 67,
        "diagnosis": "Type 2 Diabetes Mellitus, Hypertension, Hyperlipidemia",
        "medication": "Metformin, Amlodipine, Atorvastatin",
        "dosage": "1000mg twice daily, 5mg once daily, 40mg once daily",
        "last_visit": random_date_last_6_months(),
        "doctor": random.choice(doctors),
        "risk_level": "high"
    },
    {
        "patient_id": "P007",
        "name": f"{random.choice(first_names)} {random.choice(last_names)}",
        "age": 55,
        "diagnosis": "Type 2 Diabetes Mellitus",
        "medication": "Metformin",
        "dosage": "1000mg twice daily",
        "last_visit": random_date_last_6_months(),
        "doctor": random.choice(doctors),
        "risk_level": "low"
    },
    {
        "patient_id": "P008",
        "name": f"{random.choice(first_names)} {random.choice(last_names)}",
        "age": 62,
        "diagnosis": "Type 2 Diabetes Mellitus, Chronic Kidney Disease Stage 3",
        "medication": "Metformin",
        "dosage": "500mg twice daily",
        "last_visit": random_date_last_6_months(),
        "doctor": random.choice(doctors),
        "risk_level": "high"
    },

    # Hypertension patients (7 patients)
    {
        "patient_id": "P009",
        "name": f"{random.choice(first_names)} {random.choice(last_names)}",
        "age": 60,
        "diagnosis": "Hypertension",
        "medication": "Lisinopril",
        "dosage": "10mg once daily",
        "last_visit": random_date_last_6_months(),
        "doctor": random.choice(doctors),
        "risk_level": "low"
    },
    {
        "patient_id": "P010",
        "name": f"{random.choice(first_names)} {random.choice(last_names)}",
        "age": 73,
        "diagnosis": "Hypertension, Hyperlipidemia",
        "medication": "Amlodipine, Atorvastatin",
        "dosage": "10mg once daily, 20mg once daily",
        "last_visit": random_date_last_6_months(),
        "doctor": random.choice(doctors),
        "risk_level": "medium"
    },
    {
        "patient_id": "P011",
        "name": f"{random.choice(first_names)} {random.choice(last_names)}",
        "age": 56,
        "diagnosis": "Hypertension",
        "medication": "Lisinopril",
        "dosage": "20mg once daily",
        "last_visit": random_date_last_6_months(),
        "doctor": random.choice(doctors),
        "risk_level": "low"
    },
    {
        "patient_id": "P012",
        "name": f"{random.choice(first_names)} {random.choice(last_names)}",
        "age": 68,
        "diagnosis": "Hypertension, Coronary Artery Disease",
        "medication": "Lisinopril, Atorvastatin",
        "dosage": "40mg once daily, 80mg once daily",
        "last_visit": random_date_last_6_months(),
        "doctor": random.choice(doctors),
        "risk_level": "high"
    },
    {
        "patient_id": "P013",
        "name": f"{random.choice(first_names)} {random.choice(last_names)}",
        "age": 45,
        "diagnosis": "Hypertension",
        "medication": "Amlodipine",
        "dosage": "5mg once daily",
        "last_visit": random_date_last_6_months(),
        "doctor": random.choice(doctors),
        "risk_level": "low"
    },
    {
        "patient_id": "P014",
        "name": f"{random.choice(first_names)} {random.choice(last_names)}",
        "age": 77,
        "diagnosis": "Hypertension, Heart Failure",
        "medication": "Lisinopril",
        "dosage": "40mg once daily",
        "last_visit": random_date_last_6_months(),
        "doctor": random.choice(doctors),
        "risk_level": "high"
    },
    {
        "patient_id": "P015",
        "name": f"{random.choice(first_names)} {random.choice(last_names)}",
        "age": 51,
        "diagnosis": "Hypertension",
        "medication": "Amlodipine",
        "dosage": "10mg once daily",
        "last_visit": random_date_last_6_months(),
        "doctor": random.choice(doctors),
        "risk_level": "medium"
    },

    # Mixed conditions (5 patients)
    {
        "patient_id": "P016",
        "name": f"{random.choice(first_names)} {random.choice(last_names)}",
        "age": 59,
        "diagnosis": "Hyperlipidemia",
        "medication": "Atorvastatin",
        "dosage": "40mg once daily",
        "last_visit": random_date_last_6_months(),
        "doctor": random.choice(doctors),
        "risk_level": "low"
    },
    {
        "patient_id": "P017",
        "name": f"{random.choice(first_names)} {random.choice(last_names)}",
        "age": 66,
        "diagnosis": "Type 2 Diabetes Mellitus, Hypertension, Hyperlipidemia, Chronic Kidney Disease",
        "medication": "Metformin, Lisinopril, Atorvastatin",
        "dosage": "500mg twice daily, 20mg once daily, 40mg once daily",
        "last_visit": random_date_last_6_months(),
        "doctor": random.choice(doctors),
        "risk_level": "high"
    },
    {
        "patient_id": "P018",
        "name": f"{random.choice(first_names)} {random.choice(last_names)}",
        "age": 48,
        "diagnosis": "Prediabetes, Hypertension",
        "medication": "Metformin, Amlodipine",
        "dosage": "500mg once daily, 5mg once daily",
        "last_visit": random_date_last_6_months(),
        "doctor": random.choice(doctors),
        "risk_level": "medium"
    },
    {
        "patient_id": "P019",
        "name": f"{random.choice(first_names)} {random.choice(last_names)}",
        "age": 70,
        "diagnosis": "Hypertension, Hyperlipidemia, Atrial Fibrillation",
        "medication": "Lisinopril, Atorvastatin",
        "dosage": "40mg once daily, 20mg once daily",
        "last_visit": random_date_last_6_months(),
        "doctor": random.choice(doctors),
        "risk_level": "high"
    },
    {
        "patient_id": "P020",
        "name": f"{random.choice(first_names)} {random.choice(last_names)}",
        "age": 54,
        "diagnosis": "Type 2 Diabetes Mellitus, Hypertension",
        "medication": "Metformin, Lisinopril, Atorvastatin",
        "dosage": "1000mg twice daily, 10mg once daily, 20mg once daily",
        "last_visit": random_date_last_6_months(),
        "doctor": random.choice(doctors),
        "risk_level": "medium"
    },
]

# Generate unique names
used_names = set()
for patient in patients_data:
    # Ensure unique names
    while patient["name"] in used_names:
        patient["name"] = f"{random.choice(first_names)} {random.choice(last_names)}"
    used_names.add(patient["name"])

# Insert patient data
for patient in patients_data:
    cursor.execute('''
    INSERT INTO patients (patient_id, name, age, diagnosis, medication, dosage, last_visit, doctor, risk_level)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        patient["patient_id"],
        patient["name"],
        patient["age"],
        patient["diagnosis"],
        patient["medication"],
        patient["dosage"],
        patient["last_visit"],
        patient["doctor"],
        patient["risk_level"]
    ))

# Commit changes and close connection
conn.commit()

# Print summary statistics
cursor.execute("SELECT COUNT(*) FROM patients")
total_patients = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM patients WHERE diagnosis LIKE '%Diabetes%'")
diabetes_count = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM patients WHERE diagnosis LIKE '%Hypertension%'")
hypertension_count = cursor.fetchone()[0]

cursor.execute("SELECT risk_level, COUNT(*) FROM patients GROUP BY risk_level")
risk_distribution = cursor.fetchall()

conn.close()

print(f"✓ Database created successfully: {db_path}")
print(f"  Total patients: {total_patients}")
print(f"  Patients with diabetes: {diabetes_count}")
print(f"  Patients with hypertension: {hypertension_count}")
print(f"  Risk level distribution:")
for risk, count in risk_distribution:
    print(f"    - {risk}: {count}")
print(f"\nSample query to verify data:")
print(f"  sqlite3 {db_path} 'SELECT * FROM patients LIMIT 5;'")
