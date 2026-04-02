The following output is the result obtained by running the unitest.py file.

Make-up Version (Add test_new_1 and test_new_2)

============================= test session starts ==============================
collecting ... collected 9 items

Assignment_2/src/unitest.py::TestElectionFailures::test_all_zero_votes
Assignment_2/src/unitest.py::TestElectionFailures::test_independent_comparison_error
Assignment_2/src/unitest.py::TestElectionFailures::test_independent_role
Assignment_2/src/unitest.py::TestElectionFailures::test_majority_boundary
Assignment_2/src/unitest.py::TestElectionFailures::test_margin_boundary
Assignment_2/src/unitest.py::TestElectionFailures::test_riding_name_id_mismatch
Assignment_2/src/unitest.py::TestElectionFailures::test_total_seats_aggregation
Assignment_2/src/unitest.py::TestElectionFailures::test_total_seats_exclude_recount
Assignment_2/src/unitest.py::TestElectionFailures::test_unique_name

============================== 9 passed in 12.05s ==============================
PASSED [ 11%]Failure: (R30) test_all_zero_votes.csv: Total seat count incorrectly shown as non-zero when all votes are zero.
PASSED [ 22%]Failure: (R30) test_independent_comparison_error.csv: Independent candidate incorrectly participates in partisan comparison.
PASSED [ 33%]Failure: (R29) test_independent_role.csv: Independent incorrectly assigned tie(government) in three-way tie.
PASSED [ 44%]Failure: (R29) test_majority_boundary.csv: Incorrect majority determination when votes exactly meet the 50% threshold.
PASSED [ 55%]Failure: (R17) test_margin_boundary.csv: Margin calculation at boundary values causes wrong recount trigger.
PASSED [ 66%]Failure: (R8)  test_new_2.csv: Riding names and number mismatch.
PASSED [ 77%]Failure: (R30) test_total_seats_aggregation.csv: Total seats aggregation includes incorrect counts after multiple ties.
PASSED [ 88%]Failure: (R26, R30) test_total_seats_exclude_recount.csv: Recounted ridings incorrectly included in total seat summary.
PASSED [100%]Failure: (R13) test_new_1.csv: Duplicate candidate names not handled as unique entities.

Process finished with exit code 0


-------------------------------------------------------------------------------------------------------------------------------------------


The following output is the result obtained by running the run_tests.sh file.
Using the command as  "./run_tests.sh election.pyc"

(base) huohongcheng@huohongchengdeMacBook-Pro Assignment_2 % ./run_tests.sh election.pyc
Failure: (R30) test_all_zero_votes.csv: Total seat count incorrectly shown as non-zero when all votes are zero.
Failure: (R30) test_independent_comparison_error.csv: Independent candidate incorrectly participates in partisan comparison.
Failure: (R29) test_independent_role.csv: Independent incorrectly assigned tie(government) in three-way tie.
Failure: (R29) test_majority_boundary.csv: Incorrect majority determination when votes exactly meet the 50% threshold.
Failure: (R17) test_margin_boundary.csv: Margin calculation at boundary values causes wrong recount trigger.
Failure: (R13, R19) test_new_1.csv: Duplicate candidate names not handled as unique entities.
Failure: (R13) test_new_2.csv: Riding names and number mismatch.
Failure: (R30) test_total_seats_aggregation.csv: Total seats aggregation includes incorrect counts after multiple ties.
Failure: (R26, R30) test_total_seats_exclude_recount.csv: Recounted ridings incorrectly included in total seat summary.
-------------------------------------------
All 13 tests executed successfully.
Total reported failures: 13
-------------------------------------------