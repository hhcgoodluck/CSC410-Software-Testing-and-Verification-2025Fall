from z3 import *
from itertools import combinations

# given a list of integer values, assert that they are all pairwise distinct
def distinct(integers):
    clauses = []
    for pair in combinations(integers,2):
        clauses += [pair[0] != pair[1]]
    return clauses 

def solve(grid):
    # Rather than  x[i][j][k] : bool , which is true iff cell (i,j) has value k 
    # we use  k[i][j] : int , which is the value of cell (i,j)
    k = [[Int("k_%i_%i" % (i,j)) for j in range(9)] for i in range(9)]
    
    s = Solver()

    # Set of contraints #1: each cell has a value in the correct range
    for i in range(9):
        for j in range(9):
            s.add(1 <= k[i][j], k[i][j] <= 9)

    # Set of constraints #2: all values in each row are distinct
    for i in range(9):
            s.add(distinct(k[i]))

    # Set of constraints #3: all values in each column are distinct
    for j in range(9):
        col_cells = []
        for i in range(9):
            col_cells += [k[i][j]]
        s.add(distinct(col_cells))

    # Set of constraints #4: each value used exaclty once in each 3x3 grid.
    for x in range(3):
        for y in range(3):
            grid_cells = []
            for a in range(3):
                for b in range(3):
                    grid_cells += [ k[3 * x + a][3 * y + b] ]
            s.add(distinct(grid_cells))

    # Encode the input grid constraints
    for i in range(9):
        for j in range(9):
            if grid[i][j] > 0:
                s.add(k[i][j] == grid[i][j])
    if str(s.check()) == 'sat':
        return 'sat', s.model(), k
    else:
        return 'unsat', None, k

# ================================================================================
#  You do not need to modify anything below this line.
# ================================================================================

def print_solution(model, k):
    grid = []
    for i in range(9):
        grid.append([])
        for j in range(9):
            color = model.evaluate(k[i][j])
            grid[i].append(color)

    for line in grid:
        print(" ".join([str(x) for x in line]))

def well_formed_problem(grid):
    for line in grid:
        if len(line) != 9:
            print("One line has the wrong number of columns.")
            return False
        for cell in line:
            if cell < 0 or cell > 9:
                print("One cell is not in range 0-9.")
                return False
    return (len(grid) == 9)

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python sudoku.py INPUT_FILE\n\tHint: test_input contains two valid input files.")
        exit(1)

    _grid = []
    with open(sys.argv[1], 'r') as input_grid:
        # Each line is a line of the sudoku grid. We should have 9 lines of length 9
        for line in input_grid.readlines():
            _grid.append([int(x) for x in line.split(" ")])

        if well_formed_problem(_grid):
            # Call the encoding function on the input.
            result, model, k = solve(_grid)
            if result == 'sat':
                print_solution(model,k)
            else:
                print("unsat")
            exit(0)
        else:
            print("The input file is invalid.")
            print("It should have 9 lines.")
            print("Each line with 9 digits  (number between 0-9) separated by spaces.")
            exit(1)
