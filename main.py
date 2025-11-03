from flask import Flask, render_template, session, jsonify, request, redirect, url_for, flash
from application.models import db
from application.config import Config
from application.models import *  
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func
#from routes import routes
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

app = Flask(__name__)
app.config.from_object(Config)


#db = SQLAlchemy(app)
db.init_app(app)
#app.register_blueprint(routes)
with app.app_context():
    db.create_all()# Create tables if they do not exist
    role_exist=Role.query.filter_by(role_name='participant').all()
    if len(role_exist)==0:
        role=Role(role_name='participant')
        db.session.add(role)
        db.session.commit()
    
    role_exist=Role.query.filter_by(role_name='admin').all()
    if len(role_exist)==0:
        role=Role(role_name='admin')
        db.session.add(role)
        db.session.commit()
    admin=User.query.filter_by(username='admin').first()
    if not admin:
        admin=User(email='admin@gmail.com',username='admin',password_hash='admin',name='admin',is_admin=True,role_id=1)
        db.session.add(admin)
        db.session.commit()
def auth_required(func):
    @wraps(func)
    def inner(*args,**kwargs):
        if 'user_id' not in session:
            flash('You need to login first!')
            return redirect(url_for('login'))
        return func(*args,**kwargs)
    return inner
def admin_required(func):
    @wraps(func)
    def inner(*args,**kwargs):
        if 'user_id' not in session:
            flash('You need to login first!')
            return redirect(url_for('login'))
        user=User.query.get(session['user_id'])
        if not user.is_admin:
            flash('You are not authorised to view this page.')
            return redirect(url_for('home'))
        return func(*args,**kwargs)
    return inner

@app.route('/')
def home():
    if 'user_id' in session:
        user = User.query.get(session['user_id'])

        if not user:
            flash('Invalid session. Please log in again.', 'danger')
            session.clear()
            return redirect(url_for('login'))

        # Redirect based on the user role
        if user.is_admin:
            return redirect(url_for('dashboard'))
        else:
            return redirect(url_for('student_dashboard'))

    # Render the home page for unauthenticated users
    return render_template('home.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')
    else:
        email = request.form.get('email', None)
        password = request.form.get('password', None)
        

        # Data Validation
        if not email:
            flash('Email is required')
            return redirect(url_for('login'))
        if not password:
            flash('Password is required')
            return redirect(url_for('login'))
        
        user = User.query.filter_by(email=email).first()
        if not user:
            flash('Invalid email')
            return redirect(url_for('login'))
        if user.password_hash == password:

            session['username'] = user.username
            session['role'] = user.role_id
            session['user_id'] = user.user_id
            session['role_name'] = 'admin' if user.is_admin else 'participant'

            
            flash('Login Successfully')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid password')
            return redirect(url_for('login'))
    

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('register.html')
    if request.method == 'POST':
        username=request.form.get('username')
        email = request.form.get('email')
        password_hash = request.form.get('password_hash')
        name = request.form.get('name')
        
        user=User(role_id=2,email=email,password_hash=password_hash,username=username,name=name)
        db.session.add(user)
        db.session.commit()
        flash('User registration successful!Please login now.')
        return redirect(url_for('login'))  



@app.route('/logout')
@auth_required
def logout():

    session.pop('username', None)
    session.pop('role', None)
    session.pop('user_id',None)
    flash('Logged out successfully!')
    return redirect(url_for('login'))

@app.route('/dashboard')
@admin_required
def dashboard():
    subjects = Subject.query.all()
    quizzes = Quizzes.query.all()
    questions=Questions.query.all()
    return render_template('admin_dashboard.html', subjects=subjects, quizzes=quizzes,questions=questions)


@app.route('/add_subject', methods=['POST'])
@admin_required
def add_subject():
    subject_name = request.form.get('subject_name')

    if subject_name:
        new_subject = Subject(subject_name=subject_name)
        db.session.add(new_subject)
        db.session.commit()
        flash('Subject added successfully!', 'success')
    else:
        flash('Subject name cannot be empty.', 'danger')

    return redirect(url_for('dashboard'))
@app.route('/edit_subject/<int:subject_id>', methods=['POST'])
@admin_required
def edit_subject(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    new_name = request.form.get('new_subject_name')
    subject.subject_name = new_name
    db.session.commit()
    flash('Subject updated successfully!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/delete_subject/<int:subject_id>')
@admin_required
def delete_subject(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    db.session.delete(subject)
    db.session.commit()
    flash('Subject deleted successfully!', 'success')
    return redirect(url_for('dashboard'))


@app.route('/add_quiz', methods=['POST'])
@admin_required
def add_quiz():
    subject_id = request.form.get('subject_id')
    chapter_name = request.form.get('chapter_name')
    quiz_title = request.form.get('quiz_title')
    quiz_description = request.form.get('quiz_description')

    if subject_id and chapter_name and quiz_title:
        new_quiz = Quizzes(
            subject_id=int(subject_id),
            chapter_name=chapter_name,
            title=quiz_title,
            description=quiz_description,
            created_by=session['user_id']
        )
        db.session.add(new_quiz)
        db.session.commit()
        flash('Quiz created successfully!', 'success')
    else:
        flash('All fields are required.', 'danger')

    return redirect(url_for('dashboard'))
@app.route('/edit_quiz/<int:quiz_id>', methods=['POST'])
@admin_required
def edit_quiz(quiz_id):
    quiz = Quizzes.query.get_or_404(quiz_id)
    quiz.title = request.form.get('new_quiz_title')
    db.session.commit()
    flash('Quiz updated successfully!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/delete_quiz/<int:quiz_id>')
@admin_required
def delete_quiz(quiz_id):
    quiz = Quizzes.query.get_or_404(quiz_id)
    db.session.delete(quiz)
    db.session.commit()
    flash('Quiz deleted successfully!', 'success')
    return redirect(url_for('dashboard'))




@app.route('/add_question', methods=['POST'])
@admin_required
def add_question():
    quiz_id = request.form.get('quiz_id')

    if not quiz_id:
        flash('Please select a quiz.', 'danger')
        return redirect(url_for('dashboard'))

    try:
        for i in range(1, 11):
            question_text = request.form.get(f'question_text_{i}')
            options = [
                request.form.get(f'option_{i}_1'),
                request.form.get(f'option_{i}_2'),
                request.form.get(f'option_{i}_3'),
                request.form.get(f'option_{i}_4')
            ]
            correct_option = int(request.form.get(f'correct_option_{i}', 0))

            if question_text and all(options) and 1 <= correct_option <= 4:
                new_question = Questions(
                    quiz_id=int(quiz_id),
                    question_text=question_text
                )
                db.session.add(new_question)
                db.session.commit()

                # Add options
                for j in range(4):
                    new_option = Options(
                        question_id=new_question.question_id,
                        option_text=options[j],
                        is_correct=(j + 1 == correct_option)
                    )
                    db.session.add(new_option)

        db.session.commit()
        flash('Questions added successfully!', 'success')
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')

    return redirect(url_for('dashboard'))
@app.route('/edit_question/<int:question_id>', methods=['POST'])
@admin_required
def edit_question(question_id):
    question = Questions.query.get_or_404(question_id)
    question_text = request.form.get('new_question_text')
    question.question_text = question_text
    db.session.commit()
    flash('Question updated successfully!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/delete_question/<int:question_id>')
@admin_required
def delete_question(question_id):
    question = Questions.query.get_or_404(question_id)
    db.session.delete(question)
    db.session.commit()
    flash('Question deleted successfully!', 'success')
    return redirect(url_for('dashboard'))


@app.route('/student_dashboard')
@auth_required
def student_dashboard():
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('login'))

    # Fetch the current user
    user = User.query.get(user_id)
    if not user:
        return redirect(url_for('login'))


    # Query all public quizzes with their subjects
    quizzes = db.session.query(Quizzes, Subject)\
        .join(Subject, Quizzes.subject_id == Subject.subject_id)\
        .filter(Quizzes.is_public == True).all()

    # Fetch all attempts for each quiz for the student
    all_attempts = db.session.query(Attempts.quiz_id, Attempts.score)\
        .filter(Attempts.user_id == user_id)\
        .order_by(Attempts.start_time.desc())\
        .all()

    # Organize attempts by quiz using a dictionary
    all_scores = {}
    for quiz_id, score in all_attempts:
        if quiz_id not in all_scores:
            all_scores[quiz_id] = []
        all_scores[quiz_id].append(score)

    return render_template('student_dashboard.html', quizzes=quizzes, all_scores=all_scores,user=user)
@app.route('/start_quiz/<int:quiz_id>')
@auth_required
def start_quiz(quiz_id):
    quiz = Quizzes.query.get_or_404(quiz_id)
    questions = Questions.query.filter_by(quiz_id=quiz_id).all()
    
    # Get user from session if available
    user = User.query.get(session.get('user_id')) if 'user_id' in session else None
    
    return render_template('quiz_attempt.html', quiz=quiz, questions=questions, user=user)
@app.route('/submit_quiz/<int:quiz_id>', methods=['POST'])
@auth_required
def submit_quiz(quiz_id):
    quiz = Quizzes.query.get_or_404(quiz_id)
    user_id = session.get('user_id')
    if not user_id:
        flash('You need to login to submit the quiz!', 'danger')
        return redirect(url_for('login'))

    attempt = Attempts(user_id=user_id, quiz_id=quiz_id)
    db.session.add(attempt)
    db.session.commit()

    score = 0
    for question in quiz.questions:
        selected_option_id = int(request.form.get(f'question_{question.question_id}', 0))
        if selected_option_id:
            response = Responses(attempt_id=attempt.attempt_id, option_id=selected_option_id)
            db.session.add(response)
            selected_option = Options.query.get(selected_option_id)
            if selected_option and selected_option.is_correct:
                score += 1
    
    attempt.score = score
    db.session.commit()

    flash(f'Quiz submitted! Your score: {score}/{len(quiz.questions)}', 'success')
    return redirect(url_for('student_dashboard'))
@app.route('/admin_search', methods=['GET'])
@admin_required
def admin_search():
    query = request.args.get('query', '').strip()
    
    if not query:
        return render_template('search.html', users=[], subjects=[], quizzes=[], query=query)

    # Search Users
    users = db.session.query(User).join(Role).filter(
        (User.username.ilike(f"%{query}%")) |
        (User.name.ilike(f"%{query}%")) |
        (User.email.ilike(f"%{query}%")) |
        (Role.role_name.ilike(f"%{query}%"))
    ).all()

    # Search Subjects
    subjects = db.session.query(Subject).filter(
        Subject.subject_name.ilike(f"%{query}%")
    ).all()

    # Search Quizzes
    quizzes = db.session.query(Quizzes).join(User).filter(
        (Quizzes.title.ilike(f"%{query}%")) |
        (Quizzes.chapter_name.ilike(f"%{query}%")) |
        (Quizzes.description.ilike(f"%{query}%")) |
        (User.username.ilike(f"%{query}%"))
    ).all()

    return render_template('search.html', users=users, subjects=subjects, quizzes=quizzes, query=query)

@app.route('/admin_summary')
@admin_required
def admin_summary():
    # Quizzes per Subject
    quizzes_per_subject = db.session.query(Subject.subject_name, func.count(Quizzes.quiz_id)).join(Quizzes).group_by(Subject.subject_name).all()
    quizzes_data = {"labels": [row[0] for row in quizzes_per_subject], "data": [row[1] for row in quizzes_per_subject]}
    
    # Quiz Attempts per User
    attempts_per_user = db.session.query(User.username, func.count(Attempts.attempt_id)).join(Attempts).group_by(User.username).all()
    attempts_data = {"labels": [row[0] for row in attempts_per_user], "data": [row[1] for row in attempts_per_user]}

    # Average Scores per Quiz
    avg_scores_per_quiz = db.session.query(Quizzes.title, func.avg(Attempts.score)).join(Attempts).group_by(Quizzes.title).all()
    scores_data = {"labels": [row[0] for row in avg_scores_per_quiz], "data": [row[1] or 0 for row in avg_scores_per_quiz]}

    # Users by Role
    users_by_role = db.session.query(Role.role_name, func.count(User.user_id)).join(User).group_by(Role.role_name).all()
    users_data = {"labels": [row[0] for row in users_by_role], "data": [row[1] for row in users_by_role]}

    return render_template('admin_summary.html', quizzes_data=quizzes_data, attempts_data=attempts_data, scores_data=scores_data, users_data=users_data)
@app.route('/student_summary/<int:user_id>')
@auth_required
def student_summary(user_id):
    # Ensure user exists
    user = User.query.get(user_id)
    if not user:
        return "User not found", 404

    # Attempt History
    attempt_history = db.session.query(
        Quizzes.title, 
        func.count(Attempts.attempt_id)
    ).select_from(Attempts)\
    .join(Quizzes, Attempts.quiz_id == Quizzes.quiz_id)\
    .filter(Attempts.user_id == user_id)\
    .group_by(Quizzes.title)\
    .all()

    attempt_data = {
        "labels": [row[0] for row in attempt_history], 
        "data": [row[1] for row in attempt_history]
    }

    # Score Progress
    score_progress = db.session.query(
        Quizzes.title, 
        Attempts.score
    ).select_from(Attempts)\
    .join(Quizzes, Attempts.quiz_id == Quizzes.quiz_id)\
    .filter(Attempts.user_id == user_id)\
    .order_by(Attempts.start_time)\
    .all()

    score_progress_data = {
        "labels": [row[0] for row in score_progress], 
        "data": [row[1] or 0 for row in score_progress]
    }

    # Category Performance
    category_performance = db.session.query(
        Subject.subject_name, 
        func.avg(Attempts.score)
    ).select_from(Attempts)\
    .join(Quizzes, Attempts.quiz_id == Quizzes.quiz_id)\
    .join(Subject, Quizzes.subject_id == Subject.subject_id)\
    .filter(Attempts.user_id == user_id)\
    .group_by(Subject.subject_name)\
    .all()

    category_data = {
        "labels": [row[0] for row in category_performance], 
        "data": [row[1] or 0 for row in category_performance]
    }

    # Score Comparison
    avg_scores = db.session.query(
        func.avg(Attempts.score)
    ).select_from(Attempts)\
    .join(Quizzes, Attempts.quiz_id == Quizzes.quiz_id)\
    .scalar()

    best_score = db.session.query(
        func.max(Attempts.score)
    ).select_from(Attempts)\
    .join(Quizzes, Attempts.quiz_id == Quizzes.quiz_id)\
    .scalar()

    user_score = db.session.query(
        func.avg(Attempts.score)
    ).filter(Attempts.user_id == user_id)\
    .scalar()

    comparison_data = {
        "labels": ["Your Average Score", "Average Score", "Best Score"],
        "data": [user_score or 0, avg_scores or 0, best_score or 0]
    }

    return render_template('student_summary.html',
                             user=user,
                             attempt_data=attempt_data,
                             score_progress_data=score_progress_data,
                             category_data=category_data,
                             comparison_data=comparison_data)

if __name__ == '__main__':
   app.run(debug=True)