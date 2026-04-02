from z3 import Solver, Or, Not, Bool

# Create a solver
s = Solver()

# Define literals
x = Bool("x")
y = Bool("y")
z = Bool("z")

# Define CNF Clauses
c1 = Or([x,y,z])
c2 = Or([Not(x), Not(y)])
c3 = Or([Not(y),Not(z)])


# Add clauses to assertion stack
# Interpreted as conjunction -- so, 
# this assertion stack is now a CNF formula
s.add(c1,c2,c3)

# s.check( ) will determine if current 
# assertion stack is sat or unsat 

if str(s.check()) == 'sat':
    # if it is sat, get the
    # satisfying assingment (model)
    m = s.model()

    # see what each literal evaluates to
    # under this model
    print(m.evaluate(x))
    print(m.evaluate(y))  
    print(m.evaluate(z))
