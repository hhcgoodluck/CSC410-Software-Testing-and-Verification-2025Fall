from z3 import * 
from itertools import combinations


def solve_job_shop(alljobs, optimize=False):
    # set of variables : start time of task j of job i
    # I.e., integer variable x_i_j be the start time of task t_i_j, i.e., j'th task of job i
    # paired with task spec (machine, duration) so we can encode constraints more easily

    vars = [[ (Int("x_%i_%i" % (i,j)), task)
            for j, task in enumerate(job)]
                for i,job in enumerate(alljobs)]

    clauses = []

    # start times are positive:
    for job in vars:
        for task in job:
            # i.e., task[0] = x_job_task 
            clauses += [task[0] >= 0]

    # all tasks in a job are executed in order, sequentially
    for job in vars:
        for i, task in enumerate(job[:len(job)-1]):
            t0 = task[0] # start time of task
            d0 = task[1][1] # duration of task 
            # ensure this task finishes before the next one starts
            clauses += [t0 + d0 <= job[i+1][0]]

    # Tasks on each machine are executed sequentially
    # First, figure out the set of tasks to be executed on each machine
    machine_tasks = {}
    for job in vars:
        for task in job:
            # get the destination machine for this task
            dest_machine = task[1][0]
            if dest_machine in machine_tasks:
                machine_tasks[dest_machine] += [task]
            else:
                machine_tasks[dest_machine] = [task]
    
    # every pair of tasks on the machine are executed one at a time 

    for _, tasks in machine_tasks.items():
        for pair in combinations(tasks,2):
            # task 1 
            t0 = pair[0][0]
            d0 = pair[0][1][1]

            # task 2 
            t1 = pair[1][0]
            d1 = pair[1][1][1]

            # either t0 starts and finishes before t1 starts, or vice versa
            clauses += [Or(t0 + d0 <= t1, t1 + d1 <= t0)]

    if optimize:
        s = Optimize()
    else:  
        s = Solver()

    for c in clauses:
        s.add(c)

    if optimize:
        for job in vars:
            # minimize start time of each job
            s.minimize(job[len(job)-1][0])

    if s.check() == sat: 
        model = s.model()
        print(model)           


def well_formed(jobs):
    if not isinstance(jobs,list): return False 
    
    for job in jobs:
        if not isinstance(job,list) or job == []:
            return False 
        for task in job: 
            try: 
                machine_no, duration = task
                if machine_no < 0:
                    print("Tasks should be assigned to machines no > 0.")
                    return False
                if duration <= 0:
                    print("Tasks should have a duration larger than 0.")
                    return False
                break
            except TypeError:
                print("Tasks should be pairs (machine_no >= 0, duration > 0)")
                return False
    return True 


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python job_shop.py INPUT_FILE [o]")
        print("\tHint: test_input contains two valid input files.")
        print("\tAdd the o parameter to search for an optimal solution.")
        exit(1)

    _jobs = []
    with open(sys.argv[1], 'r') as input_grid:
        for line in input_grid.readlines():
            _jobs.append(eval(line))
    
    if well_formed(_jobs):
        if len(sys.argv) == 3 and sys.argv[2] == 'o':
            solve_job_shop(_jobs, True)
        else:
            solve_job_shop(_jobs)
    else:
        print("Input file does not define a well formed problem.")
        exit(1)