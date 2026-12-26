# Organizational Health Predictor

Predicts whether each team in an organization has a healthy workplace or not, using an employee survey about how work gets done, and shows which friction to fix first.

> Educational project. It looks at teams, never at individual employees.

## Problem description

### Why it matters

In a psychologically healthy workplace, people feel respected and supported, and the work doesn't harm their mental health. It also seems to go together with good results: in a [study of 1,782 listed US companies](https://wellbeing.hmc.ox.ac.uk/papers/2304-workplace-wellbeing-and-firm-performance), those whose employees felt better at work also tended to be more profitable. That doesn't prove that one causes the other, but it is a good reason to spot problems early.

### The problem today

**An average hides the teams that struggle.** In Canada's 2024 Public Service Employee Survey, the public service as a whole scored 61 out of 100 for psychological health. But the scores of single teams go from 12 to 97, and about one team in nine is below 50.

**It is hard to know where to start.** The survey has 205 questions and sub-questions. A leader who gets all those results still has to work out which teams need help and what to change first.

### The goal

Use 25 survey scores and four facts about a team to answer two questions:

1. **Is its workplace likely to be unhealthy?** The model answers this one.
2. **Which friction should be fixed first?** Friction is anything that makes it harder to do good work, such as unreliable technology. A simple comparison with other teams answers this one.

### An example

This is a real team of about 40 people from the survey. All scores go from 0 to 100, and higher is always better. The table shows 5 of its 25 survey scores:

| Question | This team | Typical team |
|---|---|---|
| Overly complicated processes | **27** | 45 |
| Constantly changing priorities | 31 | 47 |
| Unreliable technology | 43 | 58 |
| Clear work objectives | 66 | 74 |
| Respectful behaviour | 73 | 84 |

The model reads all 25 scores and the four facts about the team, and estimates the risk that the workplace is unhealthy. The friction to fix first is **complicated processes**, because that is where the team is furthest behind a typical team (18 points). In the survey, this team rated its psychological health at 42, so it really was unhealthy by our definition.

### How it is used

The users are an HR team or the head of a department.

1. Everyone on a team answers the 25 questions. HR averages the answers to each question, which gives the team 25 scores from 0 to 100.
2. HR adds four facts about the team: its type of work, its region, the size of its department, and whether it is an executive office.
3. HR sends all of this to the prediction service (`POST /predict`), one request per team. The service doesn't need the team's name.
4. The service returns the risk, a yes/no flag and the friction to fix first.
5. If the team is flagged, HR offers help with that one friction.
6. The team answers the same questions again three months later, to see if things got better.

Some first steps to try. These are suggestions, not something the model learned:

| Friction to fix first | A first step to try |
|---|---|
| Changing priorities | Freeze the priorities for a month, and let only one person change them |
| Too many approval stages | Remove one approval step |
| Unreasonable deadlines | Ask the team for an estimate before promising a date |
| Fewer resources | Drop or delay some work, or add people |
| Complicated processes | Pick the process that wastes the most time and cut the steps nobody needs |
| Unreliable technology | Fix the one tool that wastes the most time |

**Why not just ask people if their workplace is healthy?** That gives a score, but not a reason. The 25 questions are about things a leader can change, so they show the risk and also where to start.

### What it should not be used for

- **Ranking teams or judging managers.** A flag is an offer of help, not a bad grade.
- **Looking at individuals.** The data only has results for groups of about 10 people or more, so the model can't say anything about one person.
- **Proving causes.** The model finds patterns. It can't promise that fixing a friction will make a team healthy, which is why the team is asked again later.
- **Other organizations, without checking first.** It learned from the Canadian federal public service. Another organization should test it on its own teams.

### Type of problem

Binary classification. One row is one team, which means the smallest unit that has a published result. There are 2,764 teams, and the target is `1` for an unhealthy workplace and `0` for a healthy one.

**How we define "unhealthy".** Each team has a score from 0 to 100 for how strongly its people agree that their workplace is psychologically healthy. We call a team unhealthy if it scores **below 50**. That is the neutral point, so below it, people lean towards disagreeing.

We also considered higher cutoffs:

| Cutoff | 50 | 55 | 60 | 63 | 70 |
|---|---|---|---|---|---|
| Teams called unhealthy | **11%** | 20% | 37% | 49% | 77% |

A cutoff of 63 would balance the two classes, but it would call half of all teams unhealthy, and nobody would know who needs help first. At 50, there are 310 unhealthy teams (11%).

### How success is measured

With only 11% unhealthy teams, accuracy is misleading: calling every team healthy would be right 89% of the time and help nobody. We use these instead:

- **ROC AUC** to compare models. It shows how well a model puts unhealthy teams above healthy ones.
- **Recall:** how many of the unhealthy teams we find. This matters most, because a missed team gets no help.
- **Precision:** how many of the flagged teams are really unhealthy. If it is too low, HR spends its time on teams that are fine.

**Baseline to beat:** picking teams at random has a ROC AUC of 0.5 and a precision of 11%.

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

**`Q81`: "I would describe my workplace as being psychologically healthy."** A team is unhealthy if its score is below 50 ([why 50](#type-of-problem)).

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
| | `Q45` | I believe I have opportunities for promotion within my department or agency, given my education, skills and experience |
| **Tools** | `Q01` | I have the tools, technology and equipment I need to do my job |
| **Leadership** | `Q31` | I am satisfied with the quality of supervision I receive |
| | `Q27` | I receive useful feedback from my immediate supervisor on my job performance |
| | `Q30` | My immediate supervisor supports the use of flexible work hours |
| | `Q34` | I have confidence in the senior management of my department or agency |
| **Culture** | `Q39` | I feel that change is managed well in my department or agency |
| | `Q22` | In my work unit, individuals behave in a respectful manner |
| | `Q20` | I am satisfied with how interpersonal issues are resolved in my work unit |
| | `Q42` | I feel I can initiate a formal recourse process (e.g., grievance, complaint, appeal) without fear of reprisal |

Some questions are left out on purpose:

- **Stress and mental health** (`Q51`, `Q73` to `Q79`): too close to the target, so they would give away the answer.
- **Overall satisfaction with the department** (`Q54` to `Q56`): same reason.
- **Staff turnover** (`Q19e`): more a result of an unhealthy workplace than a cause that a leader can fix directly.
