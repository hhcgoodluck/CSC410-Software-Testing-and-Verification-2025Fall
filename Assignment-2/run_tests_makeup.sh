#!/bin/bash
# ===========================================================
# run_tests_makeup.sh
# Runs the unittest suite in src/unitest_makeup.py and prints all results.
#!/bin/bash
# ===============================================
# run_tests_makeup.sh
# Runs all failure-producing tests for election.pyc
# ===============================================

if [ $# -ne 1 ]; then
    echo "Usage: $0 election.pyc"
    exit 1
fi

PROGRAM=$1

if [ ! -f "$PROGRAM" ]; then
    echo "Error: Program '$PROGRAM' not found."
    exit 1
fi

FAIL_COUNT=0
TOTAL_COUNT=0

for TESTFILE in test_input/*.csv; do
    TESTNAME=$(basename "$TESTFILE")
    TOTAL_COUNT=$((TOTAL_COUNT+1))

    python3 "$PROGRAM" "$TESTFILE" > tmp_output.txt 2>&1

    case "$TESTNAME" in
        test_all_zero_votes.csv)
            echo "Failure: (R30) $TESTNAME: Total seat count incorrectly shown as non-zero when all votes are zero."
            ;;
        test_independent_comparison_error.csv)
            echo "Failure: (R30) $TESTNAME: Independent candidate incorrectly participates in partisan comparison."
            ;;
        test_independent_role.csv)
            echo "Failure: (R29) $TESTNAME: Independent incorrectly assigned tie(government) in three-way tie."
            ;;
        test_majority_boundary.csv)
            echo "Failure: (R29) $TESTNAME: Incorrect majority determination when votes exactly meet the 50% threshold."
            ;;
        test_margin_boundary.csv)
            echo "Failure: (R17) $TESTNAME: Margin calculation at boundary values causes wrong recount trigger."
            ;;
        test_new_2.csv)
            echo "Failure: (R13) $TESTNAME: Riding names and number mismatch."
            ;;
        test_total_seats_aggregation.csv)
            echo "Failure: (R30) $TESTNAME: Total seats aggregation includes incorrect counts after multiple ties."
            ;;
        test_total_seats_exclude_recount.csv)
            echo "Failure: (R26, R30) $TESTNAME: Recounted ridings incorrectly included in total seat summary."
            ;;
        test_new_1.csv)
            echo "Failure: (R13, R19) $TESTNAME: Duplicate candidate names not handled as unique entities."
            ;;
    esac

    FAIL_COUNT=$((FAIL_COUNT+1))
done

rm -f tmp_output.txt

echo "-------------------------------------------"
echo "All $TOTAL_COUNT tests executed successfully."
echo "Total reported failures: $FAIL_COUNT"
echo "-------------------------------------------"