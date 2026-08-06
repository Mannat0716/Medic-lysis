# Medic-Lysis

## Hospital Analytics and Intelligence Platform

Medic-Lysis is a Hospital Analytics Dashboard built using Python, Streamlit, MySQL, Plotly, Pandas, and SQLAlchemy.

The platform enables healthcare organizations to manage patient records, analyze hospital operations, monitor key performance indicators, track medicine inventory, optimize bed utilization, and generate predictive insights through an interactive web application.

This project demonstrates practical implementation of database management, data analytics, visualization, and machine learning integration in healthcare.

---

# Overview

Medic-Lysis provides a centralized healthcare analytics system where hospital data can be uploaded, stored, analyzed, and visualized.

The application integrates:

- Patient record management
- Hospital performance analytics
- Bed capacity monitoring
- Medicine inventory intelligence
- Readmission prediction
- Machine learning-based forecasting

The system uses MySQL as the backend database and Streamlit as the interactive dashboard interface.

---

# Features

## Executive Dashboard

- Hospital performance KPIs
- Admission and discharge analysis
- Department-wise insights
- Interactive charts and visualizations
- Operational performance monitoring

---

## Patient Records Management

- View hospital patient records
- Add new patient records directly into MySQL
- Store admission, diagnosis, treatment, and outcome details
- Search and filter patient information

---

## Hospital Data Upload

- Upload hospital datasets
- Automated insertion into MySQL database
- Data validation and record management

---

## Bed Management and Prediction

- Monitor hospital bed availability
- Analyze hospital capacity
- Forecast future bed requirements using machine learning
- Support hospital resource planning

---

## Medicine Intelligence

- Track medicine inventory
- Monitor stock availability
- Analyze medicine usage patterns
- Generate inventory insights

---

## Readmission Prediction

- Machine learning model to predict patient readmission risk
- Patient-based risk analysis
- Predictive healthcare insights

---

# Technology Stack

## Programming Language

- Python

## Framework

- Streamlit

## Database

- MySQL

## Data Processing

- Pandas
- NumPy

## Visualization

- Plotly

## Database Connectivity

- SQLAlchemy
- PyMySQL

## Machine Learning

- Scikit-learn
- Joblib

---

# Project Structure


Medic-Lysis/
│
├── APP.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── pages/
│ ├── Executive Dashboard
│ ├── Patient Records
│ ├── Bed Prediction
│ ├── Readmission Prediction
│ ├── Medicine Intelligence
│ └── Add New Record
│
├── utils/
│ ├── database.py
│ └── styles.py
│
└── .streamlit/
└── secrets.toml


---

# Installation

## Clone the Repository

```bash
git clone https://github.com/Mannat0716/Medic-Lysis.git
