# Organizational Health Predictor

Predicts whether each team in an organization has a healthy workplace or not, using an employee survey about how work gets done, and shows which friction to fix first.

> Educational project. It looks at teams, never at individual employees.

## Problem description

_Coming in the next step._

## Dataset

[2024 Public Service Employee Survey](https://open.canada.ca/data/en/dataset/7f625e97-9d02-4c12-a756-1ddebb50e69f) (Treasury Board of Canada Secretariat). [186,635 employees in 93 federal departments and agencies](https://www.canada.ca/en/treasury-board-secretariat/services/innovation/public-service-employee-survey/2024-25.html) answered it, a response rate of 50.5%. The published data has no individual answers, only the results of each unit.

Contains information licensed under the [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada).

### Files

The full results file has 12 million rows (912 MB), which is too big for GitHub. [`download_data.py`](download_data.py) keeps only the 2024 results for all employees and saves three small files, which are committed in [`data/`](data):

| File | One row is | Rows |
|---|---|---|
| [`pses_2024.csv.gz`](data/pses_2024.csv.gz) | the result of one question in one unit | 885,960 |
| [`units.csv`](data/units.csv) | the name of a unit | 4,511 |
| [`questions.csv`](data/questions.csv) | the wording of a question | 205 |

You don't need to download anything to run the project. To create the files again (about 20 seconds, 100 MB download, needs [uv](https://docs.astral.sh/uv/getting-started/installation/)):

```bash
uv run python download_data.py
```

### Columns

| Column | Meaning |
|---|---|
| `LEVEL1ID` | Department or agency |
| `LEVEL2ID` to `LEVEL5ID` | Smaller and smaller units inside the department. `0` means the row is about the larger unit as a whole |
| `QUESTION` | Question code, for example `Q81` |
| `answer1` | Percentage of people who chose the first answer |
| `SCORE100` | Average score from 0 to 100. Higher is always better |
| `ANSCOUNT` | Number of people who answered |

A value of `9999` means that there is no result to show.

For questions people can agree or disagree with, each answer is worth 0, 25, 50, 75 or 100 points, and `SCORE100` is the average. "Don't know" and "not applicable" are left out. In the friction questions (`Q19`), agreeing is bad, so a **high** score means **less** friction.

### Target

**`Q81`: "I would describe my workplace as being psychologically healthy."** A team is unhealthy if its score is below 50.

### Features

| Topic | Question | Wording |
|---|---|---|
| **Friction** | | _I feel that the quality of my work suffers because of..._ |
| | `Q19a` | constantly changing priorities |
| | `Q19b` | too many approval stages |
| | `Q19c` | unreasonable deadlines |
| | `Q19d` | having to do the same or more work, but with fewer resources |
| | `Q19f` | overly complicated or unnecessary business processes |
| | `Q19g` | unreliable technology |
| **Workload** | `Q18` | I can complete my assigned workload during my regular working hours |
| | `Q07` | I have support at work to balance my work and personal life |
| **Clarity** | `Q10` | I have clear work objectives |
| | `Q36` | Essential information flows effectively from senior management to staff |
| **Having a say** | `Q14` | I have opportunities to provide input into decisions that affect my work |
| | `Q15` | I am encouraged to be innovative or to take initiative in my work |
| **Growth** | `Q09` | I receive meaningful recognition for work well done |
| | `Q05` | I get the training I need to do my job |
| | `Q43` | My department or agency does a good job of supporting employee career development |
| **Tools** | `Q01` | I have the tools, technology and equipment I need to do my job |
| **Leadership** | `Q31` | I am satisfied with the quality of supervision I receive |
| | `Q34` | I have confidence in the senior management of my department or agency |
| **Culture** | `Q39` | I feel that change is managed well in my department or agency |
| | `Q22` | In my work unit, individuals behave in a respectful manner |

Some questions are left out on purpose:

- **Stress and mental health** (`Q51`, `Q73` to `Q79`): too close to the target, so they would give away the answer.
- **Overall satisfaction with the department** (`Q54` to `Q56`): same reason.
- **Staff turnover** (`Q19e`): more a result of an unhealthy workplace than a cause that a leader can fix directly.
