# F1-Prediction

How much does starting position tell us about whether a Formula 1 driver will finish in the top five? We use Grand Prix race results from 2022 through 2026 to compare historical finishing rates and estimate the probability of a top-five finish using the driver, team, circuit, and starting grid position.

## Results

| Starting grid position | Historical top-five rate |
| ---: | ---: |
| 1 | 89.19% |
| 2 | 83.78% |
| 3 | 66.67% |
| 4 | 72.07% |
| 5 | 58.56% |

Drivers starting first finished in the top five about 31 percentage points more often than drivers starting fifth. On the evaluation set, the model correctly classified 86.95% of entries and identified 80% of actual top-five finishes.

[Starting vs. finishing position](figures/starting_vs_finishing.png) compares drivers' average starting and finishing positions. The [driver and team heatmap](figures/driver_heatmap.png) shows historical top-five rates for the driver and team pairings included in the plot.

## How it works

- `stats.py` loads the five season files and calculates top-five rates by driver, team, circuit, and grid position. It also summarizes driver consistency and did-not-finish (DNF) rates.
- `Base_line_starting_Grid.py` trains and evaluates the model and provides the prediction function used by the app.
- `graphs.py` produces the charts used to compare historical performance.
- `app.py` runs the Streamlit interface. Open **Race Prediction**, choose a driver, team, circuit, and grid position, then click **Predict Race Result**. The app displays the estimated probability and uses 50% as the cutoff for a top-five prediction.
- `Main.py` opens a terminal menu for viewing historical tables and model accuracy.

The model uses information available before a race. Weather, pit strategy, and incidents during the race can change the outcome and are outside the model's inputs.

## Data and figures

Run the project from the repository root. Keep the race-results CSVs in `F1 Prediction data Folder/` and the exported PNGs in `figures/`. Use the capitalization shown below.

```text
F1 Prediction data Folder/
    Formula1_2022season_raceResults.csv
    Formula1_2023season_raceResults.csv
    Formula1_2024season_raceResults.csv
    Formula1_2025Season_RaceResults.csv
    Formula1_2026Season_RaceResults.csv
figures/
    driver_heatmap.png
    starting_vs_finishing.png
    circuit_heatmap.png
    team_performance.png
```

## Running it

Open the repository in VS Code and run these commands in the terminal from the repository root. This setup works on macOS and in GitHub Codespaces.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install pandas numpy matplotlib scikit-learn streamlit
.venv/bin/python -m streamlit run app.py
```

Open the URL printed in the terminal. In Codespaces, use **Open in Browser** when the forwarded port appears. Press **Ctrl+C** in the terminal to stop the app.

To use the terminal menu, run:

```bash
.venv/bin/python Main.py
```

## Team

Evelyn Bautista, Daniel Rodriguez, and Mohammed Al-Alaskar