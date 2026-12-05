import re
from flask import (Flask, render_template, request, jsonify,
                   session, redirect, url_for)
from questions import PART1

app = Flask(__name__)
app.secret_key = "change-this-to-any-random-string"  # needed for session

RULES = ["Simp", "Conj", "MP", "MT", "HS", "DS", "CD", "Add",
         "DM", "Impl", "Equiv", "Exp", "Trans"]


def P(n, f):  # premise line
    return {"n": n, "f": f, "premise": True}


def S(n, f, rule, refs):  # derived line
    return {"n": n, "f": f, "rule": rule, "refs": refs}


# Answers live ONLY on the server, so students can't read them in page source.
PROBLEMS = [
    {"id": 1, "goal": "Y", "lines": [
        P(1, "X ∨ (Y ∧ Z)"), P(2, "¬X"),
        S(3, "Y ∧ Z", "DS", [1, 2]),
        S(4, "Y", "Simp", [3])]},
    {"id": 2, "goal": "X → Z", "lines": [
        P(1, "X ↔ Y"), P(2, "¬Z → ¬Y"),
        S(3, "(X → Y) ∧ (Y → X)", "Equiv", [1]),
        S(4, "X → Y", "Simp", [3]),
        S(5, "Y → Z", "Trans", [2]),
        S(6, "X → Z", "HS", [4, 5])]},
    {"id": 3, "goal": "R", "lines": [
        P(1, "¬(P ∨ Q)"), P(2, "P ∨ R"),
        S(3, "¬P ∧ ¬Q", "DM", [1]),
        S(4, "¬P", "Simp", [3]),
        S(5, "R", "DS", [2, 4])]},
    {"id": 4, "goal": "¬Q", "lines": [
        P(1, "(P ∧ Q) → R"), P(2, "¬R"), P(3, "P"),
        S(4, "P → (Q → R)", "Exp", [1]),
        S(5, "Q → R", "MP", [4, 3]),
        S(6, "¬Q", "MT", [5, 2])]},
    {"id": 5, "goal": "T → R", "lines": [
        P(1, "(P ∧ Q) → ¬T"), P(2, "P"), P(3, "S → R"), P(4, "Q ∨ S"),
        S(5, "P → (Q → ¬T)", "Exp", [1]),
        S(6, "Q → ¬T", "MP", [5, 2]),
        S(7, "(Q → ¬T) ∧ (S → R)", "Conj", [6, 3]),
        S(8, "¬T ∨ R", "CD", [7, 4]),
        S(9, "T → R", "Impl", [8])]},
]


def public_view():
    """Problems with the answers (rule/refs) stripped out."""
    out = []
    for p in PROBLEMS:
        lines = [{"n": l["n"], "f": l["f"], "premise": l.get("premise", False)}
                 for l in p["lines"]]
        out.append({"id": p["id"], "goal": p["goal"], "lines": lines})
    return out


@app.route("/", methods=["GET", "POST"])
def start():
    if request.method == "POST":
        session.clear()
        session["name"] = request.form.get("name", "").strip() or "Student"
        return redirect(url_for("part1"))
    return render_template("start.html")


@app.route("/part1", methods=["GET", "POST"])
def part1():
    if "name" not in session:
        return redirect(url_for("start"))
    if request.method == "POST":
        # radio inputs are named q1..q20, so request.form["q3"] is "A"/"B"/"C"
        score = sum(request.form.get(f"q{i}") == q["answer"]
                    for i, q in enumerate(PART1, 1))
        session["p1"] = score
        # remember what they picked so /review can show the mistakes
        session["p1_answers"] = {str(i): request.form.get(f"q{i}")
                                 for i in range(1, len(PART1) + 1)}
        return redirect(url_for("part2"))
    # answers are NOT sent to the page
    qs = [{k: v for k, v in q.items() if k != "answer"} for q in PART1]
    return render_template("part1.html", questions=qs)


@app.route("/part2")
def part2():
    if "p1" not in session:
        return redirect(url_for("start"))
    return render_template("part2.html", problems=public_view(), rules=RULES,
                           name=session["name"])


@app.route("/review")
def review():
    if "p1_answers" not in session:
        return redirect(url_for("start"))
    items = []
    for i, q in enumerate(PART1, 1):
        mine = session["p1_answers"].get(str(i))
        items.append({**q, "n": i, "mine": mine, "ok": mine == q["answer"]})
    return render_template("review.html", items=items, score=session["p1"],
                           total=len(PART1))


@app.route("/retake")
def retake():
    if "name" not in session:
        return redirect(url_for("start"))
    name = session["name"]
    session.clear()          # wipe old scores and answers, keep the name
    session["name"] = name
    return redirect(url_for("part1"))


@app.route("/result")
def result():
    if "p2" not in session:
        return redirect(url_for("start"))
    return render_template("result.html", name=session["name"],
                           p1=session["p1"], p1_total=len(PART1),
                           p2=session["p2"], p2_total=session["p2_total"])


@app.route("/api/part2/grade", methods=["POST"])
def grade():
    data = request.get_json()  # {"answers": {"1-3": {"rule": "DS", "refs": "1,2"}, ...}}
    answers = data.get("answers", {})
    results, correct, total = {}, 0, 0
    for p in PROBLEMS:
        for l in p["lines"]:
            if l.get("premise"):
                continue
            key = f'{p["id"]}-{l["n"]}'
            a = answers.get(key, {})
            refs = {int(x) for x in re.findall(r"\d+", a.get("refs", ""))}
            ok = a.get("rule") == l["rule"] and refs == set(l["refs"])
            results[key] = ok
            total += 1
            correct += ok
    session["p2"], session["p2_total"] = correct, total  # remember for /result
    return jsonify({"results": results, "score": correct, "total": total})


if __name__ == "__main__":
    app.run(debug=True)