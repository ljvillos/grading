from flask import Flask, render_template_string, request

app = Flask(__name__)

html_template = """
<!DOCTYPE html>
<html>
<head>
    <title>Grading System</title>
    <style>
    body {
        font-family: Verdana, sans-serif;
        letter-spacing: 1px;
        text-align: center;
        margin-top: 50px;
        background-color: #8fa7cf;
    }
    .container {
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 20px;
    }
    form, .results {
        background: white;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
        width: 100%;
        max-width: 900px;
    }
    form {
        text-align: left;
    }
    .section {
        margin: 20px 0;
    }
    .section h2 {
        color: #1d2733;
    }
    .inputs {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
        gap: 10px;
    }
    input {
        padding: 6px;
        width: 100%;
        max-width: 180px;
        border: 1px solid #aaa;
        border-radius: 12px;
        box-sizing: border-box;
    }
    button {
        margin-top: 15px;
        padding: 10px 20px;
        font-size: 16px;
        cursor: pointer;
        border: none;
        border-radius: 20px;
        background-color: #0f203b;
        color: white;
        letter-spacing: 1px;
        transition: background-color 0.3s ease;
    }
    button:hover {
        background-color: #0f66c2;
    }
    .results {
        text-align: left;
    }
    .results h2 {
        color: #1d2733;
        margin-bottom: 20px;
    }
    .achieved {
        color: green;
        font-weight: bold;
    }
    .not-achieved {
        color: red;
        font-weight: bold;
    }
    table {
        width: 100%;
        border-collapse: collapse;
        margin-bottom: 20px;
    }
    th, td {
        border: 1px solid #aaa;
        padding: 8px;
        text-align: center;
    }
    th {
        background-color: #f2f2f2;
    }
    </style>
</head>
<body>
    <h1>Grading System</h1>
    <div class="container">
        <form method="POST">

            <div class="section">
                <h2>Prelim</h2>
                <div class="inputs">
                    <input type="number" name="prelim_abs" placeholder="Prelim Absences" required min="0">
                    <input type="number" name="prelim_exam" placeholder="Prelim Exam Grade" required min="0" max="100">
                    <input type="number" name="prelim_req" placeholder="Prelim Requirements Grade" required min="0" max="100">
                    <input type="number" name="prelim_quiz" placeholder="Prelim Quizzes Grade" required min="0" max="100">
                    <input type="number" name="prelim_rec" placeholder="Prelim Recitation Grade" required min="0" max="100">
                </div>
            </div>

            <div class="section">
                <h2>Midterm</h2>
                <div class="inputs">
                    <input type="number" name="midterm_abs" placeholder="Midterm Absences" required min="0">
                    <input type="number" name="midterm_exam" placeholder="Midterm Exam Grade" required min="0" max="100">
                    <input type="number" name="midterm_req" placeholder="Midterm Requirements Grade" required min="0" max="100">
                    <input type="number" name="midterm_quiz" placeholder="Midterm Quizzes Grade" required min="0" max="100">
                    <input type="number" name="midterm_rec" placeholder="Midterm Recitation Grade" required min="0" max="100">
                </div>
            </div>

            <div class="section">
                <h2>Final</h2>
                <div class="inputs">
                    <input type="number" name="final_abs" placeholder="Final Absences" required min="0">
                    <input type="number" name="final_exam" placeholder="Final Exam Grade" required min="0" max="100">
                    <input type="number" name="final_req" placeholder="Final Requirements Grade" required min="0" max="100">
                    <input type="number" name="final_quiz" placeholder="Final Quizzes Grade" required min="0" max="100">
                    <input type="number" name="final_rec" placeholder="Final Recitation Grade" required min="0" max="100">
                </div>
            </div>

            <button type="submit">Calculate</button>
        </form>

        {% if results %}
        <div class="results">
            <h2>Results</h2>
            <table>
                <tr><th>Term</th><th>Grade</th></tr>
                <tr><td>Prelim</td><td>{{ results.prelim }}</td></tr>
                <tr><td>Midterm</td><td>{{ results.midterm }}</td></tr>
                <tr><td>Final</td><td>{{ results.final }}</td></tr>
                <tr><th>Overall</th><th>{{ results.average }}</th></tr>
            </table>
            <h2>Status: {{ results.status }}</h2>

            <h2>Required Grades</h2>
            <table>
                <tr><th>Target</th><th>Required Midterm</th><th>Required Final</th></tr>
                {% for key, val in results.required.items() %}
                <tr>
                    <td>{{ key }}</td>
                    <td class="{{ 'achieved' if val.midterm_status == 'Achieved' else 'not-achieved' }}">{{ val.midterm }}</td>
                    <td class="{{ 'achieved' if val.final_status == 'Achieved' else 'not-achieved' }}">{{ val.final }}</td>
                </tr>
                {% endfor %}
            </table>
        </div>
        {% endif %}
    </div>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def grade_calculator():
    results = None

    if request.method == "POST":

        #attendance calculation
        def calculate_attendance(absences):
            if absences == 1:
                return 90
            elif absences == 2:
                return 80
            elif absences == 3:
                return 70
            else:
                return 100

        #grade calculation per term
        def compute_term(exam, quiz, req, rec, attendance):
            class_standing = (quiz * 0.4) + (req * 0.3) + (rec * 0.3)
            term_grade = (exam * 0.6) + (attendance * 0.1) + (class_standing * 0.3)
            return "FAILED" if term_grade < 75 else round(term_grade, 2)

        #total absences
        prelim_abs = int(request.form["prelim_abs"])
        midterm_abs = int(request.form["midterm_abs"])
        final_abs = int(request.form["final_abs"])

        total_absences = prelim_abs + midterm_abs + final_abs

        if total_absences >= 4:
            prelim = midterm = final = "FAILED"
            overall = "FAILED"
            status = "FAILED due to absences."
        else:
            #attendance calculation per term if not failed
            prelim_attendance = calculate_attendance(prelim_abs)
            midterm_attendance = calculate_attendance(midterm_abs)
            final_attendance = calculate_attendance(final_abs)

            #term grades
            prelim = compute_term(
                float(request.form["prelim_exam"]),
                float(request.form["prelim_quiz"]),
                float(request.form["prelim_req"]),
                float(request.form["prelim_rec"]),
                prelim_attendance
            )

            midterm = compute_term(
                float(request.form["midterm_exam"]),
                float(request.form["midterm_quiz"]),
                float(request.form["midterm_req"]),
                float(request.form["midterm_rec"]),
                midterm_attendance
            )

            final = compute_term(
                float(request.form["final_exam"]),
                float(request.form["final_quiz"]),
                float(request.form["final_req"]),
                float(request.form["final_rec"]),
                final_attendance
            )

            #check if any term failed
            if "FAILED" in (prelim, midterm, final):
                overall = "FAILED"
                status = "FAILED"
            else:
                overall = round((0.2 * prelim) + (0.3 * midterm) + (0.5 * final), 2)
                status = "PASSED" if overall >= 75 else "FAILED"

        #calculation for required grades
        def required_grades(prelim, midterm, final, target):
            if "FAILED" in (prelim, midterm, final):
                return {"midterm": "-", "final": "-", "midterm_status": "Not Possible", "final_status": " ible"}

            req_midterm = (target - (0.2 * prelim + 0.5 * final)) / 0.3
            if req_midterm < 0:
                req_midterm = 0
            elif req_midterm > 100:
                req_midterm = "Not Possible ❌"
            else:
                req_midterm = round(req_midterm, 2)
            midterm_status = "Achieved" if isinstance(req_midterm, (int, float)) and midterm >= req_midterm else "Not Achieved"

            req_final = (target - (0.2 * prelim + 0.3 * midterm)) / 0.5
            if req_final < 0:
                req_final = 0
            elif req_final > 100:
                req_final = "Not Possible ❌"
            else:
                req_final = round(req_final, 2)
            final_status = "Achieved" if isinstance(req_final, (int, float)) and final >= req_final else "Not Achieved"

            return {
                "midterm": req_midterm,
                "final": req_final,
                "midterm_status": midterm_status,
                "final_status": final_status
            }

        required = {
            "Pass (75)": required_grades(prelim, midterm, final, 75),
            "Dean's Lister (90)": required_grades(prelim, midterm, final, 90)
        }

        results = {
            "prelim": prelim,
            "midterm": midterm,
            "final": final,
            "average": overall,
            "status": status,
            "required": required
        }

    return render_template_string(html_template, results=results)



if __name__ == "__main__":
    app.run(debug=True)
