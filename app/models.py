from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
import uuid
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    school = db.Column(db.String(20))
    year = db.Column(db.String(10))
    division = db.Column(db.String(50))
    specialization = db.Column(db.String(100), default="N/A")
    is_enabled = db.Column(db.Boolean, default=True)

class Grievance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(db.String(50), unique=True, default=lambda: str(uuid.uuid4())[:8])
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    category = db.Column(db.String(100))
    concern_to = db.Column(db.String(50))
    description = db.Column(db.Text)
    status = db.Column(db.String(50), default="Submitted")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


    student = db.relationship('User', backref='grievances')
    responses = db.relationship('Response', backref='grievance', lazy=True)

class Response(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    grievance_id = db.Column(db.Integer, db.ForeignKey('grievance.id'))
    responder_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    message = db.Column(db.Text)
    action_taken = db.Column(db.String(100))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)