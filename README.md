# GRD-04 Peak Shaving Discharge Research Dashboard

## Project Overview

This project analyzes household electricity demand, solar power generation, and battery charging and discharging behavior using residential energy data.

The study focuses on understanding how battery operation relates to household electricity demand, particularly during normal-load and peak-load periods.

## Research Title

**Analysis of Battery Charging and Discharging Behavior During Household Peak Demand**

## Dataset Information

- **Dataset:** NextGen Energy Storage Trial
- **Selected Household:** ID 114
- **Observation Period:** January–December 2018
- **Data Interval:** Five-minute readings
- **Total Observations:** 105,120
- **Dataset File:** `0-id_114.csv`

Dataset source: https://zenodo.org/records/14885589

Dataset authors: Björn Sturmberg and Marnie Shaw.

## Technologies Used

- Python
- Flask
- Pandas
- NumPy
- Matplotlib
- SQLite
- HTML and CSS

## Main Features

1. User registration and login authentication
2. Protected research dashboard
3. Dataset loading and preprocessing
4. Statistical analysis and comparisons
5. Data cleaning summary
6. Static data visualizations
7. Animated data visualizations
8. Refresh Analysis functionality
9. CSV export functionality
10. Application error handling

## Project Structure

```text
FinalProject_Silvano/
│
├── data/
│   └── 0-id_114.csv
│
├── instance/
├── static/
│   ├── animations/
│   ├── css/
│   └── images/
│
├── templates/
├── visualizations/
│
├── analysis_helpers.py
├── app.py
├── forms.py
├── models.py
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Silvano0823/-FinalProject_Silvano.git
```

### 2. Open the Project Folder

```bash
cd -FinalProject_Silvano
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Virtual Environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Application

```bash
python app.py
```

Open the application in your browser:

http://127.0.0.1:5000

## CSV Export Files

The application provides downloadable CSV files:

- Cleaned Energy Dataset
- Overall Statistics
- Battery Mode Comparison
- Load Category Comparison

## Dataset Attribution

Sturmberg, B., and Shaw, M. (2025). *Select data from the NextGen energy storage trial in the ACT, Australia*. Zenodo. https://doi.org/10.5281/zenodo.14885589

## Project Purpose

This research dashboard demonstrates the application of data preprocessing, statistical analysis, visualization, and web development techniques in examining residential energy storage behavior.