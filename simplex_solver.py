class SimplexSolver:
    def __init__(self, objective, constraints):
        """
        objective: list of coefficients of objective function
                   example: [3, 2] for Z = 3x1 + 2x2

        constraints: list of dictionaries
                     example:
                     [
                         {"coeffs": [1, 1], "rhs": 4},
                         {"coeffs": [2, 1], "rhs": 5}
                     ]
        """
        self.objective = objective
        self.constraints = constraints
        self.num_vars = len(objective)
        self.num_constraints = len(constraints)

        self.tableau = []
        self.col_names = []
        self.basic_vars = []

    def build_initial_tableau(self):
        tableau = []

        for i, constraint in enumerate(self.constraints):
            row = constraint["coeffs"][:]

            # Add slack variables
            for j in range(self.num_constraints):
                row.append(1.0 if i == j else 0.0)

            # RHS
            row.append(float(constraint["rhs"]))
            tableau.append(row)

        # Objective row
        last_row = [-float(c) for c in self.objective]
        last_row += [0.0] * self.num_constraints
        last_row.append(0.0)
        tableau.append(last_row)

        self.tableau = tableau

        # Column names
        self.col_names = [f"x{i+1}" for i in range(self.num_vars)]
        self.col_names += [f"s{i+1}" for i in range(self.num_constraints)]
        self.col_names += ["RHS"]

        # Initial basic variables
        self.basic_vars = [f"s{i+1}" for i in range(self.num_constraints)]

    def copy_tableau(self):
        return [row[:] for row in self.tableau]

    def is_optimal(self):
        last_row = self.tableau[-1][:-1]
        return all(value >= 0 for value in last_row)

    def find_pivot_column(self):
        last_row = self.tableau[-1][:-1]
        min_value = min(last_row)
        if min_value >= 0:
            return -1
        return last_row.index(min_value)

    def find_pivot_row(self, pivot_col):
        min_ratio = float("inf")
        pivot_row = -1

        for i in range(len(self.tableau) - 1):
            element = self.tableau[i][pivot_col]
            if element > 0:
                ratio = self.tableau[i][-1] / element
                if ratio < min_ratio:
                    min_ratio = ratio
                    pivot_row = i

        return pivot_row

    def pivot(self, pivot_row, pivot_col):
        pivot_element = self.tableau[pivot_row][pivot_col]

        # Make pivot row unit row
        self.tableau[pivot_row] = [
            value / pivot_element for value in self.tableau[pivot_row]
        ]

        # Make other entries in pivot column zero
        for i in range(len(self.tableau)):
            if i != pivot_row:
                factor = self.tableau[i][pivot_col]
                self.tableau[i] = [
                    self.tableau[i][j] - factor * self.tableau[pivot_row][j]
                    for j in range(len(self.tableau[i]))
                ]

    def extract_solution(self):
        solution = {}

        # Only decision variables x1, x2, ...
        for j in range(self.num_vars):
            one_row = -1
            is_basic = True

            for i in range(self.num_constraints):
                value = self.tableau[i][j]
                if abs(value - 1.0) < 1e-9:
                    if one_row == -1:
                        one_row = i
                    else:
                        is_basic = False
                        break
                elif abs(value) > 1e-9:
                    is_basic = False
                    break

            if is_basic and one_row != -1:
                solution[self.col_names[j]] = self.tableau[one_row][-1]
            else:
                solution[self.col_names[j]] = 0.0

        return solution

    def solve(self):
        self.build_initial_tableau()

        steps = []
        step_number = 0

        # Save initial tableau
        steps.append({
            "step": step_number,
            "tableau": self.copy_tableau(),
            "basic_vars": self.basic_vars[:],
            "entering": None,
            "leaving": None,
            "pivot_element": None
        })

        while not self.is_optimal():
            pivot_col = self.find_pivot_column()
            if pivot_col == -1:
                break

            pivot_row = self.find_pivot_row(pivot_col)
            if pivot_row == -1:
                return {
                    "success": False,
                    "message": "The problem is unbounded.",
                    "steps": steps,
                    "col_names": self.col_names
                }

            entering_var = self.col_names[pivot_col]
            leaving_var = self.basic_vars[pivot_row]
            pivot_element = self.tableau[pivot_row][pivot_col]

            self.basic_vars[pivot_row] = entering_var
            self.pivot(pivot_row, pivot_col)

            step_number += 1
            steps.append({
                "step": step_number,
                "tableau": self.copy_tableau(),
                "basic_vars": self.basic_vars[:],
                "entering": entering_var,
                "leaving": leaving_var,
                "pivot_element": pivot_element
            })

        solution = self.extract_solution()
        optimal_value = self.tableau[-1][-1]

        return {
            "success": True,
            "message": "Optimal solution found.",
            "steps": steps,
            "solution": solution,
            "optimal_value": optimal_value,
            "col_names": self.col_names
        }


if __name__ == "__main__":
    # Example usage
    objective = [3, 2]
    constraints = [
        {"coeffs": [1, 1], "rhs": 4},
        {"coeffs": [2, 1], "rhs": 5}
    ]

    solver = SimplexSolver(objective, constraints)
    result = solver.solve()

    print(result["message"])

    if result["success"]:
        print("\nSteps:")
        for step_data in result["steps"]:
            print(f"\nStep {step_data['step']}")
            if step_data["entering"] is not None:
                print(f"Entering variable: {step_data['entering']}")
                print(f"Leaving variable: {step_data['leaving']}")
                print(f"Pivot element: {step_data['pivot_element']:.3f}")

            for row in step_data["tableau"]:
                print([round(x, 3) for x in row])

        print("\nSolution:")
        for var, value in result["solution"].items():
            print(f"{var} = {value:.3f}")

        print(f"Maximum Z = {result['optimal_value']:.3f}")