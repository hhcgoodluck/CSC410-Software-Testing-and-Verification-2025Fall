from z3 import *
from itertools import combinations 


# Helper functions

def at_most_one(literals):
    clauses = []
    # There is no pair of literals such that both are true.
    for pair in combinations(literals, 2):
        clauses += [Or(Not(pair[0]), Not(pair[1]))]
    return clauses

def at_least_one(literals):
    # return single clause containing the disjunction of all literals
    return [Or(literals)]

def exactly_one(literals):
    return at_least_one(literals)+at_most_one(literals) 


# 5-queens

# x_i_j is true iff there is a queen at position [i][j]
x = [[Bool("x_%i_%i" % (i,j)) 
      for j in range(5)]  
       for i in range(5)]

s = Solver()

# Exactly one queen per row 
for i in range(5):
    s.add(exactly_one(x[i]))

# Exactly one queen per column

for j in range(5):
    # because literals are row-major ordered, 
    # we need to "collect" the indices associated to 
    # each column j 
    col = []
    for i in range(5):
        col += [x[i][j]]
    s.add(exactly_one(col))


# At most one queen per diagonal 

# i represents offset from the main diagonal
# i in 0,1,2,3
for i in range(4):
    # Four sets of diagonals 
    diag_1a, diag_1b, diag_2a, diag_2b = [], [], [], []
    
    # note that there is some redundancy as the constraints for
    # the "main diagonals" get duplicated, which is OK
    for j in range(5 - i):

        # 1-a: top left to bottom right, below the main
        # (0,0) -> (1,1) -> (2,2) -> (3,3) -> (4,4)
        # (1,0) -> (2,1) -> (3,2) -> (4,3)
        # (2,0) -> (3,1) -> (4,2) 
        # (3,0) -> (4,1)
        diag_1a += [x[i+j][j]] 
        
        # 1-b: bottom right to top left, above the main
        # (4,4) -> (3,3) -> (2,2) -> (1,1) -> (0,0)
        # (3,4) -> (2,3) -> (1,2) -> (0,1)
        # (2,4) -> (1,3) -> (0,2) 
        # (1,4) -> (0,3)
        diag_1b += [x[4-(i+j)][4-j]]

        # 2-a: top right to bottom left, below the main
        # (0,4) -> (1,3) -> (2,2) -> (3,1) -> (4,0)
        # (1,4) -> (2,3) -> (3,2) -> (4,1)
        # (2,4) -> (3,3) -> (4,2) 
        # (3,4) -> (4,3)
        diag_2a += [x[i+j][4-j]] 

        # 2-b: bottom left to top right, above the main 
        # (4,0) -> (3,1) -> (2,2) -> (1,3) -> (0,4)
        # (3,0) -> (2,1) -> (1,2) -> (0,3) 
        # (2,0) -> (1,1) -> (0,2)
        # (1,0) -> (0,1)
        diag_2b += [x[4-(i+j)][j]] 




    
    s.add(at_most_one(diag_1a))
    s.add(at_most_one(diag_1b))
    s.add(at_most_one(diag_2a))
    s.add(at_most_one(diag_2b))

if str(s.check()) == "sat":
    m = s.model()

    for i in range(5):
        line = ""
        for j in range(5):
            if m.evaluate(x[i][j]):
                line += "x "
            else:
                line += ". "
        print(line)