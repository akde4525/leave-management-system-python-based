import streamlit as st
import requests

BASE_URL = "http://127.0.0.1:5000"

# st.title("Leave Management System")


# if "role" not in st.session_state:

#     menu = ["Login", "Register"]
#     choice = st.sidebar.selectbox("Menu", menu)

#     # LOGIN PAGE
#     if choice == "Login":
#         st.subheader("Login")

#         name = st.text_input("Username")
#         password = st.text_input("Password", type="password")

#         if st.button("Login"):
#             if not name or not password:
#                 st.warning("Please enter username and password")
#             else:
#                 res = requests.post(
#                     f"{BASE_URL}/login",
#                     json={"name": name, "password": password}
#                 )

#                 data = res.json()

#                 if res.status_code == 200 and "user_id" in data:
#                     st.success("Login Successful")
#                     st.session_state.user_id = data["user_id"]
#                     st.session_state.role = data["role"]
#                     st.rerun()
                    
#                 else:
#                     st.error(data.get("error", "Login failed"))

#     # REGISTER PAGE
#     elif choice == "Register":
#         st.subheader("Register")

#         name = st.text_input("Username")
#         password = st.text_input("Password", type="password")

#         # Only employee allowed (matches backend rule)
#         role = "employee"
#         st.info("Only employee registration is allowed")

#         if st.button("Register"):
#             if not name or not password:
#                 st.warning("Please fill all fields")
#             else:
#                 res = requests.post(
#                     f"{BASE_URL}/register",
#                     json={"name": name, "password": password, "role": role}
#                 )

#                 data = res.json()

#                 if res.status_code == 200 and "message" in data:
#                     st.success(data["message"])
#                 else:
#                     st.error(data.get("error", "Registration failed"))   

st.set_page_config(page_title="Leave Management System", layout="centered")
 
# Title
st.markdown("<h2 style='text-align:center;color:#4CAF50;'>Leave Management System</h2>", unsafe_allow_html=True)

if "page" not in st.session_state:
    st.session_state.page = "login"

# login page
if st.session_state.page == "login":
 
    st.subheader("🔐 Login")
 
    name = st.text_input("Username")
    password = st.text_input("Password", type="password")
 
    # Two buttons side by side
    col1, col2 = st.columns(2)
 
    # Login Button
    with col1:
        if st.button("Login", use_container_width=True):
 
            if not name or not password:
                st.warning("Please enter username & password")
            else:
                res = requests.post(
                    f"{BASE_URL}/login",
                    json={"name": name, "password": password}
                )
 
                data = res.json()
 
                if "user_id" in data:
                    st.session_state.user_id = data["user_id"]
                    st.session_state.role = data["role"]
 
                    st.session_state.page = "dashboard"
 
                    st.success("Login Successful")
                    st.rerun()
                else:
                    st.error(data.get("error", "Login failed"))
 
    # Register Button
    with col2:
        if st.button("Go to Register", use_container_width=True):
            st.session_state.page = "register"
            st.rerun()
 
# Register Page
elif st.session_state.page == "register":
 
    st.subheader("📝 Register")
 
    name = st.text_input("Username")
    password = st.text_input("Password", type="password")
 
    st.info("Only employee registration is allowed")

    if "msg" in st.session_state:
        st.success(st.session_state["msg"])
        del st.session_state["msg"]
 
    col1, col2 = st.columns(2)
 
    # Register Button
    with col1:
        if st.button("Register", use_container_width=True):
 
            # Validation
            if not name or not password:
                st.warning("Please fill all fields")
 
            elif len(password) < 4:
                st.warning("Password must be at least 4 characters")
 
            else:
                try:
                    res = requests.post(
                        f"{BASE_URL}/register",
                        json={
                            "name": name,
                            "password": password,
                            "role": "employee"   
                        }
                    )
 
                    data = res.json()
 
                    if res.status_code == 200:
                        st.session_state["msg"] = "Registration successful! Awaiting approval."
                        st.rerun()
 
                    else:
                        st.error(data.get("error", "Registration failed"))
 
                except Exception as e:
                    st.error("Server not reachable. Check backend.")
 
    # Back to Login Button
    with col2:
        if st.button("⬅ Back to Login", use_container_width=True):
            st.session_state.page = "login"
            st.rerun()
 
# Dashboard Page
elif st.session_state.page == "dashboard":
 
    role = st.session_state.role
 
    # Top buttons
    col1, col2, col3 = st.columns([6, 2, 2])
 
    with col2:
        if st.button("⬅ Back"):
            st.session_state.page = "login"
            st.rerun()
 
    with col3:
        if st.button("Logout"):
            st.session_state.clear()
            st.rerun()
 
    # Employee Dashboard
    if role == "employee":
 
        st.markdown("👨‍💼 Employee Dashboard")
 
        st.success(f"Welcome, User ID: {st.session_state.user_id}")
 
        st.markdown("---")
 
        # leave balance
        st.subheader("📊 Leave Balance")
 
        res = requests.get(f"{BASE_URL}/my_balance/{st.session_state.user_id}")
        data = res.json()
 
        if isinstance(data, dict):
 
            col1, col2, col3 = st.columns(3)
 
            col1.metric("Casual", data.get("casual_leave", 0))
            col2.metric("Sick", data.get("sick_leave", 0))
            col3.metric("Earned", data.get("earned_leave", 0))
 
        else:
            st.error("Unable to fetch balance")
 
        st.markdown("---")
 
        # apply for leave
        st.subheader("📌 Apply Leave")
 
        col1, col2 = st.columns(2)
 
        with col1:
            leave_type = st.selectbox("Leave Type", ["casual", "sick", "earned"])
 
        with col2:
            reason = st.text_input("Reason")
 
        col3, col4 = st.columns(2)
 
        with col3:
            start_date = st.date_input("Start Date")
 
        with col4:
            end_date = st.date_input("End Date")
 
        if st.button("Submit Request"):
 
            if not reason:
                st.warning("Please enter reason")
            else:
                res = requests.post(
                    f"{BASE_URL}/apply_leave",
                    json={
                        "employee_id": st.session_state.user_id,
                        "leave_type": leave_type,
                        "start_date": str(start_date),
                        "end_date": str(end_date),
                        "reason": reason
                    }
                )
 
                data = res.json()
 
                if "message" in data:
                    st.success("Leave Applied Successfully")
                else:
                    st.error(data.get("error", "Failed"))
 
        st.markdown("---")
 
        # leave history
        st.subheader("📄 My Leave History")
 
        res = requests.get(
            f"{BASE_URL}/my_leaves/{st.session_state.user_id}"
        )
 
        leaves = res.json()
 
        if isinstance(leaves, list) and leaves:
 
            import pandas as pd
            df = pd.DataFrame(leaves)
 
            df.rename(columns={
                "leave_id": "Leave ID",
                "start_date": "Start Date",
                "end_date": "End Date",
                "reason": "Reason",
                "leave_type": "Leave Type",
                "status": "Final Status",
                "manager_status": "Manager Status",
                "manager_comment": "Manager Comment",
                "hr_status": "HR Status",
                "hr_comment": "HR Comment"
            }, inplace=True)

            def highlight_status(val):
                if val == "approved":
                    return "background-color: green; color: black"
                elif val == "rejected":
                    return "background-color: red; color: black"
                elif val == "pending":
                    return "background-color: yellow; color: black"
                return ""
            
            styled_df = df.style.map(highlight_status, subset=["Final Status", "Manager Status", "HR Status"])
 
            st.dataframe(styled_df, use_container_width=True)
 
        else:
            st.info("No leave records found")
 
    elif role == "manager":
            st.markdown("👨‍💼 Manager Dashboard")
 
            st.success(f"Welcome Manager (ID: {st.session_state.user_id})")
        
            if "msg" in st.session_state:
                st.success(st.session_state["msg"])
                del st.session_state["msg"]
        
            st.markdown("---")
        
            st.subheader("📌 Pending Leave Requests")
        
            # get pending leaves for this manager
            res = requests.get(
                f"{BASE_URL}/manager_leaves/{st.session_state.user_id}"
            )
        
            leaves = res.json()
        
            if isinstance(leaves, list) and leaves:
        
                for leave in leaves:
        
                    leave_id = leave.get("leave_id")
        
                    with st.expander(f"Leave ID: {leave_id}"):
        
                        st.write(f"👤 Employee ID: {leave.get('employee_id')}")
                        st.write(f"📅 From: {leave.get('start_date')} → {leave.get('end_date')}")
                        st.write(f"📌 Type: {leave.get('leave_type')}")
                        st.write(f"📝 Reason: {leave.get('reason')}")
        
                        st.markdown("---")
        
                        # Comment
                        comment = st.text_area(
                            f"Comment for Leave {leave_id}",
                            key=f"comment_{leave_id}"
                        )
        
                        col1, col2 = st.columns(2)
        
                        # approve
                        with col1:
                            if st.button(
                                "Approve",
                                key=f"approve_{leave_id}",
                                use_container_width=True
                            ):
                                res = requests.post(
                                    f"{BASE_URL}/manager_action",   
                                    json={
                                        "leave_id": leave_id,
                                        "action": "approve",        
                                        "comment": comment
                                    }
                                )
        
                                data = res.json()
        
                                if res.status_code == 200:
                                    st.session_state["msg"] = data.get("message", "Approved")
                                else:
                                    st.session_state["msg"] = data.get("error", "Failed")
        
                                st.rerun()
        
                        # reject
                        with col2:
                            if st.button(
                                "Reject",
                                key=f"reject_{leave_id}",
                                use_container_width=True
                            ):
                                res = requests.post(
                                    f"{BASE_URL}/manager_action",  
                                    json={
                                        "leave_id": leave_id,
                                        "action": "reject",       
                                        "comment": comment
                                    }
                                )
        
                                data = res.json()
        
                                if res.status_code == 200:
                                    st.session_state["msg"] = data.get("message", "Rejected")
                                else:
                                    st.session_state["msg"] = data.get("error", "Failed")
        
                                st.rerun()
        
            else:
                st.info("No pending leave requests")
 
    elif role == "hr":
        st.header("👩‍💼 HR Dashboard")
    
        if "msg" in st.session_state:
            st.success(st.session_state["msg"])
            del st.session_state["msg"]
    
        st.markdown("---")
    
        # pending employee approvals
    
        st.subheader("👤 Pending Employee Approvals")
    
        users_res = requests.get(f"{BASE_URL}/pending_approvals")
        users = users_res.json()
    
        managers_res = requests.get(f"{BASE_URL}/managers")
        managers = managers_res.json()
    
        hrs_res = requests.get(f"{BASE_URL}/hrs")
        hrs = hrs_res.json()
    
        manager_options = {m["name"]: m["id"] for m in managers}
        hr_options = {h["name"]: h["id"] for h in hrs}
    
        if isinstance(users, list) and users:
    
            for user in users:
    
                user_id = user["id"]
    
                with st.container():
    
                    st.markdown(
                        f"""
                        <div style="background:#262730;padding:15px;border-radius:10px;margin-bottom:10px;">
                            <h4>👤 {user['name']}</h4>
                            <p>🆔 ID: {user_id}</p>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
    
                    # Assign Manager
                    selected_manager = st.selectbox(
                        "Assign Manager",
                        options=list(manager_options.keys()),
                        key=f"manager_{user_id}"
                    )
    
                    # Assign HR
                    selected_hr = st.selectbox(
                        "Assign HR",
                        options=list(hr_options.keys()),
                        key=f"hr_{user_id}"
                    )
                    col1, col2 = st.columns(2)
                    with col1:
    
                        if st.button("✅ Approve User", key=f"approve_user_{user_id}"):
        
                            res = requests.post(
                                f"{BASE_URL}/approve_user",
                                json={
                                    "user_id": user_id,
                                    "manager_id": manager_options[selected_manager],
                                    "hr_id": hr_options[selected_hr]
                                }
                            )
        
                            data = res.json()
        
                            if res.status_code == 200:
                                st.session_state["msg"] = "User Approved Successfully ✅"
                                st.toast("User Approved 🎉")
                            else:
                                st.session_state["msg"] = data.get("error", "Failed")
        
                            st.rerun()

                    with col2:
                        if st.button("❌ Reject User", key=f"reject_user_{user_id}"):
                            res = requests.post(f"{BASE_URL}/reject_user", json={"user_id": user_id})
                            data = res.json()
                            if res.status_code == 200:
                                st.session_state["msg"] = "User Rejected Successfully ❌"
                                st.toast("User Rejected ❌")
                                
                            else:
                                st.session_state["msg"] = data.get("error", "Failed")
                            st.rerun()  
    
                    st.markdown("---")
    
        else:
            st.info("No pending employee approvals")
    
        # leave approvals
    
        st.subheader("📋 Leaves Pending for HR Approval")
    
        res = requests.get(
            f"{BASE_URL}/hr_leaves/{st.session_state.user_id}"
        )
    
        leaves = res.json()
    
        if isinstance(leaves, list) and leaves:
    
            for leave in leaves:
    
                leave_id = leave.get("leave_id")
    
                with st.expander(f"🆔 Leave ID: {leave_id}"):
    
                    st.write(f"👤 Employee ID: {leave.get('employee_id')}")
                    st.write(f"📅 {leave.get('start_date')} → {leave.get('end_date')}")
                    st.write(f"📝 Reason: {leave.get('reason')}")
                    st.write(f"💬 Manager Comment: {leave.get('manager_comment')}")
    
                    st.markdown("---")
    
                    comment = st.text_area(
                        "💬 HR Comment",
                        key=f"hr_comment_{leave_id}"
                    )
    
                    col1, col2 = st.columns(2)
    
                    # approve
                    with col1:
                        if st.button("✅ Approve", key=f"hr_approve_{leave_id}"):
    
                            res = requests.post(
                                f"{BASE_URL}/hr_action",
                                json={
                                    "leave_id": leave_id,
                                    "action": "approve",
                                    "comment": comment
                                }
                            )
    
                            data = res.json()
    
                            if res.status_code == 200:
                                st.session_state["msg"] = "Leave Approved by HR ✅"
                                st.toast("Approved 🎉")
                            else:
                                st.session_state["msg"] = data.get("error", "Failed")
    
                            st.rerun()
    
                    # reject
                    with col2:
                        if st.button("❌ Reject", key=f"hr_reject_{leave_id}"):
    
                            res = requests.post(
                                f"{BASE_URL}/hr_action",
                                json={
                                    "leave_id": leave_id,
                                    "action": "reject",
                                    "comment": comment
                                }
                            )
    
                            data = res.json()
    
                            if res.status_code == 200:
                                st.session_state["msg"] = "Leave Rejected by HR ❌"
                                st.toast("Rejected ❌")
                            else:
                                st.session_state["msg"] = data.get("error", "Failed")
    
                            st.rerun()
    
        else:
            st.info("🎉 No pending HR leaves")







# else:
#     if st.session_state.role == "employee":

#         # Employee Dashboard
#         st.header("Employee Dashboard")

#         # apply for leave
#         st.subheader("Apply for Leave")
#         start = st.date_input("Start Date")
#         end = st.date_input("End Date")
#         leave_type = st.selectbox("Leave Type", ["casual", "sick", "earned"])
#         reason = st.text_area("Reason")

#         if st.button("Apply"):
#             res = requests.post(f"{BASE_URL}/apply_leave", json={
#                 "employee_id": st.session_state.user_id,
#                 "start_date": str(start),
#                 "end_date": str(end),
#                 "leave_type": leave_type,
#                 "reason": reason
#             })
#             if res.status_code == 200:
#                 st.success(res.json().get("message"))
#             else: 
#                 st.error(res.json().get("error", "Failed to apply for leave"))

#         # view balance
#         st.subheader("Leave Balance")
#         if st.button("Check Balance"):
#             res = requests.get(f"{BASE_URL}/my_balance/{st.session_state.user_id}")    
#             st.json(res.json())

#     elif st.session_state.role == "manager":        
#         # Manager Dashboard
#         st.header("Manager Dashboard")

#         res = requests.get(f"{BASE_URL}/manager_leaves/{st.session_state.user_id}")
#         leaves = res.json()

#         for leave in leaves:
#             st.write(leave)

#             comment = st.text_input(f"Comment for Leave {leave['leave_id']}", key = f"comment_{leave['leave_id']}")

#             col1, col2 = st.columns(2)
#             with col1:
#                 if st.button(f"Approve {leave['leave_id']}", key=f"approve_{leave['leave_id']}"):
#                     res = requests.post(f"{BASE_URL}/manager_action", json={
#                         "leave_id": leave["leave_id"],
#                         "action": "approve",
#                         "comment": comment
#                     })       
#                     st.success(res.json().get("message"))
#             with col2:
#                 if st.button(f"Reject {leave['leave_id']}", key=f"reject_{leave['leave_id']}"):
#                     res = requests.post(f"{BASE_URL}/manager_action", json={
#                         "leave_id": leave["leave_id"],
#                         "action": "reject",
#                         "comment": comment
#                     })       
#                     st.success(res.json().get("message"))

#     elif st.session_state.role == "hr":            
#         # HR Dashboard
#         st.header("HR Dashboard")

#         # Show Managers and HRs
#         st.subheader("Managers List")
#         res = requests.get(f"{BASE_URL}/managers")
#         managers = res.json()
#         for m in managers:
#           st.write(f"ID: {m['id']} | Name: {m['name']}")

#         st.subheader("HR List")
#         res = requests.get(f"{BASE_URL}/hrs")
#         hrs = res.json()
#         for hr in hrs:
#           st.write(f"ID: {hr['id']} | Name: {hr['name']}")

#         # Approve Users
#         st.subheader("Pending Users")
#         res = requests.get(f"{BASE_URL}/pending_approvals")
#         users = res.json()

#         for user in users:
#             st.write(user)

#             manager_id = st.number_input("Manager ID", key=f"m{user['id']}")
#             hr_id = st.number_input("HR ID", key=f"h{user['id']}")

#             if st.button(f"Approve User {user['id']}"):
#                 requests.post(f"{BASE_URL}/approve_user", json={
#                     "user_id": user["id"],
#                     "manager_id": manager_id,
#                     "hr_id": hr_id
#                 })
#                 st.success("User Approved")

#         # HR Leave Approval            
#         st.subheader("Leave Requests")
#         res = requests.get(f"{BASE_URL}/hr_leaves/{st.session_state.user_id}")
#         leaves = res.json()

#         for leave in leaves:
#             st.write(leave)

#             comment = st.text_input(f"HR Comment for Leave {leave['leave_id']}", key=f"hr_comment_{leave['leave_id']}")
#             col1, col2 = st.columns(2)
#             with col1:
#                 if st.button(f"Approve Leave {leave['leave_id']}", key=f"hr_approve_{leave['leave_id']}"):
#                     res = requests.post(f"{BASE_URL}/hr_action", json={
#                         "leave_id": leave["leave_id"],
#                         "action": "approve",
#                         "comment": comment
#                     })       
#                     st.success(res.json().get("message"))
#             with col2:
#                 if st.button(f"Reject Leave {leave['leave_id']}", key=f"hr_reject_{leave['leave_id']}"):
#                     res = requests.post(f"{BASE_URL}/hr_action", json={
#                         "leave_id": leave["leave_id"],
#                         "action": "reject",
#                         "comment": comment
#                     })       
#                     st.success(res.json().get("message"))        