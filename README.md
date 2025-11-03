🧠 Quiz Master App

A Flask-based Quiz Management System designed for students and teachers.
This modern web application allows admins (teachers) to create and manage quizzes while students can attempt quizzes with a built-in timer and view their results.

🚀 Features
👨‍🏫 For Admin (Teachers)

Create, edit, and delete subject-wise and chapter-wise quizzes

Add multiple-choice questions (MCQs) with correct answers

Manage all quizzes through an intuitive dashboard

View and monitor students’ quiz attempts and performance

🎓 For Students

View available quizzes by subject and chapter

Attempt quizzes with a timer

Get instant results and feedback on correct/incorrect answers

Review past attempts

🛠️ Tech Stack
Component	Technology Used
Frontend	HTML, CSS, Bootstrap, Jinja2 Templates
Backend	Flask (Python)
Database	SQLite
Architecture	MVC (Model-View-Controller)
Operations	Full CRUD Functionality (Create, Read, Update, Delete)
⚙️ Project Structure
Quiz-Master/
│
├── static/                # CSS, JS, and images
├── templates/             # Jinja2 HTML templates
│   ├── base.html
│   ├── index.html
│   ├── admin_dashboard.html
│   ├── quiz_list.html
│   ├── quiz_attempt.html
│   ├── result.html
│   └── login.html
│
├── app.py                 # Main Flask application
├── models.py              # Database models (Quiz, Question, User)
├── database.db            # SQLite database file
├── requirements.txt       # Python dependencies
└── README.md              # Project documentation

🔧 Installation & Setup

Clone the repository

git clone https://github.com/yourusername/quiz-master.git
cd quiz-master


Create a virtual environment (optional but recommended)

python -m venv venv
source venv/bin/activate   # For Linux/Mac
venv\Scripts\activate      # For Windows


Install dependencies

pip install -r requirements.txt


Run the Flask app

python app.py


Open your browser
Visit http://127.0.0.1:5000/

🧩 Core Functionalities

User Authentication: Secure login for admin and students

Quiz Management: Add, edit, and delete quizzes

Question Management: Add questions with correct answers

Timed Quizzes: Each quiz runs with a countdown timer

Result Evaluation: Automatic scoring and result display

Responsive UI: Built with Bootstrap for all device sizes

📸 Screenshots

(Add your screenshots here — for example:)

![Dashboard Screenshot](static/images/dashboard.png)
![Quiz Attempt Page](static/images/quiz_attempt.png)

🎯 Future Enhancements

Add student registration and profile management

Implement leaderboard and performance analytics

Support for importing/exporting quiz data

Add email notifications for results

💡 Learning Outcomes

Hands-on experience with Flask CRUD operations

Use of Jinja templating for dynamic front-end rendering

Integration of SQLite for lightweight data management

Building admin and student workflows for real-world applications

👩‍💻 Author

Vatsal Gupta
📧 [vatsalgupta1008@gmail.com
]
💻 GitHub: https://github.com/vatsalgupta1008-max
