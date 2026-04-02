from z3 import * 

# linear integer arithmetic


x = Int("x")

y = Int("y")

# Addition, subtraction
# Note type of expressions!
e1 = x + y 
e2 = x - y

# Multiplication by a constant 
e3 = 2*x  

comp = And([x <= y, x != y]) 

s = Solver()

s.add(comp)
if s.check() == sat: 
    m = s.model()
    print(m)