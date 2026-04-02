#!/usr/bin/env python3
"""
CSC410 Assignment 1 - SAT and SMT.
Problem 3: Solving Hidato with a SMT Solver.
by Victor Nicolet, Logan Murphy
"""
# You cannot import any other modules. Put all your helper functions in this file
# You cannot use Bool from z3, only these functions
from z3 import Solver, Int, Xor, And, Or, Not, BoolRef, ArithRef
from itertools import combinations
from typing import *
from time import time
import sys

# ================================================================================
#  ⚠️ Do not modify above!
# ================================================================================


def solve(grid: List[List[Union[str, int]]]) -> List[List[Union[str, int]]]:
    """
    This function solves the Hidato puzzle with the initial configuration stored in grid.
    You should ouput a grid in the same format, but where all the '-' have been replaced
    by numbers.
    """
    # solve the Hidato puzzle using Z3. grid[i][j] is either "-", "*" or an integer.
    # You must use SMT. The import forces you to use integers (Int(..))
    # IMPORTANT:
    # - You are not allowed to create more variables than there are cells on the grid.
    # - Your python code should be at most O(n^4) where n is the length of the longest
    # side of the grid.

    # Return the completed grid if a solution exists. Otherwise, return None.
    # raise Exception("Solve function not implemented.")

    n = len(grid)
    m = len(grid[0]) if n > 0 else 0

    if n == 0 or m == 0:
        return None

    # 创建变量字典（只为非*单元格创建变量）
    vars_dict = {}
    blank_cells = []
    fixed_cells = []

    # 扫描网格并统计信息
    for i in range(n):
        for j in range(m):
            cell = grid[i][j]
            if cell != '*':  # 非阻挡单元格
                vars_dict[(i, j)] = Int(f'cell_{i}_{j}')
                if cell == '-':
                    blank_cells.append((i, j))
                else:
                    fixed_cells.append((i, j))

    # 如果没有非*单元格，直接返回原网格
    if not vars_dict:
        return grid

    # 计算最大数字（等于非*单元格的数量）
    total_cells = len(vars_dict)
    max_num = total_cells

    s = Solver()
    all_vars = list(vars_dict.values())

    # 1. 数字范围约束：所有数字在1到max_num之间
    for var in all_vars:
        s.add(var >= 1)
        s.add(var <= max_num)

    # 2. 唯一性约束：所有数字必须不同
    for var1, var2 in combinations(all_vars, 2):
        s.add(var1 != var2)

    # 3. 固定值约束：已给出的数字保持不变
    for i, j in fixed_cells:
        s.add(vars_dict[(i, j)] == int(grid[i][j]))

    # 4. 连续性约束：定义8个相邻方向
    directions = [(-1, -1), (-1, 0), (-1, 1),
                  (0, -1), (0, 1),
                  (1, -1), (1, 0), (1, 1)]

    # 为每个数字k添加连续性约束
    for k in range(1, max_num + 1):
        possible_assignments = []

        for (i, j), var in vars_dict.items():
            # 找出所有有效的邻居单元格
            neighbors = []
            for di, dj in directions:
                ni, nj = i + di, j + dj
                if 0 <= ni < n and 0 <= nj < m and (ni, nj) in vars_dict:
                    neighbors.append(vars_dict[(ni, nj)])

            constraints = []

            if k == 1:  # 数字1：必须有后继，不能有前驱
                if k < max_num and neighbors:
                    # 必须有一个邻居是2
                    has_successor = Or([nbr == 2 for nbr in neighbors])
                    constraints.append(has_successor)

            elif k == max_num:  # 最大数字：必须有前驱，不能有后继
                if neighbors:
                    # 必须有一个邻居是max_num-1
                    has_predecessor = Or([nbr == max_num - 1 for nbr in neighbors])
                    constraints.append(has_predecessor)

            else:  # 中间数字：必须同时有前驱和后继
                if neighbors:
                    has_predecessor = Or([nbr == k - 1 for nbr in neighbors])
                    has_successor = Or([nbr == k + 1 for nbr in neighbors])
                    constraints.extend([has_predecessor, has_successor])

            # 如果这个单元格被赋值为k，它必须满足所有连续性约束
            if constraints:
                possible_assignments.append(And(var == k, *constraints))
            else:
                # 如果没有邻居，这个单元格不能是k（除非是单单元格网格）
                if not neighbors and total_cells > 1:
                    possible_assignments.append(Not(var == k))

        # 数字k必须出现在某个满足连续性约束的单元格中
        if possible_assignments:
            s.add(Or(possible_assignments))
        elif k <= max_num:  # 如果k应该存在但没有可能的位置，问题无解
            s.add(False)
            break

    # 5. 检查求解（使用字符串比较避免sat常量）
    result = s.check()
    if str(result) == "sat":
        model = s.model()
        result_grid = []
        for i in range(n):
            result_row = []
            for j in range(m):
                if grid[i][j] == '*':
                    result_row.append('*')
                elif grid[i][j] == '-':
                    var_value = model[vars_dict[(i, j)]].as_long()
                    result_row.append(var_value)
                else:
                    result_row.append(int(grid[i][j]))
            result_grid.append(result_row)
        return result_grid
    else:
        return None


# ================================================================================
#  ⚠️ Do not modify below!
# ================================================================================

def check(raw_grid: List[List[str]]) -> List[List[Union[str, int]]]:
    """
    Check that the grid is well defined.
    It return a grid with integers or the strings "*" or "-",
    or None if the grid is not well dfined.
    """
    n = len(raw_grid)
    assert n > 1
    m = len(raw_grid[0])
    assert m > 1

    grid = []
    # Compute min and max in the grid
    max_value = 1
    min_value = 1
    # Compute the number of blocked cells
    blocked_cells = 0
    for i in range(n):
        grid.append([])
        if not len(raw_grid[i]) == m:
            print(
                f"Line {i+1} has only {len(raw_grid[i])} cells, it should have {m}.")
            return None

        for j, elt in enumerate(raw_grid[i]):
            if elt == '*':
                blocked_cells += 1
                grid[i].append(elt)
            elif elt == '-':
                grid[i].append(elt)
            else:
                try:
                    value = int(elt)
                    max_value = max(value, max_value)
                    min_value = min(value, min_value)
                    grid[i].append(int(elt))
                except:
                    print(
                        f"Cell {i+1},{j+1} is {elt}: this is not the right format.")
                    return None

    # Check the min and max values w.r.t to then number of blocked cells
    if min_value < 1:
        print("The smallest value allowed, which is 1, should appear on the grid.")
        return None

    largest_value_allowed = (n * m - blocked_cells)
    if max_value != largest_value_allowed:
        print(
            f"The largest value should be {largest_value_allowed}, but the max value on the grid is {max_value}.")
        return None

    return grid


def print_solution(grid: List[List[Union[str, int]]]) -> None:
    for line in grid:
        if '-' not in line:
            print(" ".join([f"{str(x):>3s}" for x in line]))
        else:
            print("Solution incomplete!")
            break


def main(argv: List[str]) -> None:
    if len(argv) < 2:
        print("Usage: python3 q2.py INPUT_FILE")
        print("\tHint: test_input contains valid input files for Hidato.")
        print("\tThe inputs that are unsat are suffixed _unsat.txt, the others are sat.")
        exit(1)

    raw_grid = []
    with open(argv[1], 'r') as input_grid:
        for line in input_grid.readlines():
            if not line.startswith("#"):
                raw_grid.append(line.strip().split())

        grid = check(raw_grid)
        if grid:
            # Call the encoding function on the input.
            start = time()
            solution = solve(grid)
            elapsed = time() - start
            if solution:
                print_solution(solution)

            print(f"ELAPSED: {elapsed: 4.4f} seconds.")

            exit(0)
        else:
            # Grid is none: this means there is no solution!
            print("The input file does not define a valid problem.")
            exit(1)


if __name__ == '__main__':
    main(sys.argv)
