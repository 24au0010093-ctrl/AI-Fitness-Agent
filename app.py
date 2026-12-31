
import os
import sqlite3
import uuid
from datetime import date

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

st.set_page_config(
    page_title="AI Fitness Agent",
    page_icon="💪",
    layout="wide"
)

DB_NAME = "fitness.db"


def initialize_database():
    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS food_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            log_date TEXT,
            food TEXT,
            calories REAL,
            protein REAL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS water_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            log_date TEXT,
            amount REAL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            log_date TEXT,
            weight REAL
        )
    """)

    conn.commit()
    conn.close()


def save_record(table, username, values):
    tables = {
        "food_logs": """
            INSERT INTO food_logs
            (username, log_date, food, calories, protein)
            VALUES (?, ?, ?, ?, ?)
        """,
        "water_logs": """
            INSERT INTO water_logs
            (username, log_date, amount)
            VALUES (?, ?, ?)
        """,
        "progress": """
            INSERT INTO progress
            (username, log_date, weight)
            VALUES (?, ?, ?)
        """
    }

    conn = sqlite3.connect(DB_NAME)
    conn.execute(
        tables[table],
        (username, date.today().isoformat(), *values)
    )
    conn.commit()
    conn.close()


def get_records(table, username):
    tables = {
        "food": "food_logs",
        "water": "water_logs",
        "progress": "progress"
    }

    conn = sqlite3.connect(DB_NAME)
    data = pd.read_sql_query(
        f"SELECT * FROM {tables[table]} WHERE username = ?",
        conn,
        params=(username,)
    )
    conn.close()
    return data


def get_config_value(name, default=""):
    """Read a value from Streamlit Secrets, falling back to environment variables."""
    try:
        value = st.secrets.get(name, None)
        if value:
            return str(value)
    except Exception:
        # No Streamlit secrets file is present during some local runs.
        pass
    return os.getenv(name, default)


def ask_ai(prompt):
    """Generate a fitness response using OpenRouter's OpenAI-compatible API."""
    api_key = get_config_value("OPENROUTER_API_KEY").strip()
    model = get_config_value("OPENROUTER_MODEL", "openrouter/free").strip()

    system_prompt = """
    You are a responsible AI fitness and nutrition assistant.
    Help users with workouts, calories, nutrition and practical meal plans.
    Give clear, beginner-friendly guidance and explain that nutrition figures
    are estimates. Never recommend crash diets, starvation or extreme exercise.
    Respect food allergies, dietary preferences and stated exercise limitations.
    Do not diagnose medical conditions or treat injuries. For medical concerns,
    persistent pain, pregnancy, eating-disorder concerns or significant health
    conditions, recommend consulting an appropriate qualified professional.
    Include sensible warm-ups, recovery and rest when discussing workouts.
    """

    if not api_key:
        return (
            "OpenRouter API key is not configured. Add OPENROUTER_API_KEY "
            "to Streamlit Community Cloud > App settings > Secrets."
        )

    try:
        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
            default_headers={
                "HTTP-Referer": "https://streamlit.io",
                "X-Title": "AI Fitness Agent",
            },
        )
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": str(prompt)},
            ],
            temperature=0.7,
        )
        answer = response.choices[0].message.content
        return answer or "The AI provider returned an empty response. Please try again."

    except Exception as error:
        return (
            "Could not get a response from OpenRouter. Check that your API key "
            "is valid, your account can access a free model, and your usage "
            f"limit has not been reached. Details: {error}"
        )


def calculate_bmi(weight, height):
    return weight / ((height / 100) ** 2)


def calculate_calories(age, weight, height, sex, activity):
    if sex == "Male":
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161

    factors = {
        "Sedentary": 1.2,
        "Lightly active": 1.375,
        "Moderately active": 1.55,
        "Very active": 1.725
    }

    maintenance = bmr * factors[activity]
    return round(bmr), round(maintenance)


initialize_database()


# =====================================
# FITNESS PROFILE
# =====================================

st.title("💪 AI FITNESS AGENT")

st.subheader("Your Personal Fitness Assistant")

st.sidebar.header("👤 Fitness Profile")

username = st.sidebar.text_input("Username", "User").strip()

age = st.sidebar.number_input("Age", 18, 100, 25)

sex = st.sidebar.selectbox(
    "Sex used for calorie equation",
    ["Male", "Female"]
)

weight = st.sidebar.number_input(
    "Weight (kg)", 25.0, 300.0, 70.0
)

height = st.sidebar.number_input(
    "Height (cm)", 100.0, 250.0, 170.0
)

activity = st.sidebar.selectbox(
    "Activity Level",
    ["Sedentary", "Lightly active",
     "Moderately active", "Very active"]
)

goal = st.sidebar.selectbox(
    "Fitness Goal",
    ["Muscle gain", "Fat loss",
     "Maintain weight", "Improve fitness"]
)

diet_type = st.sidebar.selectbox(
    "Diet Preference",
    ["Vegetarian", "Non-vegetarian",
     "Vegan", "Eggetarian"]
)

equipment = st.sidebar.selectbox(
    "Workout Equipment",
    ["Gym", "Home with dumbbells", "Bodyweight only"]
)

if not username:
    st.warning("Please enter your username.")
    st.stop()

# Isolate anonymous visitors from one another; the display name is not an account.
if "fitness_session_id" not in st.session_state:
    st.session_state["fitness_session_id"] = uuid.uuid4().hex
user_key = st.session_state["fitness_session_id"]

# =====================================
# CALCULATIONS
# =====================================

bmi = calculate_bmi(weight, height)

bmr, maintenance = calculate_calories(
    age, weight, height, sex, activity
)

if goal == "Muscle gain":
    target_calories = maintenance + 150
elif goal == "Fat loss":
    target_calories = maintenance - 200
else:
    target_calories = maintenance

target_calories = round(target_calories)
protein_target = round(weight * 1.6)

# =====================================
# DASHBOARD
# =====================================

st.header("📊 Fitness Dashboard")

c1, c2, c3, c4 = st.columns(4)

c1.metric("BMI", f"{bmi:.1f}")
c2.metric("BMR", f"{bmr} kcal")
c3.metric("Maintenance", f"{maintenance} kcal")
c4.metric("Daily Calories", f"{target_calories} kcal")

st.info(
    f"Estimated protein starting target: "
    f"{protein_target} grams per day."
)

st.caption(
    "All calorie and protein values are estimates, "
    "not medical prescriptions."
)

st.divider()

# =====================================
# SIX APPLICATION TABS
# =====================================

tabs = st.tabs([
    "🏠 Dashboard",
    "🔥 Calories & Food",
    "🏋️ Workout",
    "🥗 Diet Plan",
    "🤖 AI Chatbot",
    "📈 Progress"
])

# =====================================
# TAB 1 - DASHBOARD
# =====================================

with tabs[0]:

    st.header("Welcome to your fitness journey!")

    st.write("Username:", username)
    st.write("Fitness Goal:", goal)
    st.write("Diet Preference:", diet_type)
    st.write("Workout Equipment:", equipment)

    st.subheader("💧 Water Tracker")

    water_data = get_records("water", user_key)

    today = date.today().isoformat()

    today_water = 0

    if not water_data.empty:
        today_water = water_data[
            water_data["log_date"] == today
        ]["amount"].sum()

    st.metric(
        "Water consumed today",
        f"{today_water:.0f} ml"
    )

    water_amount = st.number_input(
        "Add water (ml)",
        min_value=50,
        max_value=2000,
        value=250,
        step=50
    )

    if st.button("Save Water"):
        save_record(
            "water_logs",
            user_key,
            [water_amount]
        )
        st.success("Water saved!")
        st.rerun()


# =====================================
# TAB 2 - FOOD TRACKER
# =====================================

with tabs[1]:

    st.header("🔥 Calories and Food Tracker")

    food = st.text_input("Food Name")

    calories = st.number_input(
        "Calories (kcal)",
        min_value=0,
        max_value=5000,
        value=100
    )

    protein = st.number_input(
        "Protein (grams)",
        min_value=0.0,
        max_value=300.0,
        value=5.0
    )

    if st.button("Add Food"):

        if food.strip():
            save_record(
                "food_logs",
                user_key,
                [food, calories, protein]
            )
            st.success("Food added!")
            st.rerun()
        else:
            st.warning("Enter a food name.")

    st.divider()

    st.subheader("Today's Nutrition")

    food_data = get_records("food", user_key)

    today_data = pd.DataFrame()

    if not food_data.empty:
        today_data = food_data[
            food_data["log_date"] == today
        ]

    total_calories = 0
    total_protein = 0

    if not today_data.empty:
        total_calories = today_data["calories"].sum()
        total_protein = today_data["protein"].sum()

    col1, col2 = st.columns(2)

    col1.metric(
        "Calories Consumed",
        f"{total_calories:.0f} kcal"
    )

    col2.metric(
        "Protein Consumed",
        f"{total_protein:.1f} g"
    )

    st.progress(
        min(total_calories / max(target_calories, 1), 1.0)
    )

    st.write(
        f"Remaining estimated calories: "
        f"{target_calories - total_calories:.0f} kcal"
    )

    if not today_data.empty:
        st.dataframe(
            today_data,
            use_container_width=True
        )
    else:
        st.info("No food records yet.")

# =====================================
# TAB 3 - AI WORKOUT PLANNER
# =====================================

with tabs[2]:

    st.header("🏋️ AI Workout Planner")

    st.write("Generate your personalised workout plan.")

    workout_days = st.selectbox(
        "Workout days per week",
        [2, 3, 4, 5, 6]
    )

    experience = st.selectbox(
        "Fitness Experience",
        ["Beginner", "Intermediate", "Advanced"]
    )

    limitations = st.text_input(
        "Any injuries or exercise limitations?"
    )

    if st.button("Generate Workout Plan"):

        prompt = f"""
        Create a weekly workout plan.

        Age: {age}
        Weight: {weight} kg
        Height: {height} cm
        Goal: {goal}
        Equipment: {equipment}
        Experience: {experience}
        Workout days: {workout_days}
        Limitations: {limitations}

        Include:
        1. Weekly schedule.
        2. Exercises.
        3. Sets and repetitions.
        4. Rest periods.
        5. Warm-up.
        6. Cool-down.
        7. Recovery days.
        8. Gradual progression.

        Give safe beginner-friendly guidance.
        Respect the user's stated limitations.
        """

        with st.spinner("Creating workout plan..."):
            result = ask_ai(prompt)

        st.session_state["workout_result"] = result

    if "workout_result" in st.session_state:
        st.markdown(st.session_state["workout_result"])


# =====================================
# TAB 4 - AI DIET PLANNER
# =====================================

with tabs[3]:

    st.header("🥗 AI Diet Planner")

    st.write("Generate your personalised meal plan.")

    budget = st.selectbox(
        "Food Budget",
        ["Low budget", "Medium budget", "Flexible budget"]
    )

    meals = st.selectbox(
        "Meals per day",
        [3, 4, 5, 6]
    )

    cuisine = st.selectbox(
        "Preferred Cuisine",
        ["Indian", "South Indian", "North Indian", "International"]
    )

    allergies = st.text_input(
        "Food allergies or restrictions"
    )

    if st.button("Generate Diet Plan"):

        prompt = f"""
        Create a balanced daily diet plan.

        Age: {age}
        Weight: {weight} kg
        Height: {height} cm
        Goal: {goal}
        Diet: {diet_type}
        Estimated calories: {target_calories}
        Estimated protein: {protein_target} grams
        Budget: {budget}
        Meals: {meals}
        Cuisine: {cuisine}
        Allergies: {allergies}

        Include:
        1. Breakfast.
        2. Lunch.
        3. Evening snacks.
        4. Dinner.
        5. Approximate calories per meal.
        6. Approximate protein per meal.
        7. Food quantities.
        8. Affordable alternatives.

        Respect dietary preferences and allergies.
        Do not recommend crash diets.
        Explain that nutrition figures are estimates.
        """

        with st.spinner("Preparing diet plan..."):
            result = ask_ai(prompt)

        st.session_state["diet_result"] = result

    if "diet_result" in st.session_state:
        st.markdown(st.session_state["diet_result"])


# =====================================
# TAB 5 - AI FITNESS CHATBOT
# =====================================

with tabs[4]:

    st.header("🤖 AI Fitness Chatbot")

    st.write(
        "Ask your AI coach anything about fitness, "
        "calories, nutrition or exercise."
    )

    if "messages" not in st.session_state:
        st.session_state["messages"] = []

    for message in st.session_state["messages"]:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input(
        "Ask your AI fitness coach..."
    )

    if question:

        st.session_state["messages"].append({
            "role": "user",
            "content": question
        })

        prompt = f"""
        User profile:

        Age: {age}
        Weight: {weight} kg
        Height: {height} cm
        Goal: {goal}
        Activity: {activity}
        Diet: {diet_type}
        Equipment: {equipment}

        Previous conversation:
        {st.session_state["messages"][-8:]}

        User question: {question}

        Give a helpful, clear and safe response.
        """

        with st.spinner("AI is thinking..."):
            answer = ask_ai(prompt)

        st.session_state["messages"].append({
            "role": "assistant",
            "content": answer
        })

        st.rerun()

    if st.button("Clear Chat"):

        st.session_state["messages"] = []

        st.rerun()


# =====================================
# TAB 6 - WEIGHT PROGRESS TRACKER
# =====================================

with tabs[5]:

    st.header("📈 Weight Progress Tracker")

    st.write("Record and monitor your weight.")

    current_weight = st.number_input(
        "Current Weight (kg)",
        min_value=25.0,
        max_value=300.0,
        value=float(weight),
        key="progress_weight"
    )

    if st.button("Save Weight"):

        save_record(
            "progress",
            user_key,
            [current_weight]
        )

        st.success("Weight saved successfully!")

        st.rerun()

    progress_data = get_records(
        "progress",
        user_key
    )

    if not progress_data.empty:

        progress_data["log_date"] = pd.to_datetime(
            progress_data["log_date"]
        )

        st.subheader("Your Weight History")

        st.line_chart(
            progress_data.set_index("log_date")["weight"]
        )

        st.dataframe(
            progress_data,
            use_container_width=True
        )

    else:

        st.info(
            "No weight records yet. "
            "Save your first weight to see your progress chart."
        )


# =====================================
# APPLICATION FOOTER
# =====================================

st.divider()

st.markdown(
    """
    <div style="text-align:center">
        <h3>💪 AI FITNESS AGENT</h3>
        <p>Your Personal AI Fitness Companion</p>
        <p>Built with Python, Streamlit and OpenRouter</p>
    </div>
    """,
    unsafe_allow_html=True
)
