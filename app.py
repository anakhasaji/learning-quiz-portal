from flask import Flask, render_template, request, redirect, url_for, session
import json, os

app = Flask(__name__)
app.secret_key = "secret123"  # Needed for session handling

# Load course & quiz data
def load_json(filename):
    if os.path.exists(filename):
        with open(filename, "r") as f:
            return json.load(f)
    return []

courses = load_json("courses.json")
quizzes = load_json("quizzes.json")

# -------- LOGIN PAGE --------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        # Dummy login check (you can replace with database check)
        if username == "admin" and password == "1234":
            session["user"] = username
            session["progress"] = {}  # Store quiz scores per course
            return redirect(url_for("home"))
        else:
            return render_template("login.html", error="Invalid credentials!")

    return render_template("login.html")


# -------- HOME PAGE (AFTER LOGIN) --------
@app.route("/home")
def home():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("index.html", username=session["user"])


# -------- COURSE LIST PAGE --------
@app.route("/courses")
def course_list():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("course.html", courses=courses)


# -------- COURSE DETAIL PAGE --------
@app.route("/course/<int:course_id>")
def course_detail(course_id):
    if "user" not in session:
        return redirect(url_for("login"))

    course = next((c for c in courses if c["id"] == course_id), None)
    if course:
        return render_template("course_detail.html", course=course)
    return "Course not found", 404


# -------- QUIZ PAGE --------
@app.route("/quiz/<int:course_id>", methods=["GET", "POST"])
def quiz(course_id):
    if "user" not in session:
        return redirect(url_for("login"))

    with open("quizzes.json", "r") as f:
        quizzes = json.load(f)
    
    quiz = next((q for q in quizzes if q["course_id"] == course_id), None)
    if not quiz:
        return "<h2>Quiz not found!</h2>"

    if request.method == "POST":
        score = 0
        total = len(quiz["questions"])
        for i, q in enumerate(quiz["questions"]):
            user_answer = request.form.get(f"q{i}")
            if user_answer == q["answer"]:
                score += 1

        # Save score in session
        if "progress" not in session:
            session["progress"] = {}
        session["progress"][str(course_id)] = {
            "score": score,
            "total": total
        }
        session.modified = True

        return render_template("quiz.html", quiz=quiz, submitted=True, score=score, total=total)

    return render_template("quiz.html", quiz=quiz, submitted=False)


# -------- PROGRESS PAGE --------
@app.route('/progress')
def progress():
    if "user" not in session:
        return redirect(url_for("login"))

    progress_data = session.get("progress", {})
    total_courses = len(courses)
    completed_courses = len(progress_data)

    # Calculate average and per-course score
    total_score = 0
    total_questions = 0
    course_scores = []

    for course in courses:
        cid = str(course["id"])
        if cid in progress_data:
            score = progress_data[cid]["score"]
            total = progress_data[cid]["total"]
            total_score += score
            total_questions += total
            course_scores.append({
                "name": course["title"],
                "score": score,
                "total": total
            })

    average_score = round((total_score / total_questions) * 100, 2) if total_questions > 0 else 0

    data = {
        "total_courses": total_courses,
        "completed_courses": completed_courses,
        "average_score": average_score,
        "course_scores": course_scores
    }

    return render_template("progress.html", data=data)



# -------- LOGOUT --------
@app.route("/logout")
def logout():
    session.pop("user", None)
    session.pop("progress", None)
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)
