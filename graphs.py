import pandas as pd 
import matplotlib.pyplot as plt
import numpy as np

folder = "F1 Prediction data Folder/"

races_2022 = pd.read_csv(folder + "Formula1_2022season_raceResults.csv")
races_2023 = pd.read_csv(folder + "Formula1_2023season_raceResults.csv")
races_2024 = pd.read_csv(folder + "Formula1_2024season_raceResults.csv")
races_2025 = pd.read_csv(folder + "Formula1_2025Season_RaceResults.csv")
races_2026 = pd.read_csv(folder + "Formula1_2026Season_RaceResults.csv")

races_2022["Year"] = 2022
races_2023["Year"] = 2023
races_2024["Year"] = 2024
races_2025["Year"] = 2025
races_2026["Year"] = 2026

races = pd.concat(
    [races_2022, races_2023, races_2024, races_2025, races_2026],
    ignore_index=True)

#Getting position from races value
races["Position"] = pd.to_numeric(
    races["Position"], errors="coerce")


####Graph 1
###Heatmap for the 2 drivers and 11 teams

#Seasons to compare
Seasons = [2022, 2023, 2024, 2025, 2026]

races = races[races["Year"].isin(Seasons)].copy()

# Keep only rows with valid positions, teams, and drivers
races = races.dropna(subset=["Position", "Team", "Driver"])

#Mark the result was a Top 5 finish
races["Top5"] = (races["Position"] <= 5).astype(int)

# Each driver's Top 5 percentage for each teams
driver_stats = races.groupby(["Team", "Driver"])["Top5"].agg(["mean", "count"]).reset_index()

driver_stats["Top5_Percent"] = driver_stats["mean"] * 100

#Table of the teams and drivers 
teams = sorted(races["Team"].unique())

heatmap = np.full((len(teams),2), np.nan)
driver_names = np.full((len(teams),2), "", dtype=object)

for i, team in enumerate(teams):
    team_data = driver_stats[driver_stats["Team"] == team].sort_values("Top5_Percent", ascending=False)

    team_data = team_data.head(2)

    for j, (_, row) in enumerate(team_data.iterrows()):
        heatmap[i, j] = row["Top5_Percent"]
        driver_names[i, j] = row["Driver"]

#Ploting the heatmap 

fig, ax = plt.subplots(figsize=(12, 9))

im = ax.imshow(heatmap,cmap="Blues", vmin=0, vmax=100, aspect="auto")

#Labeling column and rows

ax.set_xticks([0, 1])
ax.set_xticklabels(["Driver 1", "Driver 2"])

ax.set_yticks(range(len(teams)))
ax.set_yticklabels(teams)

#Graph driver names and percetanges
for i in range(len(teams)):
    for j in range(2):
        if not np.isnan(heatmap[i, j]):

            #White txt for blue, black for light blue
            if heatmap[i, j] >= 50:
                text_color = "white"
            else: 
                text_color = "black"

            ax.text(j, i, f"{driver_names[i, j]}\n{heatmap[i, j]:.1f}%", ha="center", va="center", color=text_color)

cbar = ax.figure.colorbar(im, ax=ax)
cbar.set_label("Historical Top 5 Finish Percentage (%)")

ax.set_title(f"F1 Top 5 Performance ({min(Seasons)}-{max(Seasons)})")

ax.set_xlabel("Driver")
ax.set_ylabel("Teams")

plt.tight_layout()
plt.show()

print(driver_stats)


###Graph 2 Dumbbel graph, starting and finishing positions, gained or lost

data = {
    "Team": [
        "Team A", "Team A",
        "Team B", "Team B",
        "Team C", "Team C",
        "Team D", "Team D",
        "Team E", "Team E",
        "Team F", "Team F",
        "Team G", "Team G",
        "Team H", "Team H",
        "Team I", "Team I",
        "Team J", "Team J",
        "Team K", "Team K"
    ],

    "Driver": [
        "Driver 1", "Driver 2",
        "Driver 3", "Driver 4",
        "Driver 5", "Driver 6",
        "Driver 7", "Driver 8",
        "Driver 9", "Driver 10",
        "Driver 11", "Driver 12",
        "Driver 13", "Driver 14",
        "Driver 15", "Driver 16",
        "Driver 17", "Driver 18",
        "Driver 19", "Driver 20",
        "Driver 21", "Driver 22"
    ],

    "Starting Grid": [
        1, 5, 3, 8, 2, 10, 4, 12, 6, 14, 7,
        16, 9, 18, 11, 20, 13, 22, 15, 19, 17, 21
    ],

    "Position": [
        1, 3, 5, 6, 2, 8, 7, 10, 4, 12, 9,
        15, 11, 16, 13, 18, 14, 20, 17, 21, 19, 22
    ]
}

#Calculate position change, gained or lost
races["Change"] = races["Starting Grid"] - races["Position"]

#Sort drivers by their team
races = races.sort_values(by=["Team", "Driver"])

#Create graph 

fig2, ax2 = plt.subplots(figsize=(13, 12))
y = np.arange(len(races))

#Draw connecting lines and dots
for i, (_, row) in enumerate(races.iterrows()):
    start = row["Starting Grid"]
    end = row["Position"]
    change = row["Change"]

    #Green = gained positions, Red = lost positions, gray = no change
    if change > 0:
        color = "green"
    elif change < 0:
        color = "red"
    else:
        color = "gray"

    ax2.plot([start, end], [i, i], color=color, linewidth=3, alpha=0.7)

    #Starting grid position 
    ax2.scatter(start, i, color="blue", s=90, zorder=3)

    #Finishing position
    ax2.scatter(end, i, color="orange", s=90, zorder=4)

    #Display positions gained or lost
    ax2.text(23, i, f"{change:+}", va="center", fontsize=10, color=color)

    #Driver names and teams
    labels = [f"{row['Driver']} ({row['Team']})" for _, row in races.iterrows()]
    ax2.set_yticks(y)
    ax2.set_yticklabels(labels)

    #First driver at the top
    ax2.invert_yaxis()

    #Grid positions
    ax2.set_xticks(range(1, 23))
    ax2.set_xlim(0, 25)

    ax2.set_xlabel("Grid / Finishing Position")
    ax2.set_ylabel("F1 Drivers")

    ax2.set_title("F1 Starting Grid vs Finishing Positiona - 22 Drivers")

    #Legend
    ax2.scatter([], [], color="blue", label="Starting Grid Position")
    ax2.scatter([], [], color="orange", label="Finishing Position")
    ax2.plot([], [], color="green", linewidth=3, label="Positions Gained")
    ax2.plot([], [], color="red", linewidth=3, label="Positions Lost")

    ax2.legend(loc="lower right")

    ax2.grid(axis="x", linestyle="--", alpha=0.3)

plt.tight_layout()
plt.show()

#Print Results
print(races[["Driver", "Team", "Starting Grid", "Position", "Change"]])
