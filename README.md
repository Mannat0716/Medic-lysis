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


Medic-Lysis

> AI-powered Hospital Analytics & Management System built with Python, Streamlit, MySQL, and Machine Learning.

---

## Project Structure

Medic-Lysis/
│
├── APP.py # Main Streamlit application
├── requirements.txt # Project dependencies
├── README.md # Project documentation
├── .gitignore # Files excluded from GitHub
│
├── pages/ # Streamlit application pages
│ ├── Executive Dashboard # Hospital KPI monitoring and analytics
│ ├── Patient Records # View and manage patient records
│ ├── Upload Data # Upload hospital datasets
│ ├── Bed Management # Monitor hospital bed availability
│ ├── Bed Prediction # Predict future bed requirements
│ ├── Readmission Prediction # Predict patient readmission risk
│ ├── Medicine Intelligence # Analyze medicine inventory
│ ├── Add New Record # Add new patient records
│ └── Reports # Generate analytical reports
│
├── utils/ # Reusable project utilities
│ ├── database.py # MySQL database connection
│ ├── styles.py # Custom Streamlit styling
│ └── model/ # Machine learning scripts
│ ├── import_data.py # Import datasets into database
│ ├── train_bed.py # Train bed prediction model
│ └── train_readmission.py # Train readmission prediction model
│
├── datasets/ # Hospital datasets
│ ├── hospital_records.csv
│ ├── bed_management.csv
│ ├── medicine_inventory.csv
│ ├── appointments.csv
│ └── ml_predictions.csv
│
├── models/ # Trained machine learning models
│ ├── bed_prediction_model.pkl
│ └── readmission_model.pkl
│
├── upload_all.py # Upload datasets to MySQL
├── test_connection.py # Test database connection
│
└── .streamlit/
├── secrets.toml # Database credentials
└── config.toml # Streamlit configuration

# Installation

## Clone the Repository

```bash
git clone https://github.com/Mannat0716/Medic-Lysis.git
