# hmcts_backend

[![Python](https://img.shields.io/badge/python-3.10.12-blue?logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-passing-brightgreen)](#running-tests)

Python 3 backend application for **hmcts_frontend**.  
Created for the **Junior Software Developer – Cross Cutting (Ref: 12153)** application.

---

## Table of Contents

- [Description](#description)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Usage](#usage)
- [Initialize Database](#initialize-database)
- [Running Tests](#running-tests)
- [Example API Calls](#example-api-calls)
- [License](#license)

---

## Description

This project is a backend service for the HMCTS frontend application. It handles:

- API requests and responses
- Database interactions
- Automated tests for core functionality

The backend is built with Python 3.

---

## Project Structure
```
hmcts_backend/
│
├── app.py              # Main application entry
├── test_tasks.py       # Unit tests
├── db/
│   ├── init_db.py      # Database initialization script
│   └── connection.py   # DB connection module
│ 
├── requirements.txt    # Python dependencies
└── README.md           # Project documentation
```

---

## Installation

1. **Clone the repository:**
```bash
git clone https://github.com/mooch-boop/repo.git
cd repo 
```

2. **Create Python Environment:**
```bash
python3 -m venv venv 
```

3. **Activate Environment:**
```bash
source venv/bin/activate 
```

4. **Install dependencies:**
```bash
pip install -r requirements.txt 
```

---

## Usage
```bash
python3 app.py 
```

---

## Initialize Database

**BEFORE Running App:**
```bash
cd hmcts_backend 
python3 -m db.init_db
```

**Expected Output:**
```
Database initialized successfully.
```

---

## Running Tests
```bash
pytest tests/test_tasks.py
```