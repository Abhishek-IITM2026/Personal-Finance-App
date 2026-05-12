from app import db
from datetime import date, datetime


class Goal(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    target_amount = db.Column(db.Float, nullable=False)
    current_amount = db.Column(db.Float, default=0, nullable=False)
    target_date = db.Column(db.Date, default=date.today, nullable=False)
    priority = db.Column(db.String(20), default="medium", nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    def to_dict(self):
        progress = (self.current_amount / self.target_amount) * 100 if self.target_amount else 0

        return {
            "id": self.id,
            "name": self.name,
            "target_amount": self.target_amount,
            "current_amount": self.current_amount,
            "target_date": self.target_date.isoformat(),
            "priority": self.priority,
            "progress": round(min(progress, 100), 1),
            "created_at": self.created_at.isoformat(),
        }
