from extensions import db

# Users table
class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    password = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False)  

    manager_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    hr_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    is_approved = db.Column(db.Boolean, default=False)

# Leave Request Table
class Leave(db.Model):
    __tablename__ = 'leaves'

    id = db.Column(db.Integer, primary_key=True)

    employee_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    start_date = db.Column(db.String(20))
    end_date = db.Column(db.String(20))
    leave_type = db.Column(db.String(50))
    reason = db.Column(db.String(200))

    status = db.Column(db.String(50), default="pending_manager")
    manager_status = db.Column(db.String(50), default="pending")
    manager_comment = db.Column(db.String(200))
    hr_status = db.Column(db.String(50), default="pending")
    hr_comment = db.Column(db.String(200))

# Leave Balance Table
class LeaveBalance(db.Model):
    __tablename__ = 'leave_balance'

    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('users.id'))

    casual_leave = db.Column(db.Integer, default=12)
    sick_leave = db.Column(db.Integer, default=10)
    earned_leave = db.Column(db.Integer, default=15)