from flask import Flask, render_template, request
from simplex_solver import SimplexSolver

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    result = None

    if request.method == "POST":
        n = int(request.form["num_vars"])
        m = int(request.form["num_constraints"])

        objective = []
        for i in range(n):
            objective.append(float(request.form[f"obj_{i}"]))

        constraints = []
        for i in range(m):
            coeffs = []
            for j in range(n):
                coeffs.append(float(request.form[f"c_{i}_{j}"]))
            rhs = float(request.form[f"rhs_{i}"])
            constraints.append({"coeffs": coeffs, "rhs": rhs})

        solver = SimplexSolver(objective, constraints)
        result = solver.solve()

    return render_template("index.html", result=result)

if __name__ == "__main__":
    app.run()