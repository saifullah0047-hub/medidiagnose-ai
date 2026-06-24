from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
import mysql.connector
import requests
import json
import re
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'medical_ai_secret_key_2024'

# =============================================
# DATABASE CONFIGURATION
# =============================================
DB_CONFIG = {
    'host':     'localhost',
    'user':     'root',
    'password': '',           # apna MySQL password yahan
    'database': 'medical_db'
}

GROQ_API_KEY = os.environ.get('GROQ_API_KEY', '')  # .env se aayegi ya environment se

# =============================================
# DATABASE HELPER
# =============================================
def get_db():
    conn = mysql.connector.connect(**DB_CONFIG)
    return conn

def query_db(sql, params=None, fetch=True):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(sql, params or ())
    if fetch:
        result = cursor.fetchall()
        conn.close()
        return result
    else:
        conn.commit()
        last_id = cursor.lastrowid
        conn.close()
        return last_id

# =============================================
# ROUTES
# =============================================

@app.route('/')
def index():
    total_patients  = query_db("SELECT COUNT(*) AS c FROM patients")[0]['c']
    total_diagnoses = query_db("SELECT COUNT(*) AS c FROM diagnoses")[0]['c']
    today = datetime.now().strftime('%Y-%m-%d')
    today_cases = query_db(
        "SELECT COUNT(*) AS c FROM diagnoses WHERE DATE(diagnosis_date) = %s", (today,)
    )[0]['c']
    recent = query_db("""
        SELECT d.diagnosis_id, p.full_name, d.symptoms_text,
               d.ai_suggestion, d.severity, d.diagnosis_date
        FROM diagnoses d
        JOIN patients p ON d.patient_id = p.patient_id
        ORDER BY d.diagnosis_date DESC LIMIT 5
    """)
    return render_template('index.html',
        total_patients=total_patients,
        total_diagnoses=total_diagnoses,
        today_cases=today_cases,
        recent=recent
    )

# ---------- PATIENTS ----------

@app.route('/patients')
def patients():
    all_patients = query_db("SELECT * FROM patients ORDER BY created_at DESC")
    return render_template('patients.html', patients=all_patients)

@app.route('/patients/add', methods=['POST'])
def add_patient():
    name    = request.form.get('full_name', '').strip()
    age     = request.form.get('age', '')
    gender  = request.form.get('gender', '')
    blood   = request.form.get('blood_group', '')
    contact = request.form.get('contact', '').strip()
    city    = request.form.get('city', '').strip()
    history = request.form.get('med_history', '').strip()

    if not name or not age or not gender:
        flash('Name, Age, aur Gender zaroori hain!', 'error')
        return redirect(url_for('patients'))

    query_db("""
        INSERT INTO patients (full_name, age, gender, blood_group, contact, city, med_history)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (name, age, gender, blood, contact, city, history), fetch=False)

    flash(f'Patient "{name}" successfully register ho gaya!', 'success')
    return redirect(url_for('patients'))

@app.route('/patients/delete/<int:pid>', methods=['POST'])
def delete_patient(pid):
    query_db("DELETE FROM patients WHERE patient_id = %s", (pid,), fetch=False)
    flash('Patient delete ho gaya.', 'success')
    return redirect(url_for('patients'))

# ---------- AI DIAGNOSIS ----------

@app.route('/diagnose')
def diagnose():
    patients_list = query_db("SELECT patient_id, full_name, age, gender, blood_group, med_history FROM patients ORDER BY full_name")
    doctors_list  = query_db("SELECT doctor_id, full_name, specialization FROM doctors")
    symptoms_list = query_db("SELECT symptom_name FROM symptoms ORDER BY symptom_name")
    return render_template('diagnose.html',
        patients=patients_list,
        doctors=doctors_list,
        symptoms=symptoms_list
    )

@app.route('/diagnose/run', methods=['POST'])
def run_diagnosis():
    patient_id = request.form.get('patient_id')
    doctor_id  = request.form.get('doctor_id') or None
    selected   = request.form.getlist('symptoms')
    notes      = request.form.get('notes', '').strip()

    if not patient_id or not selected:
        flash('Patient aur symptoms select karein!', 'error')
        return redirect(url_for('diagnose'))

    patient = query_db("SELECT * FROM patients WHERE patient_id = %s", (patient_id,))
    if not patient:
        flash('Patient nahi mila!', 'error')
        return redirect(url_for('diagnose'))

    p = patient[0]
    symptoms_str = ', '.join(selected)

    prompt = f"""You are a medical diagnosis support AI assisting a doctor. A patient has presented with:

Patient: {p['full_name']}, Age: {p['age']}, Gender: {p['gender']}, Blood Group: {p.get('blood_group') or 'Unknown'}
Medical History: {p.get('med_history') or 'None'}
Symptoms: {symptoms_str}
{('Additional Notes: ' + notes) if notes else ''}

Please provide:
1. Top 2-3 possible diagnoses with brief explanation
2. Severity level (Mild / Moderate / Severe / Critical)
3. Recommended tests or specialist referral
4. Urgent warning signs to watch for

Be concise and professional."""

    ai_text = "AI service error: unknown failure"
    try:
        response = requests.post(
            'https://api.groq.com/openai/v1/chat/completions',
            headers={
                'Authorization': f'Bearer {GROQ_API_KEY}',
                'Content-Type': 'application/json'
            },
            json={
                'model': 'llama-3.3-70b-versatile',
                'messages': [{'role': 'user', 'content': prompt}],
                'max_tokens': 1000
            },
            timeout=30
        )
        if response.status_code != 200:
            ai_text = f"AI service error: HTTP {response.status_code} - {response.text[:300]}"
        else:
            data = response.json()
            if 'choices' in data and len(data['choices']) > 0:
                ai_text = data['choices'][0]['message']['content']
            else:
                ai_text = f"AI service error: unexpected response - {json.dumps(data)[:300]}"
    except requests.exceptions.RequestException as e:
        ai_text = f"AI service error: network failed - {str(e)}"
    except Exception as e:
        import traceback
        traceback.print_exc()
        ai_text = f"AI service error: {str(e)}"

    sev_match = re.search(r'\b(Mild|Moderate|Severe|Critical)\b', ai_text, re.IGNORECASE)
    severity = sev_match.group(0).capitalize() if sev_match else 'Moderate'

    diag_id = query_db("""
        INSERT INTO diagnoses (patient_id, doctor_id, symptoms_text, ai_suggestion, severity, notes)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (patient_id, doctor_id, symptoms_str, ai_text, severity, notes), fetch=False)

    flash('AI Diagnosis complete! Record save ho gaya.', 'success')
    return redirect(url_for('view_diagnosis', diag_id=diag_id))

@app.route('/diagnosis/<int:diag_id>')
def view_diagnosis(diag_id):
    diag = query_db("""
        SELECT d.*, p.full_name, p.age, p.gender, p.blood_group, p.med_history,
               doc.full_name AS doctor_name
        FROM diagnoses d
        JOIN patients p ON d.patient_id = p.patient_id
        LEFT JOIN doctors doc ON d.doctor_id = doc.doctor_id
        WHERE d.diagnosis_id = %s
    """, (diag_id,))
    if not diag:
        flash('Record nahi mila!', 'error')
        return redirect(url_for('records'))
    return render_template('diagnosis_detail.html', diag=diag[0])

# ---------- RECORDS ----------

@app.route('/records')
def records():
    all_records = query_db("""
        SELECT d.diagnosis_id, p.full_name, d.symptoms_text,
               d.ai_suggestion, d.severity, d.diagnosis_date
        FROM diagnoses d
        JOIN patients p ON d.patient_id = p.patient_id
        ORDER BY d.diagnosis_date DESC
    """)
    return render_template('records.html', records=all_records)

# ---------- SQL DEMO ----------

@app.route('/sql')
def sql_demo():
    queries = {
        'All Patients': {
            'sql': 'SELECT * FROM patients ORDER BY created_at DESC',
            'result': query_db('SELECT * FROM patients ORDER BY created_at DESC')
        },
        'All Diagnoses (with patient name)': {
            'sql': '''SELECT d.diagnosis_id, p.full_name, d.symptoms_text,
       d.severity, d.diagnosis_date
FROM diagnoses d
JOIN patients p ON d.patient_id = p.patient_id
ORDER BY d.diagnosis_date DESC''',
            'result': query_db("""
                SELECT d.diagnosis_id, p.full_name, d.symptoms_text,
                       d.severity, d.diagnosis_date
                FROM diagnoses d
                JOIN patients p ON d.patient_id = p.patient_id
                ORDER BY d.diagnosis_date DESC
            """)
        },
        'Count by Severity': {
            'sql': "SELECT severity, COUNT(*) AS total FROM diagnoses GROUP BY severity",
            'result': query_db("SELECT severity, COUNT(*) AS total FROM diagnoses GROUP BY severity")
        },
        'All Diseases': {
            'sql': 'SELECT * FROM diseases ORDER BY severity',
            'result': query_db('SELECT * FROM diseases ORDER BY severity')
        },
        'All Doctors': {
            'sql': 'SELECT * FROM doctors',
            'result': query_db('SELECT * FROM doctors')
        }
    }
    return render_template('sql_demo.html', queries=queries)

# ---------- API ENDPOINTS ----------

@app.route('/api/patients')
def api_patients():
    return jsonify(query_db("SELECT * FROM patients"))

@app.route('/api/diagnoses')
def api_diagnoses():
    return jsonify(query_db("""
        SELECT d.*, p.full_name FROM diagnoses d
        JOIN patients p ON d.patient_id = p.patient_id
    """))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
