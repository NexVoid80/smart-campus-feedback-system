# Campus Service Feedback System (PS-18)

A modern, responsive, and privacy-preserving full-stack web application designed for campus service feedback collection, real-time analytics, sentiment tracking, and administrative triage.

---

## Features & PRD Compliance

### 1. Student Feedback Portal
- **Service Selection (FR-001)**: Interactive catalog of campus services (Dining, Library, IT Support, Facilities, Housing, Health & Counseling, Transportation, Career Center) with real-time ratings and operating hours.
- **5-Star Rating System (FR-002)**: Interactive rating component with instant label feedback and color states.
- **Criteria Breakdown**: Aspect evaluations for Cleanliness, Speed/Wait Time, Staff Friendliness, and Accessibility.
- **Structured Feedback (FR-003)**: Category tag selection and optional detailed comments with character counter.
- **Guaranteed Anonymity (FR-004)**: Zero collection of student IDs, email addresses, or IP addresses (FERPA-compliant).
- **Anonymous Tracking Token**: Generates unique public reference codes (`FB-XXXXXXXX`) so students can check official manager replies anonymously.

### 2. Administrator & Service Manager Dashboard
- **Aggregate Analytics & KPIs (FR-005, FR-006)**: Total submissions, campus-wide average rating, satisfaction percentage, resolution rates, and critical alert monitoring.
- **Interactive Visualizations (Chart.js)**:
  - **Satisfaction Trend Over Time**: Daily average ratings and submission volume line/bar chart.
  - **Star Rating Distribution**: Donut breakdown of 1 to 5 star ratings.
  - **Service Performance Comparison**: Horizontal bar ranking of all campus units.
  - **Aspect Evaluations**: Progress benchmarks for Cleanliness, Speed, Staff, and Access.
- **Feedback Triage & Resolution Stream**:
  - Filterable by Service, Star Rating, Resolution Status, Sentiment, Urgent Flag, and Search query.
  - Management reply dialog with internal admin notes and status transitions (`New` -> `Under Review` -> `In Progress` -> `Resolved`).
- **Reporting & Compliance Export**: One-click export of filtered feedback data to CSV and JSON formats.

---

## Quickstart Guide

### Prerequisites
- Python 3.10+
- Flask (`pip install flask`)

### Running Locally

1. **Navigate to the project directory:**
   ```bash
   cd C:\Users\eknat\.gemini\antigravity\scratch\campus-feedback-system
   ```

2. **Initialize and seed database:**
   ```bash
   python seed_data.py
   ```

3. **Start the web application:**
   ```bash
   python app.py
   ```

4. **Access the application:**
   Open your browser and navigate to:
   **[http://127.0.0.1:5000](http://127.0.0.1:5000)**

5. **Run automated test suite:**
   ```bash
   python test_system.py
   ```

---

## REST API Documentation

| Endpoint | Method | Description |
|---|---|---|
| `/api/services` | `GET` | Retrieve active services with average ratings and review counts |
| `/api/services/<id>` | `GET` | Get single service profile |
| `/api/feedback` | `POST` | Submit anonymous student feedback |
| `/api/feedback` | `GET` | Query and filter feedback stream for admin dashboard |
| `/api/feedback/<id>` | `GET` | Retrieve detailed feedback entry with response thread |
| `/api/feedback/track/<code >` | `GET` | Anonymous tracking endpoint for students |
| `/api/feedback/<id>/respond` | `POST` | Post service manager reply |
| `/api/feedback/<id>/status` | `PATCH` | Update feedback resolution status |
| `/api/analytics/summary` | `GET` | Aggregate KPI metrics and star distributions |
| `/api/analytics/trends` | `GET` | Daily rating averages and volume time-series |
| `/api/export/csv` | `GET` | Download filtered feedback as CSV |
| `/api/export/json` | `GET` | Download filtered feedback as JSON |
