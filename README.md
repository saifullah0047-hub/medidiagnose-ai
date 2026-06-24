# MediDiagnose AI

A web app that lets you manage patients, select symptoms, and get AI-powered disease suggestions. Built with Python (Flask), MySQL, and the Groq API (LLaMA 3.3 70B).

I built this as a DBMS course project to learn how databases, web backends, and AI APIs connect together in a real application.

---

## What It Does

- Add and manage patients in a MySQL database
- Select symptoms from a checklist
- AI analyzes the symptoms and suggests possible conditions, severity, tests, and warning signs
- Every diagnosis is saved to the database
- Includes a live SQL query viewer to see the database in action

---

## Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | Python, Flask |
| Database | MySQL |
| AI Model | Groq API (LLaMA 3.3 70B) |
| Frontend | HTML, CSS, Jinja2 Templates |

---

## Project Structure

```
MediDiagnose-AI/
├── app.py           # Main Flask backend
├── database.sql     # Database schema + sample data
├── requirements.txt # Python dependencies
├── README.md
└── templates/
    ├── base.html
    ├── index.html
    ├── patients.html
    ├── diagnose.html
    ├── diagnosis_detail.html
    ├── records.html
    └── sql_demo.html
```

---

## How to Run It

### 1. Set up the database

Open MySQL Workbench, open `database.sql`, and run the whole file.

It will create:
- The `medical_db` database
- All 7 tables with foreign key relationships
- Sample doctors, patients, symptoms, and diseases

### 2. Install Python libraries

```
pip install flask mysql-connector-python requests
```

### 3. Get a free Groq API key

Sign up at https://console.groq.com and generate a free API key.

### 4. Configure `app.py`

Open `app.py` and update these two values:

```python
DB_CONFIG = {
    'password': 'your_mysql_password',   # your MySQL root password
}

GROQ_API_KEY = os.environ.get('GROQ_API_KEY', 'paste_your_key_here')
```

### 5. Run the app

```
python app.py
```

Open your browser and go to: **http://localhost:5000**

---

## How the AI Diagnosis Works

1. Select a patient from the list
2. Check off their symptoms
3. The app builds a prompt with the patient's details and symptoms
4. The prompt is sent to Groq API (LLaMA 3.3 70B)
5. The AI returns possible conditions, severity level, recommended tests, and warning signs
6. The result is saved to MySQL and shown on screen

---

## Pages

| Route | What it does |
|-------|-------------|
| `/` | Dashboard — counts and recent diagnoses |
| `/patients` | Add and manage patients |
| `/diagnose` | Run an AI diagnosis |
| `/records` | View all past diagnoses |
| `/sql` | See live SQL queries running on real data |

---

## What I Learned Building This

- Designing a normalized relational database with 7 tables and foreign keys
- Connecting Python (Flask) to MySQL and handling CRUD operations
- Calling an external AI API and using the JSON response in the app
- Building a complete web app from database to frontend

---

## Disclaimer

This app is for learning purposes only. The AI suggestions are not medically validated and should not be used for real healthcare decisions.

---

## Author

**Saif Ullah**
BS Computer Science — University of Haripur
GitHub: https://github.com/saifullah0047-hub
