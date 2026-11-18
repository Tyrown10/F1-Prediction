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
