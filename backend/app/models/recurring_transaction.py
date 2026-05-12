from app import db
from datetime import date, datetime


class RecurringTransaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(80), nullable=False)
    type = db.Column(db.String(20), nullable=False)
    frequency = db.Column(db.String(20), default="monthly", nullable=False)
    next_date = db.Column(db.Date, default=date.today, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "amount": self.amount,
            "category": self.category,
            "type": self.type,
            "frequency": self.frequency,
            "next_date": self.next_date.isoformat(),
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat(),
        }
