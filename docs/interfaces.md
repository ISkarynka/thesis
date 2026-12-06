# Interface specification

The local dashboard invokes Python functions in the application process. Browser interaction uses Streamlit widgets.

| Interface | Request | Response | Failure handling |
| --- | --- | --- | --- |
| database.results.load_results | Feature-set code from the three available presets | EvaluationResults containing model metrics, ranked feature importance, explanation summaries and curve points | SQLite errors and unavailable feature sets produce the database rebuild message |
| source.scenario.calculate_scenario | Preset case ID, debt-to-income ratio from 15 to 50%, combined loan-to-value ratio from 40 to 100%, and one or two borrowers | ScenarioResult containing the illustrative probability in percent and three signed contributions in percentage points | Invalid inputs raise ValueError with a message displayed in the dashboard |
| Demo report download | Current case, validated scenario inputs and calculated result | A plain-text file named Demo_Report_CASE-ID.txt | Scenario validation occurs before the report is available |
| Database initialiser | Directory containing four notebook exports and a destination path | Populated and validated SQLite snapshot | An error aborts the rebuild and preserves the previous snapshot |

The dashboard targets a single local reviewer. Its inputs are preset case controls and evaluation selectors. Access control and user-managed applications belong to the shared version described in the final report.
