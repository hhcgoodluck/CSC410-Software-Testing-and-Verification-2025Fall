
from z3 import * 
from itertools import combinations 

# uninterpreted functions 
f = Function("f", IntSort(), IntSort()) # Int -> Int 
f2 = Function("f2", IntSort(), BoolSort()) # Int  -> Bool 


x = Int("x")
b = f2(f(x))  

# Variables: only one! An uninterpreted function from guestId to position -- both ints 

position = Function("pos", IntSort(), IntSort())

# people: Colin = 0, Emily = 1, Kate = 2, Fred = 3, Irene = 4
# positions: far left = 0, far right = 4
# (facing same direction as party members)

# re-express constraints 
#  Colin (0) not next to Kate (2)
#  pos(0) != pos(2) + 1 and pos(0) != pos(2) - 1

# even better, write a function notNextTo(i,j) = pos(i) != pos(j) + 1 /\ pos(i) != pos(j) - 1 

def not_next_to(x,y):
    next_to = Or(position(x) == position(y) - 1, position(x) == position(y) + 1)
    return Not(next_to)

def solve():
    s = Solver()
    # guests have to sit in positions between 0 and 4
    for i in range(5):
        s.add(position(i) >= 0)
        s.add(position(i) <= 4)
    
    # no two guests have same spot 
    for comb in combinations(range(5),2):
        s.add(position(comb[0]) != position(comb[1]))
    
    # seating constraints

    #  Colin (0) not next to Kate (2)
    s.add(not_next_to(0,2))

# Emily (1) not next to Fred (3) or Kate (2) 
    s.add(not_next_to(1,3))
    s.add(not_next_to(1,2))

# Neither Kate (2) nor Emily (1) are next to Irene (4)
    s.add(not_next_to(2,4))
    s.add(not_next_to(1,4))

# Fred (3) should be on Irene (4)'s left
    s.add(position(3) == position(4) - 1)

    if (s.check() == sat):
        print(s.model())
    else:
        print("unsat")

solve()