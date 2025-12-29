
import pandas as pd
import pyfiglet
import random
import time
import sys
import select
from tabulate import tabulate
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas
from PyPDF2 import PdfReader, PdfWriter
import os
TIME_LIMIT = 60
QUESTIONS_PER_SECTION = 15
MARK_PER_QUESTION = 2

#for loading questions from excel
def load_questions(file_name):
    return pd.read_excel(file_name).to_dict(orient="records")

#user can attend one question for only 60secs then it moves to next question automatically or click enter to move
def timed_input(prompt, timeout):
    print(prompt, end="", flush=True)
    try:
        ready, _, _ = select.select([sys.stdin], [], [], timeout)
        if ready:
            return sys.stdin.readline().strip().upper()
        print()
        return None
    except Exception:
        start = time.time()
        ans = input().strip().upper()
        if time.time() - start > timeout:
            return None
        return ans

#displays questions
def ask_question(question, q_no):
    print(f"\nQuestion {q_no}")
    print(question["Question"])

    options = [["A", question["A"]], ["B", question["B"]], ["C", question["C"]], ["D", question["D"]],]
    print(tabulate(options, tablefmt="simple_grid"))

    answer = timed_input("Your answer (A/B/C/D): ", TIME_LIMIT)

    if answer is None:
        print("Time Limit exceeded!")
        return 0, True
    if answer == question["Answer"]:
        print("✅Correct")
        return MARK_PER_QUESTION, False
    print("❌Wrong")
    return 0, False

def conduct_test(questions):
    score = 0
    time_exceeded = 0
    selected = random.sample(questions, QUESTIONS_PER_SECTION)
    for i, q in enumerate(selected, 1):
        marks, timeout = ask_question(q, i)
        score += marks
        if timeout:
            time_exceeded += 1
    return score, time_exceeded

def generate_report(name, reg, scores, timeouts):
    TEMPLATE = "report_template.pdf"
    OVERLAY = "overlay.pdf"
    OUTPUT = "Interview_Report.pdf"

    width, height = landscape(A4)

    total_score = sum(scores.values())
    total_timeouts = sum(timeouts.values())

    if total_score < 15:
        remark = "Needs significant improvement"
    elif total_score <= 25:
        remark = "Average performance"
    else:
        remark = "Excellent performance"

    c = canvas.Canvas(OVERLAY, pagesize=landscape(A4))

    c.setFont("Helvetica-Bold", 36)
    c.drawCentredString(width / 2, 330, name)

    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(width / 2, 385, f"Register Number: {reg}")

    c.setFont("Helvetica-Bold", 13)
    y = 230
    for section in scores:
        text = f"{section}: {scores[section]}/30 | Time Exceeded: {timeouts[section]}"
        c.drawCentredString(width / 2, y, text) 
        y -= 25

    c.setFont("Helvetica-Bold", 15)
    c.drawCentredString(width / 2, 200, f"Total Score: {total_score}")
    c.drawCentredString(width / 2, 170, f"Total Time Exceeded: {total_timeouts}")

    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(width / 2, 135, f"Evaluator Remark: {remark}")
    c.save()

    template_pdf = PdfReader(TEMPLATE)
    overlay_pdf = PdfReader(OVERLAY)
    writer = PdfWriter()
    page = template_pdf.pages[0]
    page.merge_page(overlay_pdf.pages[0])
    writer.add_page(page)

    with open(OUTPUT, "wb") as f:
        writer.write(f)
    os.remove(OVERLAY)

def main():
    intro = pyfiglet.figlet_format("Interview Prep!", font="slant")
    print(intro)
    print("\t\t ---> CLI BASED INTERVIEW PRACTICE PLATFORM <---\n")

    print("Fill Your Details Before Begining the Test")
    name = input("Name: ")
    reg = input("Register number: ")

    print("\nChoose Test Mode:")
    print("1. Aptitude")
    print("2. Tech MCQs")
    print("3. HR/Psychometric")
    print("4. Mixed")

    choice = input("Enter choice: ")
    scores = {}
    timeouts = {}

    if choice == "1":
        scores["Aptitude"], timeouts["Aptitude"] = conduct_test(load_questions("aptitude.xlsx"))
    elif choice == "2":
        scores["Technical"], timeouts["Technical"] = conduct_test(load_questions("tech.xlsx"))
    elif choice == "3":
        scores["HR"], timeouts["HR"] = conduct_test(load_questions("hr.xlsx"))
    elif choice == "4":
        mixed = (load_questions("aptitude.xlsx") + load_questions("tech.xlsx") + load_questions("hr.xlsx"))
        scores["Mixed"], timeouts["Mixed"] = conduct_test(mixed)
    else:
        print("Invalid choice")
        return

    generate_report(name, reg, scores, timeouts)
    print("\nReport generated: Interview_Report.pdf")


if __name__ == "__main__":
    main()
