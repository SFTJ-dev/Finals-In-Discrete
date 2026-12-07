# import Flask tools: Flask makes the app, render_template shows html files,
# request reads form data, redirect/url_for move to another page, session remembers the user
from flask import Flask, render_template, request, redirect, session, url_for

# create the web app
app = Flask(__name__)
# a secret key is needed so Flask can keep the session (the username and answers)
app.secret_key = "change-this-to-any-secret-text"

# letters shown in front of the 4 choices in Part 1
LETTERS = ["a", "b", "c", "d"]
# rules that appear in the dropdown of Part 2
RULES = ["MP", "MT", "HS", "DS", "Simp", "Conj", "Add", "CD", "DM", "Impl", "Equiv", "Trans", "Exp", "DN"]

# ---------- PART 1 DATA ----------
# each question has: the proof (with a ? line), the 4 options, and "answer" = position of the right option (0 = a, 1 = b ...)
PART1 = [
    {"proof": ["1. (A v B) →C",
               "2. ¬C                  /¬A",
               "3. ?                   1,2 MT",
               "4. ¬A ∧ ¬B             3 DM",
               "5. ¬A                  4 Simp"],
     "options": ["¬A v ¬B", "¬(A v B)", "A v B", "¬C → ¬(A v B)"],
     "answer": 1},
    {"proof": ["1. ¬S v T",
               "2. T→U                 /¬U → ¬S",
               "3. S → T               1 Impl",
               "4. ?                   2,3 HS",
               "5. ¬U → ¬S             4 Trans"],
     "options": ["¬(U→S)", "T→S", "S→U", "¬S→¬U"],
     "answer": 2},
    {"proof": ["1. (P ∧ Q) →R",
               "2. P",
               "3. ¬R                  /¬Q",
               "4. P → (Q → R)         1. Exp",
               "5. ?                   2,4 MP",
               "6. ¬Q                  3,5 MT"],
     "options": ["Q → R", "R → Q", "Q ∧ R", "¬Q → ¬R"],
     "answer": 0},
    {"proof": ["1. ¬(D ∧ E)",
               "2. D                   /¬E v F",
               "3. ?                   1 DM",
               "4. ¬¬D                 2 DN",
               "5. ¬E                  3,4 DS",
               "6. ¬E v F              5 ADD"],
     "options": ["¬D v ¬E", "E v F", "F → ¬E", "¬E v F"],
     "answer": 0},
    {"proof": ["1. P ↔ Q",
               "2. Q → R",
               "3. R → P               /P ↔ R",
               "4. (P → Q) ∧ (Q → P)   1 Equiv",
               "5. P → Q               4 Simp",
               "6. P → R               5,2 HS",
               "7. ?                   6,3 Conj",
               "8. P ↔ R               7 Equiv"],
     "options": ["(P → R) v (R → P)", "(P → R) ∧ (R → P)", "(R → P) ∧ (R → P)", "(P → R) v (P → R)"],
     "answer": 1},
]

# ---------- PART 2 DATA ----------
# each problem has: premises, conclusion, and steps
# a step is (the line, the line numbers it uses, the correct rule)
PART2 = [
    {"premises": ["X ∨ (Y ∧ Z)", "¬ X"], "conclusion": "Y",
     "steps": [("Y ∧ Z", "1,2", "DS"),
               ("Y", "3", "Simp")]},
    {"premises": ["X ↔ Y", "¬ Z  → ¬ Y"], "conclusion": "X → Z",
     "steps": [("(X → Y) ∧ (Y → X)", "1", "Equiv"),
               ("X → Y", "3", "Simp"),
               ("Y → Z", "2", "Trans"),
               ("X → Z", "4,5", "HS")]},
    {"premises": ["¬ (P ∨ Q)", "P ∨ R"], "conclusion": "R",
     "steps": [("¬ P ∧ ¬ Q", "1", "DM"),
               ("¬ P", "3", "Simp"),
               ("R", "2,4", "DS")]},
    {"premises": ["(P ∧ Q) → R", "¬ R", "P"], "conclusion": "¬ Q",
     "steps": [("P → (Q → R)", "1", "Exp"),
               ("Q → R", "4,3", "MP"),
               ("¬ Q", "5,2", "MT")]},
    {"premises": ["(P ∧ Q) → ¬ T", "P", "S → R", "Q ∨ S"], "conclusion": "T → R",
     "steps": [("P → (Q → ¬ T)", "1", "Exp"),
               ("Q → ¬ T", "5,2", "MP"),
               ("(Q → ¬ T) ∧ (S → R)", "6,3", "Conj"),
               ("¬ T ∨ R", "7,4", "CD"),
               ("T → R", "8", "Impl")]},
]


# checks the saved answers against the correct ones
def grade():
    p1_ok = []                                    # list of True/False, one per Part 1 question
    for i, q in enumerate(PART1):                 # go through every Part 1 question
        p1_ok.append(session["p1"][i] == q["answer"])   # True if the chosen option is the right one
    p2_ok = []                                    # list of lists, one True/False per Part 2 step
    for i, p in enumerate(PART2):                 # go through every Part 2 problem
        row = []                                  # results of this problem's steps
        for j, step in enumerate(p["steps"]):     # go through every step
            row.append(session["p2"][i][j] == step[2])  # True if the chosen rule is right
        p2_ok.append(row)                         # save this problem's results
    return p1_ok, p2_ok                           # give both results back


# home page: asks for the username
@app.route("/")
def home():
    return render_template("home.html")           # show home.html


# runs when the username form is sent
@app.route("/start", methods=["POST"])
def start():
    name = request.form.get("username", "").strip()   # read the username and remove extra spaces
    if name == "":                                # if nothing was typed...
        return redirect(url_for("home"))          # ...go back to the home page
    session.clear()                               # remove any old answers
    session["username"] = name                    # remember the username
    return redirect(url_for("exam"))              # go to the exam page


# exam page: shows Part 1 and Part 2
@app.route("/exam")
def exam():
    if "username" not in session:                 # nobody typed a username yet
        return redirect(url_for("home"))          # send them to the home page
    return render_template("exam.html", name=session["username"],
                           part1=PART1, part2=PART2, rules=RULES, letters=LETTERS)


# runs when the exam form is submitted
@app.route("/submit", methods=["POST"])
def submit():
    if "username" not in session:                 # safety check
        return redirect(url_for("home"))
    p1 = []                                       # chosen option for each Part 1 question
    for i in range(len(PART1)):                   # go through every Part 1 question
        value = request.form.get("q" + str(i))    # read the radio button (None if not answered)
        p1.append(int(value) if value is not None else None)  # save it as a number
    p2 = []                                       # chosen rules for each Part 2 problem
    for i, p in enumerate(PART2):                 # go through every Part 2 problem
        row = []                                  # chosen rules of this problem
        for j in range(len(p["steps"])):          # go through every step
            row.append(request.form.get("p" + str(i) + "_" + str(j), ""))  # read the dropdown
        p2.append(row)                            # save this problem's rules
    session["p1"] = p1                            # remember Part 1 answers
    session["p2"] = p2                            # remember Part 2 answers
    return redirect(url_for("result"))            # show the score


# result page: shows the score
@app.route("/result")
def result():
    if "p1" not in session:                       # exam was not taken yet
        return redirect(url_for("exam"))
    p1_ok, p2_ok = grade()                        # check the answers
    s1 = sum(p1_ok)                               # Part 1 score (True counts as 1)
    s2 = sum(sum(row) for row in p2_ok)           # Part 2 score
    t2 = sum(len(row) for row in p2_ok)           # total Part 2 steps
    return render_template("result.html", name=session["username"],
                           s1=s1, t1=len(PART1), s2=s2, t2=t2)


# review page: shows only the mistakes
@app.route("/review")
def review():
    if "p1" not in session:                       # exam was not taken yet
        return redirect(url_for("exam"))
    p1_ok, p2_ok = grade()                        # check the answers
    mistakes1 = []                                # wrong Part 1 questions
    for i, q in enumerate(PART1):
        if not p1_ok[i]:                          # only the wrong ones
            chosen = session["p1"][i]             # what the student picked
            if chosen is None:                    # nothing picked
                mine = "No answer"
            else:
                mine = LETTERS[chosen] + ". " + q["options"][chosen]
            right = LETTERS[q["answer"]] + ". " + q["options"][q["answer"]]   # the correct option
            mistakes1.append({"number": i + 1, "proof": q["proof"], "mine": mine, "right": right})
    mistakes2 = []                                # wrong Part 2 steps
    for i, p in enumerate(PART2):
        for j, step in enumerate(p["steps"]):
            if not p2_ok[i][j]:                   # only the wrong ones
                mine = session["p2"][i][j] or "No answer"   # the rule the student picked
                mistakes2.append({"number": i + 1, "line": len(p["premises"]) + j + 1,
                                  "formula": step[0], "mine": mine, "right": step[2]})
    return render_template("review.html", mistakes1=mistakes1, mistakes2=mistakes2)


# start the server when we run: python app.py
if __name__ == "__main__":
    app.run(debug=True)
