from flask import Flask, render_template, request
from simplex_solver import SimplexSolver

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        return render_template("index.html", show_form=False)

    stage = request.form.get("stage")

    # ---------------- STEP 1 ----------------
    if stage == "size":
        num_vars = int(request.form["num_vars"])
        num_constraints = int(request.form["num_constraints"])

        return render_template(
            "index.html",
            show_form=True,
            num_vars=num_vars,
            num_constraints=num_constraints
        )

    # ---------------- STEP 2 ----------------
    if stage == "solve":
        num_vars = int(request.form["num_vars"])
        num_constraints = int(request.form["num_constraints"])

        # Objective function
        objective = []
        for j in range(num_vars):
            objective.append(float(request.form[f"obj_{j}"]))

        # Constraints
        constraints = []
        for i in range(num_constraints):
            coeffs = []
            for j in range(num_vars):
                coeffs.append(float(request.form[f"c_{i}_{j}"]))
            rhs = float(request.form[f"rhs_{i}"])
            constraints.append({"coeffs": coeffs, "rhs": rhs})

        solver = SimplexSolver(objective, constraints)
        result = solver.solve()

        return render_template(
            "index.html",
            show_form=True,
            num_vars=num_vars,
            num_constraints=num_constraints,
            result=result
        )

    return "Invalid request"

if __name__ == "__main__":
    app.run(debug=True)
