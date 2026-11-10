import pandas as pd

# Load Formula 1 datasets
races = pd.read_csv("F1 Prediction data Folder/Formula1_2026Season_RaceResults.csv")

qualifying = pd.read_csv("F1 Prediction data Folder/Formula1_2026Season_QualifyingResults.csv")

sprints = pd.read_csv("F1 Prediction data Folder/Formula1_2026Season_SprintResults.csv")

# Display the first five rows of race results
print("RACE RESULTS:")
print(races.head())

# Display available columns
print("\nCOLUMNS:")
print(races.columns)

# Display total number of entries
print("\nTotal race entries:", len(races))

## Section 2 Taking a look at the data from the files

# Convert positions into numbers
races["Position"] = pd.to_numeric(
    races["Position"], errors="coerce")

# Create a column showing whether a driver finished top 5
races["Top5"] = races["Position"].between(1, 5)

# Calculate top-5 finishing percentage by starting position
top5_by_grid = races.groupby("Starting Grid")["Top5"].mean() * 100

print("\nTOP 5 FINISHING PERCENTAGE BY STARTING GRID:")
print(top5_by_grid.round(2))

## Section 3 Taking a look at the teams

# Calculate top-5 finishing percentage by team
top5_by_team = races.groupby("Team")["Top5"].agg(
    ["sum", "count", "mean"]
)

# Convert to percentages
top5_by_team["Percentage"] = (
    top5_by_team["mean"] * 100
).round(2)

# Sort from highest to lowest
top5_by_team = top5_by_team.sort_values(
    "Percentage", ascending=False
)

print("\nTOP 5 FINISHING PERCENTAGE BY TEAM:")
print(top5_by_team[["sum", "count", "Percentage"]])

##Section 4 Looking at team placement and starting position

# Group starting positions into categories
races["Grid Group"] = pd.cut(
    races["Starting Grid"],
    bins=[0, 5, 10, 22],
    labels=["Front (1-5)", "Middle (6-10)", "Back (11-22)"]
)

# Compare team performance by starting position
team_grid = races.groupby(
    ["Team", "Grid Group"], observed=True
)["Top5"].agg(["sum", "count", "mean"])

# Convert to percentages
team_grid["Percentage"] = (
    team_grid["mean"] * 100
).round(2)

print("\nTOP 5 FINISHES BY TEAM AND STARTING POSITION:")
print(team_grid[["sum", "count", "Percentage"]])

##Section 5 The individual drivers

# Analyze top-5 finishes by driver
driver_results = races.groupby("Driver").agg(
    Top5_Finishes=("Top5", "sum"),
    Total_Races=("Top5", "count"),
    Average_Starting_Grid=("Starting Grid", "mean")
)

# Calculate top-5 percentage
driver_results["Top5_Percentage"] = (
    driver_results["Top5_Finishes"]
    / driver_results["Total_Races"] * 100
).round(2)

# Round average starting position
driver_results["Average_Starting_Grid"] = (
    driver_results["Average_Starting_Grid"].round(2)
)

# Sort by top-5 percentage
driver_results = driver_results.sort_values(
    "Top5_Percentage", ascending=False
)

print("\nTOP 5 FINISHING PERCENTAGE BY DRIVER:")
print(driver_results.to_string())
