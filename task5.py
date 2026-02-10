from flask import Flask, render_template, request, session, redirect, url_for
import json

app = Flask(__name__)
app.secret_key = "quiz_secret_key"

def load_questions():
    with open("questions.json", "r") as file:
        return json.load(file)["quiz"]

questions = load_questions()

@app.route("/", methods=["GET", "POST"])
def quiz_app():

    # ---------- RESET / FIRST LOAD ----------
    if request.args.get("reset") == "1":
        session.clear()
        return redirect(url_for("quiz_app"))

    if "page" not in session:
        session["page"] = "welcome"

    # ---------- START QUIZ ----------
    if request.method == "POST" and request.form.get("action") == "start":
        session["page"] = "quiz"
        session["q_index"] = 0
        session["score"] = 0
        session["feedback"] = None
        return redirect(url_for("quiz_app"))

    # ---------- QUIZ ----------
    if session["page"] == "quiz":
        q_index = session["q_index"]

        if request.method == "POST" and request.form.get("action") == "next":
            user_answer = request.form.get("answer", "").strip().lower()
            correct_answer = questions[q_index]["answer"].strip().lower()

            if user_answer == correct_answer:
                session["score"] += 1
                session["feedback"] = "Correct answer."
            else:
                session["feedback"] = (
                    "Incorrect. Correct answer: " + questions[q_index]["answer"]
                )

            session["q_index"] += 1

            if session["q_index"] >= len(questions):
                session["page"] = "result"

            return redirect(url_for("quiz_app"))

        feedback = session.pop("feedback", None)

        return render_template(
            "index.html",
            page="quiz",
            question=questions[q_index],
            qno=q_index + 1,
            total=len(questions),
            feedback=feedback
        )

    # ---------- RESULT ----------
    if session["page"] == "result":
        score = session["score"]
        total = len(questions)

        if score == total:
            performance = "Excellent performance"
        elif score >= total / 2:
            performance = "Good performance"
        else:
            performance = "Needs improvement"

        return render_template(
            "index.html",
            page="result",
            score=score,
            total=total,
            performance=performance
        )

    # ---------- WELCOME ----------
    return render_template("index.html", page="welcome")


if __name__ == "__main__":
    app.run(debug=True)
