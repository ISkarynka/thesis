# System architecture

~~~mermaid
flowchart TD
    RAW["Freddie Mac 2023 sample"] --> NOTEBOOK["Offline Python notebook"]
    NOTEBOOK --> CSV["Four aggregate CSV exports"]
    CSV --> INIT["SQLite initializer"]
    INIT --> DB["SQLite result snapshot"]
    DB --> UI["Streamlit dashboard"]
    SCENARIO["Illustrative scenario calculator"] --> UI
    UI --> BROWSER["Local browser and report download"]
~~~

| Component | Responsibility |
| --- | --- |
| Research notebook | Prepare the mortgage cohort, train the models and evaluate local explanations |
| SQLite initializer | Import the exported results and validate the snapshot |
| Python database module | Retrieve stored rows for the selected feature set |
| Python scenario module | Validate controls and calculate the illustrative probability and adjustment values |
| Streamlit and Plotly | Display evaluation views and the preset mortgage workflow |
| Local launcher | Start the application on the loopback address |

The CSVs support repeatable database initialisation. Runtime model and explanation views use the SQLite snapshot. The report download describes the inputs and output of the illustrative scenario.
