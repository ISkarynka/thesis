# User flow

~~~mermaid
flowchart TD
    OPEN["Open CredSupervise"] --> CHOOSE{"Choose a workflow"}
    CHOOSE --> RESULTS["Review model results"]
    CHOOSE --> QUEUE["Review the example queue"]
    RESULTS --> FEATURES["Choose a feature set"]
    FEATURES --> XAI["Compare TreeSHAP and LIME"]
    XAI --> PANEL["Choose an evaluation panel"]
    QUEUE --> CASE["Select a preset loan"]
    CASE --> EDIT["Adjust inputs or apply the preset"]
    EDIT --> REVIEW["Review simulated probability"]
    REVIEW --> REPORT["Download the demo report"]
~~~

The sidebar holds the feature set and scenario inputs. The results screens share the selected feature set. The simulation and report share the selected case, debt-to-income ratio, combined loan-to-value ratio and borrower count.

[Wireframes for the five screens](ui-wireframes.pdf)
