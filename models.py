from app import db
from datetime import datetime

class DivinationSession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.Text, nullable=False)
    hexagram_number = db.Column(db.Integer, nullable=False)
    moving_lines = db.Column(db.String(6))  # Store as string like "101000"
    related_hexagram_number = db.Column(db.Integer)
    interpretation = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    session_id = db.Column(db.String(100))  # For browser session tracking
    
    def __repr__(self):
        return f'<DivinationSession {self.id}: {self.question[:50]}...>'
