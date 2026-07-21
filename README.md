# Medic-Lysis

> Hospital Analytics Dashboard built using **Python, Streamlit, MySQL, Plotly, Pandas, and SQLAlchemy**.

---

## Overview

Medic-Lysis is a modern Hospital Analytics Dashboard that enables healthcare organizations to manage patient records, upload hospital datasets, monitor key performance indicators, analyze department-wise performance, and generate interactive reports through an intuitive web interface.

The project demonstrates practical implementation of database management, data analytics, visualization, and web application development.

---

## Features

- Executive Dashboard
- Patient Records Management
- Add New Patient Records
- Upload Hospital Data
- Department-wise Analysis
- Interactive Charts
- MySQL Database Integration
- Search & Filter Records
- Summary Reports
- Modern Streamlit UI

---

## Tech Stack

- Python
- Streamlit
- MySQL
- SQLAlchemy
- Pandas
- Plotly
- NumPy

---

## Project Structure

```text
Medic-Lysis/
│
├── APP.py
├── requirements.txt
├── README.md
├── .gitignore
├── pages/
├── utils/
└── .streamlit/
    └── config.toml
```

---

## Installation

Clone the repository:

```bash
git clone https://github.com/Mannat0716/Medic-Lysis.git
```

Go to the project folder:

```bash
cd Medic-Lysis
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it:

**Windows**

```bash
venv\Scripts\activate
```

**macOS/Linux**

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create:

```text
.streamlit/secrets.toml
```

Example:

```toml
[mysql]
username="root"
password="your_password"
host="localhost"
port=3306
database="hospital_analytics"
```

Run the application:

```bash
streamlit run APP.py
```

---

## Highlights

- Real-time hospital KPIs
- Persistent MySQL database
- Interactive dashboards
- Patient management
- Department analytics
- Dynamic visualizations

---

## Security

Database credentials are stored in `.streamlit/secrets.toml`, which is excluded from version control using `.gitignore`.

---

## 👤 Author

**Mannat Koul**

GitHub: https://github.com/Mannat0716/Medic-Lysis

---

If you like this project, consider giving it a star.