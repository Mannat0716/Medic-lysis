Medic-Lysis
Hospital Analytics and Intelligence Platform

Medic-Lysis is an end-to-end Hospital Analytics Dashboard built using Python, Streamlit, MySQL, Plotly, Pandas and SQLAlchemy.

The platform helps healthcare organizations manage patient records, analyze hospital operations, monitor key performance indicators, track medicine inventory, optimize bed utilization, and generate predictive insights through interactive dashboards.

This project demonstrates practical implementation of database management, data analytics, visualization, and machine learning integration in healthcare.

Overview

Medic-Lysis provides a centralized healthcare analytics system where hospital data can be uploaded, stored, analyzed, and visualized.

The application integrates:

Patient management
Hospital performance analytics
Bed capacity monitoring
Medicine inventory intelligence
Readmission prediction
Machine learning-based forecasting

The system uses MySQL as the backend database and Streamlit as the interactive web application interface.

Features
Executive Dashboard
Hospital performance KPIs
Admission and discharge analysis
Department-wise insights
Interactive charts and visualizations
Operational performance monitoring
Patient Records Management
View patient records
Add new patient records directly into MySQL
Store admission, diagnosis, treatment, and outcome details
Search and filter patient information
Hospital Data Upload
Upload hospital datasets
Automated data insertion into MySQL tables
Database validation and record management
Bed Management and Prediction
Monitor hospital bed availability
Analyze bed utilization
Predict future bed requirements using machine learning
Support hospital capacity planning
Medicine Intelligence
Track medicine inventory
Monitor stock availability
Analyze medicine usage patterns
Identify inventory insights
Readmission Prediction
Machine learning model to predict patient readmission risk
Feature-based patient analysis
Predictive healthcare insights
Technology Stack
Programming Language
Python
Framework
Streamlit
Database
MySQL
Data Processing
Pandas
NumPy
Visualization
Plotly
Database Connectivity
SQLAlchemy
PyMySQL
Machine Learning
Scikit-learn
Joblib
Project Structure
Medic-Lysis/
│
├── APP.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── pages/
│   ├── Executive Dashboard
│   ├── Patient Records
│   ├── Bed Prediction
│   ├── Readmission Prediction
│   ├── Medicine Intelligence
│   └── Add New Record
│
├── utils/
│   ├── database.py
│   └── styles.py
│
└── .streamlit/
    └── secrets.toml
Installation
Clone the Repository
git clone https://github.com/Mannat0716/Medic-Lysis.git
Navigate to Project Folder
cd Medic-Lysis
Create Virtual Environment
python -m venv venv
Activate Virtual Environment
Windows
venv\Scripts\activate
macOS/Linux
source venv/bin/activate
Install Dependencies
pip install -r requirements.txt
Database Configuration

Create the following file:

.streamlit/secrets.toml

Add your MySQL credentials:

[mysql]
username="your_username"
password="your_password"
host="your_host"
port=3306
database="your_database"

Database credentials should never be uploaded to GitHub.

Running the Application

Run Streamlit:

streamlit run APP.py

The application will open in your browser.

Database Tables

Medic-Lysis uses MySQL tables including:

hospital_records
bed_management
medicine_inventory
appointments
ml_predictions
Highlights
Real-time hospital KPIs
Interactive healthcare dashboards
MySQL database integration
Patient record management
Predictive analytics
Machine learning implementation
Hospital capacity forecasting
Medicine inventory analysis
Modern Streamlit interface
Security

Sensitive information such as database credentials is stored using:

.streamlit/secrets.toml

The file is excluded from GitHub using .gitignore to protect confidential information.

Author
Mannat Koul

GitHub:
https://github.com/Mannat0716/Medic-Lysis

Project

Medic-Lysis
Hospital Analytics and Intelligence Platform
