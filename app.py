import streamlit as st
import stats
import Base_line_starting_Grid

#Page set up
st.set_page_config(
    page_title="F1 Prediction Program",
    layout="wide")
st.title("F1 Top-5 Finishes Analysis Program")
#Navigation Menu
choice = st.sidebar.radio(
    "Select an option:",
    [
        "Home",
        "Driver Statistics",
        "Team Statistics",
        "Circuit Statistics",
        "Starting Grid Statistics",
        "Driver Consistency",
        "DNF Analysis",
        "Model Performance",
        "Race Prediction",
        "Graphs"])
#User Selection
if choice == "Home":

    st.header("Welcome to F1 Prediction!")

    st.write("Historical Formula 1 analysis from 2022-2026.")

    st.metric("Total Race Entries", len(stats.races))

    st.metric(
        "Model Accuracy",
        f"{Base_line_starting_Grid.accuracy:.2%}"
    )

elif choice == "Driver Statistics":

    st.header("Driver Statistics")
    st.dataframe(stats.driver_results)

elif choice == "Team Statistics":

    st.header("Team Statistics")
    st.dataframe(stats.top5_by_team.round(2))

elif choice == "Circuit Statistics":

    st.header("Circuit Statistics")
    st.dataframe(stats.track_grid.round(2))

elif choice == "Starting Grid Statistics":

    st.header("Starting Grid Statistics")
    st.dataframe(stats.top5_by_grid.round(2))
    st.bar_chart(stats.top5_by_grid)

elif choice == "Driver Consistency":

    st.header("Driver Consistency")
    st.dataframe(stats.driver_consistency.round(2))

elif choice == "DNF Analysis":

    st.header("Driver DNF Statistics")
    st.dataframe(stats.driver_dnf.round(2))

    st.header("Team DNF Statistics")
    st.dataframe(stats.team_dnf.round(2))

elif choice == "Model Performance":

    st.header("Model Performance")

    st.metric(
        "Model Accuracy",
        f"{Base_line_starting_Grid.accuracy:.2%}"
    )

elif choice == "Race Prediction":

    st.header("Race Prediction")
    # Retrieve available options from the model's data
    driver = st.selectbox(
        "Select Driver",
        sorted(Base_line_starting_Grid.df["Driver"].unique())
    )

    team = st.selectbox(
        "Select Team",
        sorted(Base_line_starting_Grid.df["Team"].unique())
    )

    track = st.selectbox(
        "Select Circuit",
        sorted(Base_line_starting_Grid.df["Track"].unique())
    )

    grid = st.selectbox(
        "Starting Grid Position",
        range(1, 23)
    )

    # Generate a prediction
    if st.button("Predict Race Result"):

        probability = Base_line_starting_Grid.predict_race(
            driver, team, track, grid
        )

        st.metric(
            "Predicted Top-5 Probability",
            f"{probability:.2f}%"
        )

        if probability >= 50:
            st.success("Predicted to finish in the Top 5.")
        else:
            st.warning("Predicted to finish outside the Top 5.")

elif choice == "Graphs":

    st.header("F1 Historical Performance")

    st.subheader("Driver and Team Heatmap")
    st.image("figures/driver_heatmap.png")

    st.subheader("Starting vs Finishing Position")
    st.image("figures/starting_vs_finishing.png")

    st.subheader("Team and Circuit Heatmap")
    st.image("figures/circuit_heatmap.png")

    st.subheader("Overall Team Performance")
    st.image("figures/team_performance.png")

<<<<<<< HEAD
#To run program, use the command: "python -m streamlit run app.py" in bash terminal.
=======
    st.subheader("F1 Historical Team Performance")
    st.image("figures/historical_team_performance.png")

    st.subheader("Finishing Position Distribution")
    st.image("figures/team_finishing_distribution.png")

#To run program, use the command: python -m streamlit run app.py in bash terminal.
>>>>>>> 0c3df2f3e5264fd70d7321e5cdf0d815d99e4fd3
##  Then click the link that appears in the terminal to open the program in your browser.
###To exit the program, press Ctrl+C in the terminal.