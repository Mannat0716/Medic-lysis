import pandas as pd

df = pd.read_csv("/Users/mannatkoul/Downloads/mediclysis_master_dataset.csv")

# Patients
patients = df[
[
"patient_id",
"name",
"age",
"gender",
"blood_group",
"phone",
"email",
"city",
"state",
"pincode",
"height_cm",
"weight_kg",
"bmi",
"glucose_mg_dl",
"hba1c_percent",
"blood_pressure",
"diabetes",
"hypertension",
"asthma",
"heart_disease",
"smoking",
"alcohol"
]
]

# Hospital Records
hospital = df[
[
"patient_id",
"department",
"doctor_name",
"admission_type",
"admission_date",
"discharge_date",
"previous_admissions",
"readmitted",
"length_of_stay_days"
]
]

# Medicine
medicine = df[
[
"medicine_id",
"medicine_name",
"medicine_category",
"supplier",
"current_stock",
"remaining_stock",
"minimum_stock",
"maximum_stock",
"quantity_used",
"expiry_date"
]
]

# Beds
beds = df[
[
"admission_date",
"department",
"total_beds",
"occupied_beds",
"available_beds",
"bed_occupancy_rate"
]
]

# Appointment
appointments = df[
[
"patient_id",
"appointment_date",
"attended",
"no_show"
]
]

# Predictions
predictions = df[
[
"patient_id",
"diabetes_risk_score",
"heart_disease_risk_score",
"readmission_risk_score",
"stockout_flag",
"excess_inventory_flag",
"expiry_risk_flag"
]
]

patients.to_csv("dataset/patients.csv",index=False)
hospital.to_csv("dataset/hospital_records.csv",index=False)
medicine.to_csv("dataset/medicine_inventory.csv",index=False)
beds.to_csv("dataset/bed_management.csv",index=False)
appointments.to_csv("dataset/appointments.csv",index=False)
predictions.to_csv("dataset/ml_predictions.csv",index=False)

print("Done")
