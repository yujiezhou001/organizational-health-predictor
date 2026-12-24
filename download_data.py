"""Download the 2024 Public Service Employee Survey and keep the part we need.

The full file has 12 million rows (100 MB to download, 912 MB unpacked), which is
too big for GitHub. This script keeps only the 2024 results for all employees and
saves three small files in data/:

- pses_2024.csv.gz  one row per unit and question
- units.csv         the name of each unit
- questions.csv     the wording of each question

No cleaning happens here. That is done in the notebook.

Usage: uv run python download_data.py
"""

import pandas as pd

BASE_URL = "https://www.canada.ca/content/dam/tbs-sct/documents/datasets/ses-2025"
RESULTS_URL = f"{BASE_URL}/main-principal.csv"
DOCUMENTATION_URL = (
    f"{BASE_URL}/2024%20PSES%20Supporting%20Documentation-"
    "Documents%20de%20r%C3%A9f%C3%A9rence%20du%20SAFF%202024.xlsx"
)

UNIT_COLUMNS = ["LEVEL1ID", "LEVEL2ID", "LEVEL3ID", "LEVEL4ID", "LEVEL5ID"]
COLUMNS = UNIT_COLUMNS + [
    "SURVEYR",
    "DEMCODE",
    "QUESTION",
    "answer1",
    "SCORE100",
    "ANSCOUNT",
]


def download_results():
    """Read the results in chunks, so the full file never has to fit in memory."""
    chunks = pd.read_csv(
        RESULTS_URL,
        usecols=COLUMNS,
        dtype={"DEMCODE": str, "QUESTION": str},
        chunksize=1_000_000,
        storage_options={"Accept-Encoding": "gzip"},
    )

    kept = []
    for chunk in chunks:
        # An empty DEMCODE means all employees, not one group such as supervisors
        all_employees = chunk["DEMCODE"].isna()
        kept.append(chunk[(chunk["SURVEYR"] == 2024) & all_employees])

    results = pd.concat(kept, ignore_index=True)
    results["QUESTION"] = results["QUESTION"].str.strip()
    return results.drop(columns=["SURVEYR", "DEMCODE"])


def download_documentation():
    """Read the unit names and the question wording from the documentation file."""
    sheets = pd.read_excel(
        DOCUMENTATION_URL,
        sheet_name=["LEVEL1ID_LEVEL5ID", "QUESTIONS"],
        dtype=str,
    )

    units = sheets["LEVEL1ID_LEVEL5ID"].dropna(subset=UNIT_COLUMNS)
    units = units[UNIT_COLUMNS + ["DESCRIP_E"]].rename(columns={"DESCRIP_E": "name"})
    units[UNIT_COLUMNS] = units[UNIT_COLUMNS].astype(int)
    units["name"] = units["name"].str.split().str.join(" ")

    questions = sheets["QUESTIONS"].iloc[:, :2]
    questions.columns = ["question", "text"]
    questions = questions.apply(lambda column: column.str.split().str.join(" "))
    questions["text"] = questions["text"].str.replace(
        r"^Question \w+\. ", "", regex=True
    )

    return units.drop_duplicates(UNIT_COLUMNS), questions.drop_duplicates("question")


if __name__ == "__main__":
    print("Downloading the unit names and questions...")
    units, questions = download_documentation()

    print("Downloading the results (100 MB)...")
    results = download_results()

    # Keep only the questions that appear in the 2024 results
    questions = questions[questions["question"].isin(results["QUESTION"])]

    results.to_csv("data/pses_2024.csv.gz", index=False)
    units.to_csv("data/units.csv", index=False)
    questions.to_csv("data/questions.csv", index=False)

    print(f"Saved {len(results):,} results, {len(units):,} units, {len(questions)} questions")
