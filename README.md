CampusX Automated Refund Agent

An automated course refund assistant built with Google Agent Development Kit (ADK), Gemini (gemini-3.5-flash-lite), and SQLite. It verifies student accounts, checks refund eligibility against policy rules, saves refund requests to a local database, and tracks request status across sessions.

Features

• Account lookup: Identifies students by their registered email before sharing enrollment or refund details.
• Policy enforcement: Approves full refunds only when a course was purchased within 7 days and completion is strictly under 20%.
• Persistent SQLite storage: Reads from and updates campusx.db (students, courses, and enrollments tables).
• Status tracking: Lets students check whether an existing request is refund_requested or refunded in a new session.
• Demo-safe behavior: Updates local database records only and never claims that real money has been transferred.

Project Structure

Show Code
Download diagram SVG

Custom Tools (tools.py)


Tool	Purpose
identify_student(email)
	Finds a student record using their registered email address.
get_my_enrollments(email)
	Lists all course enrollments, dates, prices, completion, and status.
get_refund_policy()
	Returns the active 7-day window and under-20% completion rules.
check_refund_eligibility(email, enrollment_id)
	Checks whether an active enrollment qualifies for a full refund.
request_refund(enrollment_id, reason)
	Sets status to refund_requested and saves the student's reason.
get_refund_status(email, enrollment_id)
	Returns the current refund status and saved reason for an enrollment.


Setup & Run

1. Install dependenciesbash
pip install google-adk
Use code with caution.
2. Configure your API keyCreate campusx_refund_agent/.env:env
GOOGLE_API_KEY=your_gemini_api_key_here
Use code with caution.
3. Seed the SQLite databaseRun this inside campusx_refund_agent/:bash
python setup_database.py
Use code with caution.
4. Start the ADK Web UIRun this from the parent directory that contains campusx_refund_agent/:bash
adk web
Use code with caution.
Open the local URL printed in the terminal and select campusx_refund_agent.

Sample Test Accounts


Name	Email	Courses & Test Scenario
Rahul Sharma
	rahul@example.com	Google ADK (eligible: 2 days ago, 15% done) and LLMOps (ineligible: 10 days ago, 5% done)
Priya Verma
	priya@example.com	Google ADK (ineligible: 35% done) and Advanced RAG (eligible: 1 day ago, 10% done)
Aman Gupta
	aman@example.com	LLMOps (eligible: 4 days ago, 12% done) and Advanced RAG (ineligible: 14 days ago, 8% done)
Neha Singh
	neha@example.com	Google ADK (eligible: 5 days ago, 0% done) and LLMOps (ineligible: 20 days ago, 50% done)
Vikram Mehta
	vikram@example.com	Advanced RAG (refund_requested) and Google ADK (refunded)


Inspect or Reset the Database

• Terminal:bash
sqlite3 -header -column campusx.db "SELECT * FROM students; SELECT * FROM courses; SELECT * FROM enrollments;"
Use code with caution.
• GUI: Open campusx_refund_agent/campusx.db in DB Browser for SQLite or with the SQLite Viewer extension in VS Code.
• Reset demo data: Re-run python setup_database.py inside campusx_refund_agent/.

Before Pushing to GitHub

Add a .gitignore file so your API key and local database state are not uploaded:
gitignore
.env
__pycache__/
*.pyc
campusx.db
Use code with caution.
