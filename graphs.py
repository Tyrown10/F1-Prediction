import pandas as pd 
import matplotlib.pyplot as plt
import numpy as np




###Heatmap for the 2 drivers and 11 teams

#Seasons to compare
seasons = [2022, 2023, 2024, 2025, 2026]

races = races[races["Season"].isin(seasons)].copy()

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
    team_data = driver_stats[driver_stats["team"] == team].sort_values("Top5_Percent", ascending=False)

    team_data = team_data.head(2)

    for j, (_, row) in enumerate(team_data.iterrows()):
        heatmap[i, j] = row["Top5_Percent"]
        driver_names[i, j] = row["Driver"]

#Ploting the heatmap 

fig, ax = plt.subplots(figsize=(12, 9))

im = ax.imshow(heatmap,cmap="RdYlGn", vmin=0, vmax=100, aspect="auto")

#Labeling column and rows

ax.set_xticks([0, 1])
ax.set_xticklabels(["Driver 1", "Driver 2"])

ax.set_yticks(range(len(teams)))
ax.set_yticklabels(teams)

#Displaying driver names and percetanges
for i in range(len(teams)):
    for j in range(2):
        if not np.isnan(heatmap[i, j]):
            ax.text(j, i, f"{driver_names[i, j]}\n{heatmap[i, j]:.1f}%", ha="center", va="center", color="black")

cbar = ax.figure.colorbar(im, ax=ax)
cbar.set_label("Historical Top 5 Finish Percentage (%)")

ax.set_title(f"F1 Top 5 Performance ({min(seasons)}-{max(seasons)})")

ax.set_xlabel("Driver")
ax.set_ylabel("Teams")

plt.tight_layout()
plt.show()

### Heatmap, of the column of the drivers and the row of teams, Who is most likely to finish on top
