# Canadian OHS Dashboard

## Project Overview
The Canadian OHS Dashboard is a Django-based data analysis project that presents findings from a processed Canadian Occupational Health and Safety survey dataset stored in SQLite.

The project focuses on identifying patterns in:
- hazard exposure burden
- injury risk
- work ability
- stress
- sleep
- overall health
- incident-event types
- occupation-level risk

The website is designed as a read-only dashboard interface for presenting results from a preprocessed dataset rather than accepting public file uploads.

---

## Project Goals
This project was built to:
- clean and structure OHS survey data
- store cleaned and derived values in SQLite
- generate chart-based findings from backend logic
- present the results through a dashboard
- support backend validation through reusable SQLite inspection queries and notes

---

## Tech Stack
- **Python**
- **Django**
- **SQLite**
- **Matplotlib**
- **HTML / CSS**

---

## Main Features
- Preprocessed OHS survey dataset stored in SQLite
- Derived burden, injury, sleep, stress, health, and work-ability fields
- Nine dashboard charts for presenting key findings
- Reusable SQL inspection query file for backend validation
- Supporting project notes for chart inventory, backend flow, SQLite findings, and conclusions

---

## Final Dashboard Scope
The dashboard currently presents 9 charts:

1. How Heavy Workers’ Total Hazard Exposure Is
2. How Many Different Hazards Workers Face Regularly
3. Injury Rate at Low, Medium, and High Exposure Levels
4. Hazard Exposure and Ability to Keep Doing the Job
5. Stress Levels at Different Hazard Exposure Levels
6. Sleep Patterns of Workers in High-Exposure Jobs
7. Overall Health at Different Hazard Exposure Levels
8. Most Common Types of Reported Injury or Incident Events
9. Which Occupations Have the Highest Exposure and Injury Risk

---

## Project Structure
```text
ohs_canadian_data_dashboard/
├── canadian_data_dashboard/
├── dashboard/
├── templates/
├── sql/
│   └── inspection_queries.sql
├── manage.py
├── db.sqlite3
├── backend_flow_notes.txt
├── backend_sanity_checklist.txt
├── chart_inventory_notes.txt
├── sqlite_conclusions.txt
└── sqlite_findings_notes.txt

Important Files

Backend
	•	dashboard/models.py
Defines the SQLite-backed data models.
	•	dashboard/services/cleaning.py
Handles cleaning and derived-field logic.
	•	dashboard/services/importer.py
Handles dataset import and row processing.
	•	dashboard/services/chart_data.py
Prepares chart-specific backend summaries.
	•	dashboard/services/chart_generator.py
Generates chart images using Matplotlib.
	•	dashboard/views.py
Connects backend logic to the templates.

Templates
	•	templates/upload.html
Used as the project home / entry page.
	•	templates/dashboard.html
Displays the final dashboard and chart results.

SQLite / Notes
	•	sql/inspection_queries.sql
Contains reusable SQLite inspection and validation queries.
	•	sqlite_findings_notes.txt
Stores SQLite-backed findings.
	•	sqlite_conclusions.txt
Stores concise backend-supported conclusions.
	•	chart_inventory_notes.txt
Lists the final chart set and what each chart proves.
	•	backend_flow_notes.txt
Explains the backend flow from dataset input to chart output.
	•	backend_sanity_checklist.txt
Stores the final backend validation checklist.

⸻

How the Backend Works
	1.	The dataset is imported and processed.
	2.	Raw survey values are cleaned.
	3.	Derived fields are created for burden, injury, sleep, stress, health, work ability, and event types.
	4.	Cleaned and derived values are stored in SQLite.
	5.	Backend chart-data functions read the SQLite data.
	6.	Matplotlib generates chart images.
	7.	Django templates display the results in the dashboard.

⸻

SQLite Validation Work

The project includes SQLite validation support through:
	•	import checks
	•	grouped field summaries
	•	validity linkage queries
	•	sample row inspection
	•	chart-support queries
	•	occupation-level queries

This was used to verify that:
	•	imports succeeded correctly
	•	derived fields were populated consistently
	•	grouped fields matched validity rules
	•	chart logic aligned with the stored backend data

⸻

Key Findings

Some of the strongest backend-supported findings include:
	•	Workers in higher exposure burden tiers show much higher injury rates than workers in lower burden tiers.
	•	Several occupation groups, especially maintenance, construction, transport, and some health-support roles, show both high exposure burden and high injury risk.
	•	Hazard burden appears connected not only to injury outcomes, but also to stress, sleep, work ability, and overall health patterns.

⸻

How to Run the Project

1. Go to the project folder
cd /Users/jeiarcrz/Desktop/Python/ohs_canadian_data_dashboard

2. Install dependencies

If needed:
pip install django matplotlib

3. Run the Django server
python3 manage.py runserver

4. Open in browser
Home page:
http://127.0.0.1:8000/
Dashboard:
http://127.0.0.1:8000/dashboard/

Notes About Data Input

The instructor-facing website is designed as a presentation dashboard and does not expose a public file-upload workflow.

The dataset used by the dashboard has already been:
	•	validated
	•	cleaned
	•	stored in SQLite
	•	checked using backend inspection queries

⸻

Future Improvements

Possible future improvements include:
	•	improving final chart style consistency
	•	refining dashboard presentation quality
	•	adding a dedicated CSS file
	•	improving README screenshots and documentation
	•	improving chart readability for presentation

⸻

Author

Created by Jedidiah / romeocrz23 for the Canadian OHS dashboard project.
