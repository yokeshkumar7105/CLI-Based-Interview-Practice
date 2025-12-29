import os
import pandas as pd
from project import load_questions, generate_pdf


def test_load_questions(tmp_path):
    file = tmp_path / "questions.xlsx"

    df = pd.DataFrame([ 
        {
            "Question": "If A:B = 7:9, what is A + B?",
            "A": "13",
            "B": "20",
            "C": "16",
            "D": "63",
            "Answer": "C"
        }
    ])
    df.to_excel(file, index=False)

    questions = load_questions(file)

    assert len(questions) == 1
    assert questions[0]["Question"] == "If A:B = 7:9, what is A + B?"
    assert questions[0]["Answer"] == "C"


def test_generate_pdf_creates_file(tmp_path):
    os.chdir(tmp_path)

    scores = {"Aptitude": 24}
    timeouts = {"Aptitude": 2}

    generate_pdf("Test User", "CS50P123", scores, timeouts)

    assert any(file.endswith(".pdf") for file in os.listdir())
