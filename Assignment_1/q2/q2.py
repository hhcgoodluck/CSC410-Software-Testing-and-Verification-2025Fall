#!/usr/bin/env python3
"""
CSC410 Assignment 1 - SAT and SMT.
Problem 2: Happy Assignments of Papers to Reviewers.
by Logan Murphy
"""
# You cannot import any other modules. Put all your helper functions in this file
## Do not import anything else!
from itertools import combinations
import json, time, sys
from z3 import *

# ================================================================================
#  ⚠️ Do not modify above!
# ================================================================================


## Helper functions can go here
def verify(paper_prefs: dict[int, list[int]], reviewer_prefs: dict[int, list[int]],
           assignment: list[tuple[int, int]]) -> bool:

    # 步骤1: 创建快速查找表
    paper_to_reviewer = {}
    reviewer_to_paper = {}

    for paper, reviewer in assignment:
        paper_to_reviewer[paper] = reviewer
        reviewer_to_paper[reviewer] = paper

    # 步骤2: 检查每个论文的分配是否存在更好的选择
    for paper, current_reviewer in assignment:
        # 获取该论文的偏好列表
        preferred_reviewers = paper_prefs[paper]

        # 找到当前审稿人在偏好列表中的位置
        current_rank = preferred_reviewers.index(current_reviewer)

        # 检查所有比当前审稿人更受偏好的审稿人
        for better_reviewer in preferred_reviewers[:current_rank]:
            # 获取这个更好审稿人当前分配的论文
            current_paper_of_better = reviewer_to_paper[better_reviewer]

            # 获取这个审稿人的偏好列表
            preferred_papers = reviewer_prefs[better_reviewer]

            # 检查审稿人是否更喜欢当前论文
            paper_rank = preferred_papers.index(paper)
            current_paper_rank = preferred_papers.index(current_paper_of_better)

            # 如果审稿人更喜欢当前论文（排名更靠前）
            if paper_rank < current_paper_rank:
                # 发现阻塞对：双方都更愿意交换，分配不快乐
                return False

    # 步骤3: 没有发现任何阻塞对，分配是 "快乐" 的
    return True


def solve(paper_prefs : dict[int,list[int]], reviewer_prefs : dict[int,list[int]]):
    # use Z3 as a SAT solver to find a happy assignment of reviewers to papers.
    # paper_pref[p] contains the list of preferred reviewers for paper p, most favoured (front) to least favoured (back).
    # reviewer_pref[r] similarly contains a preference list of papers for reviewer r
    # Return a happy assignment if one exists, i.e., a list of pairs [(i,j)...(k,l)] such that 
    # paper i is assigned to reviewer j, paper k to reviewer l, etc.  otherwise, return None.

    # replace this with your implementation
    # raise Exception("Solve function not implemented.")

    papers = sorted(paper_prefs.keys())
    reviewers = sorted(reviewer_prefs.keys())
    n = len(papers)

    if n == 0:
        return []
    if len(reviewers) != n:
        return None

    solver = Solver()
    assign = [[Bool(f"assign_{p}_{r}") for r in reviewers] for p in papers]

    # 约束1: 每个论文恰好分配一个审稿人
    for p in papers:
        # 至少分配一个审稿人
        solver.add(Or([assign[p][r] for r in reviewers]))

        # 至多分配一个审稿人
        for r1 in reviewers:
            for r2 in reviewers:
                if r1 < r2:
                    solver.add(Or(Not(assign[p][r1]), Not(assign[p][r2])))

        # 分配的审稿人必须在论文的偏好列表中
        for r in reviewers:
            if r not in paper_prefs[p]:
                solver.add(Not(assign[p][r]))

    # 约束2: 每个审稿人恰好分配一篇论文
    for r in reviewers:
        # 至少分配一篇论文
        solver.add(Or([assign[p][r] for p in papers]))

        # 至多分配一篇论文
        for p1 in papers:
            for p2 in papers:
                if p1 < p2:
                    solver.add(Or(Not(assign[p1][r]), Not(assign[p2][r])))

        # 分配的论文必须在审稿人的偏好列表中
        for p in papers:
            if p not in reviewer_prefs[r]:
                solver.add(Not(assign[p][r]))

    # 约束3: 稳定性约束 - 防止阻塞对
    for p in papers:
        p_pref = paper_prefs[p]  # 论文p的偏好列表

        # 情况1: 论文p可能分配给某个审稿人current_r
        for current_r_idx, current_r in enumerate(p_pref):
            # 但论文p其实有更喜欢的审稿人better_r（在current_r前面）
            for better_r_idx in range(current_r_idx):  # 所有比current_r更靠前的审稿人
                better_r = p_pref[better_r_idx]

                # 检查：确保论文p在better_r的偏好列表中
                if p not in reviewer_prefs[better_r]:
                    continue  # 如果better_r对p没有偏好，跳过

                # 检查：如果better_r被分配到比论文p更差的论文，就会形成阻塞对
                # 情况2: better_r可能被分配到某篇论文other_p
                for other_p in papers:
                    if other_p == p:  # 跳过p本身（如果better_r分配到p，不会形成阻塞对）
                        continue
                    if other_p not in reviewer_prefs[better_r]:  # 跳过better_r不喜欢的论文
                        continue

                    # 检查better_r对p和other_p的偏好
                    better_r_pref = reviewer_prefs[better_r]
                    p_rank = better_r_pref.index(p)  # p在better_r心中的排名
                    other_p_rank = better_r_pref.index(other_p)  # other_p在better_r心中的排名

                    # 如果better_r更喜欢p而不是other_p（p排名更靠前）
                    if p_rank < other_p_rank:
                        # 这就是我们要禁止的情况
                        # 禁止同时发生：p->current_r 且 other_p->better_r
                        blocking_pair = And(
                            assign[p][current_r],  # 论文p分配给了current_r
                            assign[other_p][better_r]    # 论文other_p分配给了better_r
                        )
                        solver.add(Not(blocking_pair))   # 禁止这种分配组合

    # 求解赋值结果
    if solver.check() == sat:
        model = solver.model()
        assignment = []

        for p in papers:
            for r in paper_prefs[p]:
                value = model.evaluate(assign[p][r])
                if value is not None and str(value) == "True":
                    assignment.append((p, r))
                    break

        return assignment

    return None

# ================================================================================
#  ⚠️ Do not modify below!
# ================================================================================


def usage():
    print("Usage: python3 q2.py <input>.json")
    print("      - <input>.json should contain two preference specifications of equal length (n papers, n reviewers). \nEach preference list must be a nonempty list of numbers from (0..n-1) without duplicates. \nLook under q2/examples for examples of valid inputs.")

def intify(pref):
    return {int(k): [int(v) for v in vs] for k, vs in pref.items()}

def valid_inputfile(inputfile):
    with open(inputfile, "r") as infile:
        data = json.load(infile)
        if not "paper_preferences" in data or not "reviewer_preferences" in data:
            return False 
        elif len(data["paper_preferences"]) != len(data["reviewer_preferences"]):
            return False 
        else: 
            paper_prefs = data["paper_preferences"]
            for (_, prefs) in paper_prefs.items():
                if prefs == [] or len(set(prefs)) != len(prefs): return False 
                valid_tokens = {str(i) for i in range(len(paper_prefs))}
                if not set(prefs).issubset(valid_tokens): return False 
    return True 

def main(argv):
    if len(argv) < 2:
        usage()
        exit(1)
    inputfile = (argv[1])
    if not valid_inputfile(inputfile):
        print("invalid input")
        usage()
        exit(1) 
    with open(inputfile, "r") as infile:
        specs = json.load(infile)
        start = time.time()
        paper_prefs = intify(specs["paper_preferences"])
        reviewer_prefs = intify(specs["reviewer_preferences"])
        result = solve(paper_prefs, reviewer_prefs)
        end = time.time()
        if not result:
            print("no happy assignment possible")
        else: 
            print(result)
        print(f"elapsed : {end-start} seconds")

if __name__ == '__main__':
    main(sys.argv)