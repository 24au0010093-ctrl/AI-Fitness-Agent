import streamlit as st

st.set_page_config(
    page_title="AI Fitness Agent",
    page_icon="💪",
    layout="wide"
)

st.title("💪 My AI Fitness Agent")
st.write("Your personal fitness and wellness assistant")

st.sidebar.header("Navigation")

page = st.sidebar.selectbox(
    "Choose a section",
    [
        "Fitness Profile",
        "Diet Planner",
        "Workout Planner"
    ]
)

if page == "Fitness Profile":

    st.header("Your Fitness Profile")

    name = st.text_input("Enter your name")
    age = st.number_input("Age", min_value=10, max_value=100, value=20)
    weight = st.number_input("Weight (kg)", min_value=1.0, value=60.0)
    height = st.number_input("Height (cm)", min_value=50.0, value=180.0)

    if st.button("Calculate BMI"):

        bmi = weight / ((height / 100) ** 2)

        st.success(f"Hello {name}! Your BMI is {bmi:.2f}")

        if bmi < 18.5:
            st.info("BMI category: Underweight")
        elif bmi < 25:
            st.success("BMI category: Healthy weight range")
        elif bmi < 30:
            st.warning("BMI category: Overweight")
        else:
            st.warning("BMI category: Obesity range")

        st.caption("BMI is a screening measure, not a medical diagnosis.")

elif page == "Diet Planner":

    st.header("🥗 Personal Diet Planner")

    goal = st.selectbox(
        "Select your fitness goal",
        ["Muscle Gain", "Weight Loss", "Maintain Weight"]
    )

    food = st.selectbox(
        "Food preference",
        ["Vegetarian", "Non-Vegetarian", "Eggetarian"]
    )

    if st.button("Generate Diet Plan"):

        st.subheader("Your Diet Suggestions")

        st.write("**Breakfast:** Oats, fruits and milk.")

        st.write("**Lunch:** Rice or chapati with vegetables and a protein source.")

        st.write("**Evening:** Fruit, nuts or yoghurt.")

        st.write("**Dinner:** Chapati or rice with vegetables and protein.")

        st.info(f"Selected goal: {goal}")

        st.write(f"Food preference: {food}")

elif page == "Workout Planner":

    st.header("🏋️ Workout Planner")

    level = st.selectbox(
        "Select your fitness level",
        ["Beginner", "Intermediate", "Advanced"]
    )

    if st.button("Generate Workout"):

        st.subheader("Suggested Workout")

        st.write("- Squats")
        st.write("- Push-ups")
        st.write("- Plank")
        st.write("- Walking")

        st.info(f"Your selected level: {level}")

        st.write("Start gradually and allow time for recovery.")