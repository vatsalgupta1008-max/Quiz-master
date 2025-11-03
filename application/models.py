from sqlalchemy import ForeignKey, func
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# User Model
class User(db.Model):
    __tablename__ = 'users'
    user_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=True)
    role_id = db.Column(db.Integer, ForeignKey('roles.role_id'), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(260), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    is_admin = db.Column(db.Boolean, nullable=False, default=False)

    # Relationships
    role = db.relationship('Role', back_populates='users')
    quizzes = db.relationship('Quizzes', back_populates='user')
    attempts = db.relationship('Attempts', back_populates='user')

# Role Model
class Role(db.Model):
    __tablename__ = 'roles'
    role_id = db.Column(db.Integer, primary_key=True)
    role_name = db.Column(db.String(25), nullable=False)

    # Relationships
    users = db.relationship('User', back_populates='role')

# Subject Model
class Subject(db.Model):
    __tablename__ = 'subjects'
    subject_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    subject_name = db.Column(db.String(100), nullable=False, unique=True)

    # Relationships
    quizzes = db.relationship('Quizzes', back_populates='subject')

# Quiz Model
class Quizzes(db.Model):
    __tablename__ = 'quizzes'
    quiz_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    chapter_name = db.Column(db.String(100), nullable=False) 
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    created_by = db.Column(db.Integer, ForeignKey('users.user_id'), nullable=False)
    subject_id = db.Column(db.Integer, ForeignKey('subjects.subject_id'), nullable=False)
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    is_public = db.Column(db.Boolean, nullable=False, default=True)

    # Relationships
    user = db.relationship('User', back_populates='quizzes')
    subject = db.relationship('Subject', back_populates='quizzes')
    questions = db.relationship('Questions', back_populates='quiz', cascade="all, delete-orphan")
    attempts = db.relationship('Attempts', back_populates='quiz')

# Questions Model
class Questions(db.Model):
    __tablename__ = 'questions'
    question_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    quiz_id = db.Column(db.Integer, ForeignKey('quizzes.quiz_id'), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    
    # Relationships
    quiz = db.relationship('Quizzes', back_populates='questions')
    options = db.relationship('Options', back_populates='question', cascade="all, delete-orphan")

# Options Model (Instead of 'Answers')
class Options(db.Model):
    __tablename__ = 'options'
    option_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    question_id = db.Column(db.Integer, ForeignKey('questions.question_id'), nullable=False)
    option_text = db.Column(db.Text, nullable=False)
    is_correct = db.Column(db.Boolean, nullable=False, default=False)

    # Relationships
    question = db.relationship('Questions', back_populates='options')
    responses = db.relationship('Responses', back_populates='option')

# Attempt Model
class Attempts(db.Model):
    __tablename__ = 'attempts'
    attempt_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    quiz_id = db.Column(db.Integer, ForeignKey('quizzes.quiz_id'), nullable=False)
    user_id = db.Column(db.Integer, ForeignKey('users.user_id'), nullable=False)
    start_time = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    end_time = db.Column(db.TIMESTAMP, nullable=True)
    score = db.Column(db.Integer, nullable=True)

    # Relationships
    user = db.relationship('User', back_populates='attempts')
    quiz = db.relationship('Quizzes', back_populates='attempts')
    responses = db.relationship('Responses', back_populates='attempt', cascade="all, delete-orphan")

# Responses Model
class Responses(db.Model):
    __tablename__ = 'responses'
    response_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    attempt_id = db.Column(db.Integer, ForeignKey('attempts.attempt_id'), nullable=False)
    option_id = db.Column(db.Integer, ForeignKey('options.option_id', ondelete='SET NULL'), nullable=False)
    selected_option_id = db.Column(db.Integer, nullable=True)

    # Relationships
    attempt = db.relationship('Attempts', back_populates='responses')
    option = db.relationship('Options', back_populates='responses')
