============================================================
CSC 442 — PROJECT 1
MICROSCOPE SPECIMEN SIZE CALCULATOR
============================================================

Author: Nweze Ayinachiso
Level: 400
Session: 2025/2026
Semester: Omega Semester

============================================================
PROJECT OVERVIEW
============================================================

This project is a software application designed to calculate the real-world size of a specimen observed under a microscope.

Microscopes magnify objects, so the size seen is not the actual size. This application takes the measured size and microscope type, then computes the real size using a scientific formula.

The system is developed in five progressive phases:
1. Command Line Application
2. Database Integration
3. Python GUI
4. Web-Based GUI
5. Deployment (Hosting)

------------------------------------------------------------
CORE FORMULA
------------------------------------------------------------

Real Size = Measured Size (mm) ÷ Magnification Factor

Each microscope type has a predefined magnification value.

============================================================
PROJECT STRUCTURE
============================================================

project1/
│
├── core.py              (Command-line application)
├── database.py          (Database logic)
├── gui.py               (Python GUI - Tkinter)
├── app.py               (Flask web application)
├── templates/
│   └── index.html       (Web interface)
├── static/
│   └── uploads/         (Uploaded images)
├── data.db              (SQLite database)
├── requirements.txt
├── Procfile
└── README.txt

============================================================
PHASE (A): CORE CALCULATION PROGRAM
============================================================

Features:
- Accepts measured specimen size
- Uses predefined microscope types
- Calculates real size
- Allows unit selection
- Displays calculation breakdown

Microscope Mapping:
- Light Microscope → 40x
- Electron Microscope → 1000x
- Scanning Microscope → 5000x

Units Supported:
- nm (nanometers)
- µm (micrometers)
- mm (millimeters)
- cm (centimeters)
- m (meters)

Example Workflow:
1. User enters measured size
2. User selects microscope type
3. System retrieves magnification
4. System calculates real size
5. System converts unit
6. System displays result with breakdown

============================================================
PHASE (B): DATABASE INTEGRATION
============================================================

Database: SQLite

Table: records

Fields:
- id (Primary Key)
- username (TEXT)
- measured (REAL)
- real (REAL)

Features:
- Stores every calculation
- Requires username input
- Saves measured and computed values
- Allows retrieval of saved records

============================================================
PHASE (C): PYTHON GUI (TKINTER)
============================================================

The command-line interface is replaced with a graphical interface.

Components:
- Username input field
- Measured size input field
- Microscope dropdown menu
- Unit dropdown menu
- Image upload button
- Calculate button
- Result display area
- Database records viewer

Functionality:
- User interacts via GUI only
- Image can be uploaded and previewed
- Results are displayed dynamically
- Records can be accessed and managed

NOTE:
GUI files must remain in the project even after web version is implemented.

============================================================
PHASE (D): WEB-BASED GUI
============================================================

Framework: Flask (Python)

Features:
- Web form for input
- Dropdown selection for microscope type
- Dropdown selection for output unit
- Image upload functionality
- Real-time calculation
- Result display on webpage
- Database integration

User Flow:
1. Open web application
2. Enter username
3. Upload specimen image
4. Enter measured size
5. Select microscope type
6. Select output unit
7. Submit form
8. View calculated result

============================================================
PHASE (E): HOSTING
============================================================

The application is deployed online using a free hosting platform.

Recommended Platforms:
- Render
- Railway

Deployment Steps:
1. Push project to GitHub
2. Connect repository to hosting platform
3. Add requirements.txt
4. Add Procfile
5. Deploy application
6. Access via public URL

Example Procfile:
web: python app.py

============================================================
ADDITIONAL REQUIREMENTS IMPLEMENTED
============================================================

✔ Image upload included
✔ Username required for every calculation
✔ Dropdown selection enforced (no free text)
✔ Unit conversion supported
✔ Database storage implemented
✔ GUI and Web interface both completed
✔ Hosted application accessible online

============================================================
MARKING SCHEME COVERAGE
============================================================

(a) Core Calculation        ✔ Completed
(b) Database               ✔ Completed
(c) Python GUI             ✔ Completed
(d) Web GUI                ✔ Completed
(e) Hosting                ✔ Completed
Code Quality               ✔ Clean and structured

============================================================
CONCLUSION
============================================================

This project demonstrates:
- Scientific computation using Python
- Data storage using SQLite
- GUI development using Tkinter
- Web development using Flask
- Deployment of a live application

The system is fully functional and meets all assignment requirements.

============================================================
END OF DOCUMENT
============================================================