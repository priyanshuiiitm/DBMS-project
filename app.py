import streamlit as st
import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt


def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="PRi090605@",  
        database="mydb"
    )



def register_user(role, name, email, password, age=None, gender=None, instructor_id=None):
    db = connect_db()
    cursor = db.cursor()
    if role == "User":
        query = """INSERT INTO user (Instructor_id, Name, Age, Gender, Email, Password)
                   VALUES (%s,%s,%s,%s,%s,%s)"""
        cursor.execute(query, (instructor_id, name, age, gender, email, password))
    else:
        query = """INSERT INTO instructor (Name, Age, Gender, Email, Password)
                   VALUES (%s,%s,%s,%s,%s)"""
        cursor.execute(query, (name, age, gender, email, password))
    db.commit()
    db.close()



def login_user(role, email, password):
    db = connect_db()
    cursor = db.cursor(dictionary=True)
    table = "user" if role == "User" else "instructor"
    cursor.execute(f"SELECT * FROM {table} WHERE Email=%s AND Password=%s", (email, password))
    result = cursor.fetchone()
    db.close()

    
    if result:
        result = {k.lower(): v for k, v in result.items()}
    return result



def instructor_dashboard(instructor_id):
    st.header("🏋️ Instructor Dashboard")

    nav = st.sidebar.radio("📊 Dashboard Sections", 
                           ["View Users", "Add Workout", "Logout"])

    db = connect_db()

    if nav == "View Users":
        query = """SELECT u.user_id, u.name, u.email, COUNT(w.workout_id) AS total_workouts
                   FROM user u LEFT JOIN workout w ON u.user_id = w.user_id
                   WHERE u.instructor_id = %s
                   GROUP BY u.user_id"""
        users = pd.read_sql(query, db, params=(instructor_id,))
        st.subheader("👨‍🏫 Your Users")
        if users.empty:
            st.info("No users assigned to you yet.")
        else:
            st.dataframe(users)

    elif nav == "Add Workout":
        query = """SELECT user_id, name FROM user WHERE instructor_id = %s"""
        users = pd.read_sql(query, db, params=(instructor_id,))
        if users.empty:
            st.warning("No users assigned to you yet.")
        else:
            with st.form("AddWorkoutForm"):
                user_id = st.selectbox("Select User", users['user_id'])
                duration = st.number_input("Duration (minutes)", 0)
                calories = st.number_input("Calories Burned", 0)
                wtype = st.text_input("Workout Type")
                submitted = st.form_submit_button("Add Workout")
                if submitted:
                    cur = db.cursor()
                    cur.execute("""INSERT INTO workout (User_id, Workout_date, Duration_minutes, Calories_burned, Workout_type)
                                   VALUES (%s, CURDATE(), %s, %s, %s)""",
                                   (user_id, duration, calories, wtype))
                    db.commit()
                    st.success("Workout added successfully ✅")

    elif nav == "Logout":
        st.session_state.logged_in = False
        st.session_state.user_info = None
        st.session_state.role = None
        st.success("👋 Logged out successfully! Please log in again.")

    db.close()



def user_dashboard(user_id):
    st.header("💪 User Dashboard")

    nav = st.sidebar.radio("📊 Dashboard Sections", 
                           ["View Progress", "View Nutrition", "Logout"])

    db = connect_db()

    if nav == "View Progress":
        progress_df = pd.read_sql("""
            SELECT g.goal_type, g.target_weight, p.current_weight, 
                   p.progress_percent, p.remarks
            FROM goal g 
            JOIN progress p ON g.progress_id = p.progress_id
            WHERE g.user_id = %s
        """, db, params=(user_id,))
        st.subheader("📈 Your Progress Overview")
        if progress_df.empty:
            st.warning("No progress data found.")
        else:
            st.dataframe(progress_df)
            try:
                st.bar_chart(progress_df.set_index("goal_type")[["progress_percent"]])
            except:
                pass

    elif nav == "View Nutrition":
        nutrition_df = pd.read_sql("""
            SELECT nr.date, nr.adjusted_calories, nr.protein_required, 
                   nr.carbs_required, nr.fats_required
            FROM nutritional_requirement nr
            WHERE nr.user_id = %s 
            ORDER BY nr.date DESC LIMIT 1
        """, db, params=(user_id,))
        st.subheader("🍎 Your Current Nutrition Plan")
        if nutrition_df.empty:
            st.warning("No nutrition data available yet.")
        else:
            st.dataframe(nutrition_df)
            labels = ['Protein', 'Carbs', 'Fats']
            values = [nutrition_df['protein_required'][0], 
                      nutrition_df['carbs_required'][0], 
                      nutrition_df['fats_required'][0]]
            fig, ax = plt.subplots()
            ax.pie(values, labels=labels, autopct='%1.1f%%')
            st.pyplot(fig)

    elif nav == "Logout":
        st.session_state.logged_in = False
        st.session_state.user_info = None
        st.session_state.role = None
        st.success("👋 Logged out successfully! Please log in again.")

    db.close()




st.title("🏋️‍♂️ Fitness Tracker System")


if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.role = None
    st.session_state.user_info = None

menu = ["Login", "Register"]
choice = st.sidebar.selectbox("Navigation", menu)
role = st.sidebar.radio("I am a:", ["User", "Instructor"])

if not st.session_state.logged_in:
    if choice == "Register":
        st.subheader(f"Register as {role}")
        name = st.text_input("Full Name")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        age = st.number_input("Age", 0)
        gender = st.selectbox("Gender", ["Male", "Female", "Other"])

        if role == "User":
            instructor_id = st.number_input("Instructor ID", 0)
        else:
            instructor_id = None

        if st.button("Register"):
            register_user(role, name, email, password, age, gender, instructor_id)
            st.success(f"🎉 Welcome aboard, {name}! Your {role} account has been created.")
            st.info("Now select **Login** from the sidebar to continue.")

    elif choice == "Login":
        st.subheader(f"Login as {role}")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            user = login_user(role, email, password)
            if user:
                st.session_state.logged_in = True
                st.session_state.role = role
                st.session_state.user_info = user
                st.success(f"🎉 Welcome back, {user['name']}!")
                st.balloons()
            else:
                st.error("Invalid credentials ❌")



else:
    if st.session_state.role == "Instructor":
        instructor_dashboard(st.session_state.user_info["instructor_id"])
    else:
        user_dashboard(st.session_state.user_info["user_id"])
