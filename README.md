# 📊 Sales & Revenue Analysis Dashboard

An interactive web dashboard built with Python and Plotly Dash to analyze sales and revenue data. Supports CSV and Excel file imports with real-time filtering and KPI tracking.

---

## 🚀 Features

- **File Import** — Upload your own CSV or Excel file via drag & drop
- **KPI Cards** — Total Revenue, Units Sold, Total Profit, Profit Margin %
- **Interactive Filters** — Filter by Region, Category, Product, and Date Range
- **5 Charts:**
  - Monthly Revenue Trend (line chart)
  - Revenue by Category (donut chart)
  - Top Products by Revenue (bar chart)
  - Revenue by Region (bar chart)
  - Profit Margin % by Product (color-coded bar chart)

---

## 🗂️ Project Structure

```
Sales_and_Revenue_Analysis_DashBoard/
│
├── app.py              # Main Dash application
├── data_loader.py      # CSV / Excel data loader
├── sample_data.csv     # Sample sales dataset (60 rows, 6 months)
├── requirements.txt    # Python dependencies
└── README.md
```

---

## ⚙️ Setup & Installation

### 1. Install Python
Download from https://www.python.org/downloads/  
> ✅ Make sure to check **"Add Python to PATH"** during installation

### 2. Install Dependencies
Open a terminal in the project folder and run:
```bash
python -m pip install -r requirements.txt
```

### 3. Run the App
```bash
python app.py
```

### 4. Open in Browser
Navigate to: **http://127.0.0.1:8050**

---

## 📁 Data Format

Your CSV or Excel file must have these columns:

| Column | Type | Example |
|---|---|---|
| Date | date | 2024-01-15 |
| Product | string | Laptop Pro |
| Category | string | Electronics |
| Region | string | North |
| Units_Sold | integer | 12 |
| Unit_Price | float | 1200 |
| Revenue | float | 14400 |
| Cost | float | 9600 |

---

## 🛠️ Tech Stack

| Tool | Purpose |
|---|---|
| [Python](https://python.org) | Core language |
| [Dash](https://dash.plotly.com) | Web dashboard framework |
| [Plotly](https://plotly.com) | Interactive charts |
| [Pandas](https://pandas.pydata.org) | Data processing |
| [OpenPyXL](https://openpyxl.readthedocs.io) | Excel file support |

---

## 👤 Author

Built as part of a Data Analytics Internship project.
