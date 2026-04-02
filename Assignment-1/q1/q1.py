#!/usr/bin/env python3
"""
CSC410 Assignment 1 - SAT and SMT.
Problem 1: Encodings of At-Most-k
by Victor Nicolet, Logan Murphy
"""
# You cannot import any other modules. Put all your helper functions in this file
import time
from z3 import *
import itertools
import sys
from typing import *


# ================================================================================
# ⚠️ Do not modify above!
# Your task is to write the functions 'naive' and 'sequential_counter' below.
# If you want to write your own automated tests, you can import this file into
# another file.
# Good luck!
# ================================================================================

def naive(literals: List[BoolRef], k: int, c: int = 0) -> List[BoolRef]:
    """
    Design your naive encoding of the at-most-k constraint.
    You are not allowed to create new variables for this encoding.
    The function returns the list of clauses that encode the at-most-k contraint.
    NOTE:
    The parameter c can be used to store temporary information that needs to be
    passed onto the next call of sequential_counter (see the test_input function.)
    """
    clauses = []
    n = len(literals)

    # 边界情况处理
    if k < 0:
        # 如果k < 0，约束不可满足，返回矛盾子句（CNF形式）
        clauses.append(BoolVal(False))  # 直接添加False常量
        return clauses, c + 1

    if k >= n:
        # 如果k >= n，约束总是满足，返回空列表
        return clauses, c + 1

    # 朴素编码：对于所有k+1个变量的组合，确保至少有一个为False
    for combination in itertools.combinations(literals, k + 1):
        # 创建子句：该组合中至少有一个变量为False
        clause = [Not(lit) for lit in combination]
        clauses.append(Or(clause))

    # Replace this with your implementation
    # raise Exception("naive encoder not implemented.")

    return clauses, c + 1


def sequential_counter(literals: List[BoolRef], k: int, c: int = 0) -> List[BoolRef]:
    """
    Implement the sequential counter encoding of the at-most-k constraint.
    You have to create new variables for this encoding.
    The function returns the list of clauses that encode the at-most-k constraint.
    NOTE:
    The parameter c can be used to store temporary information that needs to be
    passed onto the next call of sequential_counter (see the test_input function).
    """
    clauses = []
    n = len(literals)

    # 边界情况处理
    if k < 0:
        clauses.append(BoolVal(False))
        return clauses, c + 1
    if k >= n:
        return clauses, c + 1
    if k == 0:
        for lit in literals:
            clauses.append(Not(lit))
        return clauses, c + 1

    # 创建辅助变量字典: a[(i, j)] 表示前i个变量中至少有j个为真
    a = {}
    for i in range(1, n):             # i从1到n-1
        for j in range(1, k + 1):     # j从1到k
            a[(i, j)] = Bool(f"a_{i + c}_{j}")

    # 约束1: 第一个变量 b1 (i=1) - a(1,1) ↔ b1 展开为CNF
    # a(1,1) → b1 和 b1 → a(1,1)
    if (1, 1) in a:
        clauses.append(Or(Not(a[(1, 1)]), literals[0]))  # a(1,1) → b1
        clauses.append(Or(Not(literals[0]), a[(1, 1)]))  # b1 → a(1,1)

    # 对于 j ≥ 2: ¬a(1,j) (前1个变量不可能有≥2个为真)
    for j in range(2, k + 1):
        if (1, j) in a:
            clauses.append(Not(a[(1, j)]))

    # 处理变量 b2 到 b_{n-1} (i从2到n-1)
    for i in range(2, n):
        # 约束2: a(i-1,1) → a(i,1)
        if (i - 1, 1) in a and (i, 1) in a:
            clauses.append(Or(Not(a[(i - 1, 1)]), a[(i, 1)]))

        # 约束3: a(i-1,j) → a(i,j) 对于 j ≥ 1
        for j in range(1, k + 1):
            if (i - 1, j) in a and (i, j) in a:
                clauses.append(Or(Not(a[(i - 1, j)]), a[(i, j)]))

        # 约束4: b_i → a(i,1)
        if (i, 1) in a:
            clauses.append(Or(Not(literals[i - 1]), a[(i, 1)]))

        # 约束5: b_i ∧ a(i-1,j-1) → a(i,j) 对于 j ≥ 2
        for j in range(2, k + 1):
            if (i - 1, j - 1) in a and (i, j) in a:
                # (b_i ∧ a(i-1,j-1)) → a(i,j) 等价于 ¬b_i ∨ ¬a(i-1,j-1) ∨ a(i,j)
                clauses.append(Or(Not(literals[i - 1]), Not(a[(i - 1, j - 1)]), a[(i, j)]))

        # 约束6: b_i → ¬a(i-1,k)
        if (i - 1, k) in a:
            clauses.append(Or(Not(literals[i - 1]), Not(a[(i - 1, k)])))

    # 处理最后一个变量 b_n
    # 对于b_n，我们不需要创建新的a(n,j)变量，但需要约束6
    if n >= 2 and (n - 1, k) in a:
        clauses.append(Or(Not(literals[n - 1]), Not(a[(n - 1, k)])))

    return clauses, c + 1

# ================================================================================
#  ⚠️ Do not modify below!
# ================================================================================

def test(encoding_function, n: int, k: int) -> None:
    """
    The following test_input encodes the constraint of having exactly k variables true by
    encoding at-most-k over (X_1, .., X_n) and at-least-k:
    - at-most-k is encoded by the encoding function given as argument.
    - at-least-k is encoded by encoding at-most-(n-k) on the negation of the variables.
    """
    X = []
    for i in range(n):
        X += [Bool("x_%d" % (i + 1))]
    s = Solver()
    at_most_k, c = encoding_function(X, k)
    # Parameter c returned in previous call is passed as argument in next call.
    # Use it if you need it - but you cannot modify this code.
    at_least_k, c = encoding_function([Not(x) for x in X], n - k, c)
    # Add all the clauses to the solver
    for clause in at_most_k + at_least_k:
        s.add(clause)
    # Should print sat
    start = time.time()
    resp = s.check()
    end = time.time()

    if str(resp) == "sat":
        m = s.model()
        count_true = 0
        for x in X:
            try:
                if m.evaluate(x):
                    count_true += 1
            except Z3Exception:
                pass
        if count_true == k:
            print("PASSED in %fs" % (end - start))
        else:
            print("FAILED")
    else:
        print("FAILED")


def usage():
    print("Usage: python3 q1.py E N K")
    print("      - E is 0 to use naive encoding or 1 to use sequential counter encoding.")
    print("      - K and N two integers such that N >= K > 2.")


def main(argv):
    if len(argv) < 4:
        usage()
        exit(1)
    e, n, k = int(argv[1]) == 0, int(argv[2]), int(argv[3])
    if not (n >= k > 2):
        usage()
        exit(1)
    if e:
        test(naive, n, k)
    else:
        test(sequential_counter, n, k)

if __name__ == "__main__":
    main(sys.argv)