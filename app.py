from flask import Flask, request, jsonify
from extensions import db
from datetime import datetime

app = Flask(__name__)
app.config.from_pyfile('config.py')


db.init_app(app)

from models import *
# create database
with app.app_context():
    db.create_all()
    print("Database created successfully!")

    if not User.query.first():

        hr = User(name="HR", password="hr123", role="hr", is_approved=True)

        manager1 = User(name="Manager1", password="manager123", role="manager", is_approved=True)
        manager2 = User(name="Manager2", password="manager456", role="manager", is_approved=True)

        db.session.add_all([hr, manager1, manager2])
        db.session.commit()
        print("Default users created successfully!")

@app.route("/")
def home(): 
    return "Welcome to the Leave Management System API!"        

# Employee Registration
@app.route("/register", methods=["POST"])
def register():
    try:
        data = request.get_json()
        
        name = data.get("name")
        password = data.get("password")
        role = data.get("role")

        #only allow employee registration
        if role != "employee":
            return jsonify({"error": "Only employee registration is allowed."}), 400

        existing_user = User.query.filter_by(name=name).first()
        if existing_user:
          return jsonify({"error": "User already exists."}), 400

        new_user = User(name=name, password=password, role=role, is_approved=False)
        db.session.add(new_user)
        db.session.commit()

        return jsonify({"message": "Registration successful. Please wait for HR approval."})   

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500  
    
# Login 
@app.route("/login", methods=["POST"])
def login():
    try:
        data = request.get_json()

        name = data.get("name")
        password = data.get("password")

        user = User.query.filter_by(name=name, password=password).first()

        if not user:
            return jsonify({"error": "Invalid Credentials."}), 401
        if not user.is_approved:
            return jsonify({"error": "Please wait for HR approval."}), 401

        return jsonify({"message": "Login successful.", "user_id": user.id, "name": user.name, "role": user.role}),200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Get pending employee registrations for HR approval      
@app.route("/pending_approvals", methods=["GET"])
def get_pending_approvals():
    try:
        pending_users = User.query.filter_by(is_approved=False, role="employee").all()
        result = []
        for user in pending_users:
            result.append({"id": user.id, "name": user.name})
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    
# Get All managers
@app.route("/managers", methods=["GET"])
def get_managers():
    try:
        managers = User.query.filter_by(role="manager").all()
        result = []
        for m in managers:
            result.append({"id": m.id, "name": m.name})
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Get All HRs
@app.route("/hrs", methods=["GET"])
def get_hrs():
    try:
        hrs = User.query.filter_by(role="hr").all()
        result = []
        for hr in hrs:
            result.append({"id": hr.id, "name": hr.name})
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500            

# Approve employee registration by HR
@app.route("/approve_user", methods=["POST"])
def approve_user():
    try:
        data = request.get_json()

        user_id = data.get("user_id")
        manager_id = data.get("manager_id")
        hr_id = data.get("hr_id")

        user = User.query.get(user_id)

        if not user:
            return jsonify({"error": "User not found."}), 404
        user.manager_id = manager_id
        user.hr_id = hr_id
        user.is_approved = True


        new_balance = LeaveBalance(employee_id=user_id)
        db.session.add(new_balance)
        db.session.commit()

        return jsonify({"message": "User approved successfully."})
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
    
# Reject employee registration by HR
@app.route("/reject_user", methods=["POST"])
def reject_user():
    try:
        data = request.get_json()
        user_id = data.get("user_id")

        user = User.query.get(user_id)
        if not user:
            return jsonify({"error": "User not found."}), 404
        user.is_approved = False
        db.session.delete(user)
        db.session.commit()

        return jsonify({"message": "User rejected successfully."})
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
    
        
# Apply Leave
@app.route("/apply_leave", methods=["POST"])
def apply_leave():
    try:
        data = request.json

        employee_id = data["employee_id"]

        start_date = datetime.strptime(data["start_date"], "%Y-%m-%d").date()
        end_date = datetime.strptime(data["end_date"], "%Y-%m-%d").date()

        if start_date > end_date:
            return jsonify({"error": "Start date cannot be after end date"}), 400

        existing_leave = Leave.query.filter(
            Leave.employee_id == employee_id,
            Leave.start_date <= end_date,
            Leave.end_date >= start_date,
            Leave.status.in_(["pending_manager", "pending_hr", "approved"])
        ).first()

        if existing_leave:
            return jsonify({
                "error": "Leave overlaps with existing or pending leave"
            }), 400

        leave = Leave(
            employee_id=employee_id,
            start_date=start_date,
            end_date=end_date,
            leave_type=data["leave_type"],
            reason=data["reason"],
            status="pending_manager"
        )

        db.session.add(leave)
        db.session.commit()

        return jsonify({"message": "Leave applied successfully"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
    
# Manager View Leaves  
@app.route("/manager_leaves/<int:manager_id>", methods=["GET"])
def manager_leaves(manager_id):
    try:
        # Get all employees under this manager
        employees = User.query.filter_by(manager_id=manager_id).all()
        employee_ids = [emp.id for emp in employees]

        # Get all leave requests for these employees
        leaves = Leave.query.filter(Leave.employee_id.in_(employee_ids), Leave.status == "pending_manager").all()

        result = []
        for leave in leaves:
            result.append({
                "leave_id": leave.id,
                "employee_id": leave.employee_id,
                "start_date": leave.start_date,
                "end_date": leave.end_date,
                "leave_type": leave.leave_type,
                "reason": leave.reason
            })  
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Manager Approve/Reject Leave
@app.route("/manager_action", methods=["POST"])
def manager_action():
    try:
        data = request.get_json()

        leave_id = data.get("leave_id")
        action = data.get("action")
        comment = data.get("comment")

        leave = Leave.query.get(leave_id)        
        if not leave:
            return jsonify({"error": "Leave request not found."}), 404
        
        if action == "approve":
            leave.manager_status = "approved"
            leave.status = "pending_hr"
        elif action == "reject":
            leave.manager_status = "rejected"
            leave.status = "rejected"
        leave.manager_comment = comment
        db.session.commit()

        return jsonify({"message": f"Leave request {action}d by manager."})    
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
    
# HR View Leaves
@app.route("/hr_leaves/<int:hr_id>", methods=["GET"])    
def hr_leaves(hr_id):
    try:
        leaves = Leave.query.filter_by(status="pending_hr").all()

        result = []
        for leave in leaves:
            result.append({
                "leave_id": leave.id,
                "employee_id": leave.employee_id,
                "start_date": leave.start_date,
                "end_date": leave.end_date,
                "reason": leave.reason,
                "manager_comment": leave.manager_comment
            })  
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# HR Final Decision and Update Leave Balance
@app.route("/hr_action", methods=["POST"])
def hr_action():
    try:
        data = request.get_json()

        leave_id = data.get("leave_id")
        action = data.get("action")
        comment = data.get("comment")

        if not leave_id or not action:
            return jsonify({"Error": "Missing required fields."}), 400
        
        leave = Leave.query.get(leave_id)
        if not leave:
            return jsonify({"Error": "Leave request not found."}), 404

        if action == "approve":    
            # calculate total leave days
            start = datetime.strptime(leave.start_date, "%Y-%m-%d")
            end = datetime.strptime(leave.end_date, "%Y-%m-%d")
            total_days = (end - start).days + 1

            # Get leave balance
            balance = LeaveBalance.query.filter_by(employee_id=leave.employee_id).first()
            if not balance:
                return jsonify({"Error": "Leave balance not found for employee."}), 404
            # Check if enough leave balance is available
            if leave.leave_type == "casual":
                if balance.casual_leave < total_days:
                    return jsonify({"Error": "Insufficient casual leave balance."}), 400
                balance.casual_leave -= total_days
            elif leave.leave_type == "sick":
                if balance.sick_leave < total_days:
                    return jsonify({"Error": "Insufficient sick leave balance."}), 400
                balance.sick_leave -= total_days
            elif leave.leave_type == "earned":
                if balance.earned_leave < total_days:
                    return jsonify({"Error": "Insufficient earned leave balance."}), 400
                balance.earned_leave -= total_days
            else:
                return jsonify({"Error": "Invalid leave type."}), 400

           # Update leave status
            leave.hr_status = "approved"
            leave.status = "approved"
        elif action == "reject":
            leave.hr_status = "rejected"
            leave.status = "rejected"
        else:
            return jsonify({"Error": "Invalid action."}), 400
        leave.hr_comment = comment
        db.session.commit()

        return jsonify({"message": f"Leave request {action}d by HR."})
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
    
# Check leave status(Employee)
@app.route("/my_leaves/<int:employee_id>", methods=["GET"])
def my_leaves(employee_id):
    try:
        leaves = Leave.query.filter_by(employee_id=employee_id).all()
        result = []
        for leave in leaves:
            result.append({
                "leave_id": leave.id,
                "start_date": leave.start_date,
                "end_date": leave.end_date,
                "reason": leave.reason,
                "leave_type": leave.leave_type,
                "status": leave.status,
                "manager_status": leave.manager_status,
                "manager_comment": leave.manager_comment,
                "hr_status": leave.hr_status,
                "hr_comment": leave.hr_comment
            })    
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500    
    
# balance leave
@app.route("/my_balance/<int:employee_id>", methods=["GET"])
def my_balance(employee_id):
    try:
        balance = LeaveBalance.query.filter_by(employee_id=employee_id).first()
        if not balance:
            return jsonify({"Error": "Leave balance not found for employee."}), 404
        result = {
            "casual_leave": balance.casual_leave,
            "sick_leave": balance.sick_leave,
            "earned_leave": balance.earned_leave
        }
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500    
      

if __name__ == "__main__":
    app.run(debug=True)        