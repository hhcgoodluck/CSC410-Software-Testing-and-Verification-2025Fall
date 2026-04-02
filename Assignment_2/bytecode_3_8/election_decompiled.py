# decompyle3 version 3.9.4.dev0
# Python bytecode version base 3.8.0 (3413)
# Decompiled from: Python 3.12.7 | packaged by Anaconda, Inc. | (main, Oct  4 2024, 08:22:19) [Clang 14.0.6 ]
# Embedded file name: ./election.py
# Compiled at: 2025-09-29 17:37:05
# Size of source mod 2**32: 38820 bytes
import csv, sys, collections, re, argparse
from typing import List, Dict, Any
from enum import Enum
from math import floor
sys.tracebacklimit = 0

def normalize_strings(data):
    for row in data:
        for key, value in row.items():
            if key == "Riding" or key == "LastName" or key == "FirstName":
                new_val = value.title().strip()
                while "  " in new_val:
                    new_val = new_val.replace("  ", " ")

                row[key] = new_val
            if key == "Party":
                row[key] = value.lower().strip()

        return data


def get_riding_ids(data):
    ids = {row["RidingNum"] for row in data}
    return ids


def get_total_votes(data):
    return sum([int(row["Votes"]) for row in data])


def get_parties(data):
    parties = {row["Party"] for row in data}
    return parties


def collect_all_party_votes(data, party):
    total = 0
    for row in data:
        if row["Party"] == party:
            total += int(row["Votes"])
        return total


class Validator:

    def __init__(self, checker, formatter, name=None):
        """
        :param checker: A function that takes data and returns error_data
        :param formatter: A function that takes error_data and returns list of str messages
        """
        self.checker = checker
        self.formatter = formatter
        self.name = name
        self.has_errors = True
        self.errors = []

    def run(self, data):
        (ok, error_data) = self.checker(data)
        return (
         ok, error_data)

    def validate(self, data):
        (ok, error_data) = self.run(data)
        if ok:
            return ()
        print(f"\nInput validation failed ({self.name})", file=(sys.stderr))
        error_messages = self.formatter(error_data)
        for msg in error_messages:
            print(msg, file=(sys.stderr))

        sys.exit(1)


def check_headers(csv_reader):
    valid = True
    ok_headers = ["RidingNum","Riding","LastName","FirstName","Party","Votes"]
    missing_headers = ok_headers
    bad_headers = []
    headers = [h.strip() for h in csv_reader.fieldnames]
    dups = [item for item, count in collections.Counter(headers).items() if count > 1]
    if dups != []:
        valid = False
        for dup in dups:
            bad_headers += [(dup, "is duplicated")]

        headers = set(headers)
        for h in headers:
            if h not in ok_headers:
                valid = False
                bad_headers += [(h, "is not a valid header name (expecting RidingNum,Riding,LastName,FirstName,Party,Votes)")]
            if h in missing_headers:
                missing_headers.remove(h)

        if missing_headers != []:
            valid = False
            for h in missing_headers:
                bad_headers += [(h, "is missing")]

            if valid:
                return (True, None)
        return (False, bad_headers)


def format_header_errors(bad_headers):
    error_msgs = ["Invalid column headers:"]
    error_msgs += list(map((lambda x: f"Header '{x[0]}' {x[1]}"), bad_headers))
    return error_msgs


headerValidation = Validator(check_headers, format_header_errors, "Header Validation")

def check_row_lengths(data, correct_len):
    bad_rows = []
    curr_row = 2
    for row in data:
        nonempty_vals = [x for x in row.values() if x is not None]
        if len(nonempty_vals) != correct_len:
            bad_rows += [(curr_row, len(nonempty_vals))]
        curr_row += 1

    if bad_rows == []:
        return (True, None)
    return (
     False, bad_rows)


def format_row_length_errors(bad_rows):
    error_msgs = [
     "Invalid row lengths:"]
    error_msgs += list(map((lambda x: f"Row {x[0]} has {x[1]} entries, expected 6"), bad_rows))
    return error_msgs


def format_row_length_errors_rr(bad_rows):
    error_msgs = [
     "Invalid row lengths:"]
    error_msgs += list(map((lambda x: f"Row {x[0]} has {x[1]} entries, expected 8"), bad_rows))
    return error_msgs


rowLengthValidation = Validator((lambda x: check_row_lengths(x, 6)), format_row_length_errors, "Row Length Validation")
rowLengthValidation_rr = Validator((lambda x: check_row_lengths(x, 8)), format_row_length_errors_rr, "Row Length Validation")

def check_rows_nonempty(data):
    bad_rows = []
    curr_row = 2
    for row in data:
        empty_cells = [col for col, x in row.items() if not x is None if str(x).strip() == "" if x is None if str(x).strip() == ""]
        if empty_cells != []:
            bad_rows += [(curr_row, empty_cells)]
        curr_row += 1

    if bad_rows == []:
        return (True, None)
    return (
     False, bad_rows)


def format_empty_cell_errors(bad_rows):
    error_msgs = [
     "Some rows have empty cells:"]
    error_msgs += list(map((lambda x: f"Row {x[0]}, the cells in column(s) {x[1]} are empty"), bad_rows))
    return error_msgs


emptyCellValidation = Validator(check_rows_nonempty, format_empty_cell_errors, "Inhabited Cell Validation")

def check_riding_ids(data):
    bad_rows = []
    curr_row = 2
    for row in data:
        riding_id = row["RidingNum"].strip()
        try:
            if str.isdigit(riding_id):
                riding_id_int = int(riding_id)
                if riding_id_int <= 0:
                    bad_rows.append((curr_row, riding_id))
            else:
                bad_rows.append((curr_row, riding_id))
        except ValueError:
            bad_rows.append((curr_row, riding_id))
        else:
            curr_row += 1

    if bad_rows == []:
        return (True, None)
    return (
     False, bad_rows)


def format_ridingnum_errors(bad_rows):
    error_msgs = [
     "The following rows have invalid riding identifiers"]
    error_msgs += list(map((lambda x: f"Row {x[0]}: '{x[1]}' is not a positive integer"), bad_rows))
    return error_msgs


ridingNumValidation = Validator(check_riding_ids, format_ridingnum_errors, name="Riding ID Typecheck")

def check_ridingnames(data):
    bad_rows = []
    curr_row = 2
    allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-.' ")
    for row in data:
        ridingName = row["Riding"]
        bad_chars = []
        for char in ridingName:
            if char not in allowed:
                if char not in bad_chars:
                    bad_chars += [char]
                if bad_chars != []:
                    bad_rows += [(curr_row, ridingName, bad_chars)]

    if bad_rows == []:
        return (True, None)
    return (
     False, bad_rows)


def format_bad_ridingnames_error(bad_rows):
    error_msgs = [
     "The following rows have riding names with unsupported characters:"]
    error_msgs += list(map((lambda x: f"Row {x[0]}: '{x[1]}' contains unsupported characters {x[2]}"), bad_rows))
    return error_msgs


ridingNameValidation = Validator(check_ridingnames, format_bad_ridingnames_error, name="Riding Names")

def check_same_riding_id_imp_same_name(data):
    inconsistencies = []
    riding_map = {}
    for (index, row) in enumerate(data):
        riding_id = row["RidingNum"]
        riding_name = row["Riding"]
        if riding_id in riding_map:
            if not riding_map[riding_id] != riding_name:
                inconsistencies.append({'Row':index + 2, 
                 'RidingNum':riding_id, 
                 'Expected':riding_map[riding_id], 
                 'Found':riding_name})
            riding_map[riding_id] = riding_name

    if inconsistencies == []:
        return (True, None)
    return (
     False, inconsistencies)


def format_riding_id_name_mismatch(inconsistencies):
    error_msgs = [
     "The following 'RidingId' --> 'Riding' incosistencies were found:"]
    error_msgs += list(map((lambda x: f"""At row {x["Row"]}, riding with ID {x["RidingNum"]} has name '{x["Found"]}', but expected '{x["Expected"]}'"""), inconsistencies))
    return error_msgs


ridingIdNameMatch = Validator(check_same_riding_id_imp_same_name, format_riding_id_name_mismatch, "Same Riding ID -> Same Riding")

def check_same_riding_name_imp_same_id(data):
    inconsistencies = []
    riding_map = {}
    for (index, row) in enumerate(data):
        riding_name = row["Riding"]
        riding_id = row["RidingNum"]
        if riding_name in riding_map:
            if not riding_map[riding_name] != riding_id:
                inconsistencies.append({'Row':index + 2, 
                 'Riding':riding_name, 
                 'Expected':riding_map[riding_name], 
                 'Found':riding_id})
            riding_map[riding_name] = riding_id

    if inconsistencies == []:
        return (True, None)
    return (
     False, inconsistencies)


def format_riding_name_id_mismatch(inconsistencies):
    error_msgs = [
     "The following 'Riding' --> 'RidingID' incosistencies were found:"]
    error_msgs += list(map((lambda x: f"""At row {x["Row"]}, riding {x["Riding"]} has ID '{x["Found"]}', but expected '{x["Expected"]}'"""), inconsistencies))
    return error_msgs


ridingNameIDMatch = Validator(check_same_riding_name_imp_same_id, format_riding_name_id_mismatch, name="Same Riding --> Same Riding ID")

def check_duplicate_candidates(data):
    seen_names = set()
    duplicate_names = []
    curr_row = 2
    for row in data:
        first = row.get("FirstName", "").title()
        last = row.get("LastName", "").title()
        name_key = (last, first)
        if name_key in seen_names:
            duplicate_names += [(curr_row, name_key)]
        else:
            seen_names.add(name_key)
        curr_row += 1

    if duplicate_names == []:
        return (True, None)
    return (
     False, duplicate_names)


def format_duplicate_name_errors(duplicate_names):
    err_msgs = [
     "The following names appeared more than once:"]
    err_msgs += list(map((lambda x: f"In row {x[0]}, found duplicate name {x[1]}"), duplicate_names))
    return err_msgs


duplicateNameValidation = Validator(check_duplicate_candidates, format_duplicate_name_errors, name="Duplicate Candidate Names")

def check_max_one_candidate(data):
    seen = set()
    violations = []
    for row in data:
        riding = row["Riding"]
        party = row["Party"]
        if party.lower() == "independent":
            pass
        else:
            key = (
             riding, party)
            if key in seen:
                if not key not in violations:
                    violations += [key]
                seen.add(key)

    if violations == []:
        return (True, None)
    return (
     False, violations)


def format_max_candidate_errors(violations):
    err_msgs = [
     "The following instances were found in which a party runs more than one candidate:"]
    err_msgs += list(map((lambda x: f"In riding {x[0]}, party '{x[1]}' ran more than one candidate"), violations))
    return err_msgs


maxOneCandidateValidation = Validator(check_max_one_candidate, format_max_candidate_errors, name="Max. one candidate per party per riding")

def check_votes_nonneg_int(data):
    bad_rows = []
    curr_row = 2
    for row in data:
        votes = row["Votes"].strip()
        try:
            if str.isdigit(votes):
                riding_id_int = int(votes)
                if riding_id_int < 0:
                    bad_rows.append((curr_row, votes))
            else:
                bad_rows.append((curr_row, votes))
        except ValueError:
            bad_rows.append((curr_row, votes))

    if bad_rows == []:
        return (True, None)
    return (
     False, bad_rows)


def format_votes_type_error(bad_rows):
    err_msgs = [
     'The following rows have an invalid entry under "Votes":']
    err_msgs += list(map((lambda x: f"Row {x[0]}: {x[1]} is not a nonnegative integer"), bad_rows))
    return err_msgs


voteTypeValidation = Validator(check_votes_nonneg_int, format_votes_type_error, name="Votes type-checking")

def check_party_name(data):
    bad_rows = []
    curr_row = 2
    allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")
    for row in data:
        party = row["Party"].strip()
        bad_chars = []
        for char in party:
            if char not in allowed:
                if char not in bad_chars:
                    bad_chars += [char]
                if bad_chars != []:
                    bad_rows += [(curr_row, party, bad_chars)]

    if bad_rows == []:
        return (True, None)
    return (
     False, bad_rows)


def format_party_name_errors(bad_rows):
    err_msgs = [
     "The following rows contain party names with illegal characters:"]
    err_msgs += list(map((lambda x: f"Row {x[0]} has party name {x[1]} which contains illegal characters {x[2]}"), bad_rows))
    return err_msgs


partyNameValidation = Validator(check_party_name, format_party_name_errors, name="Party Name Validation")

def check_last_names(data):
    bad_rows = []
    curr_row = 2
    allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'- .!@#$%^&*()")
    for row in data:
        name = row["LastName"].strip()
        bad_chars = []
        for char in name:
            if char not in allowed:
                if char not in bad_chars:
                    bad_chars += [char]
                if bad_chars != []:
                    bad_rows += [(curr_row, name, bad_chars)]

    if bad_rows == []:
        return (True, None)
    return (
     False, bad_rows)


def format_last_name_errors(bad_rows):
    err_msgs = [
     "The following rows contain last names with illegal characters:"]
    err_msgs += list(map((lambda x: f"Row {x[0]} has last name {x[1]} which contains illegal characters {x[2]}"), bad_rows))
    return err_msgs


lastNameValidation = Validator(check_last_names, format_last_name_errors, name="Last Name Validation")

def check_first_names(data):
    bad_rows = []
    curr_row = 2
    allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'- .")
    for row in data:
        name = row["FirstName"].strip()
        bad_chars = []
        for char in name:
            if char not in allowed:
                if char not in bad_chars:
                    bad_chars += [char]
                if bad_chars != []:
                    bad_rows += [(curr_row, name, bad_chars)]

    if bad_rows == []:
        return (True, None)
    return (
     False, bad_rows)


def format_first_name_errors(bad_rows):
    err_msgs = [
     "The following rows contain first names with illegal characters:"]
    err_msgs += list(map((lambda x: f"Row {x[0]} has first name {x[1]} which contains illegal characters {x[2]}"), bad_rows))
    return err_msgs


firstNameValidation = Validator(check_first_names, format_first_name_errors, name="First Name Validation")

def check_total_votes_nn_rr(data):
    bad_rows = []
    curr_row = 2
    for row in data:
        votes = row["TotalVotes"].strip()
        try:
            if str.isdigit(votes):
                riding_id_int = int(votes)
                if riding_id_int < 0:
                    bad_rows.append((curr_row, votes))
            else:
                bad_rows.append((curr_row, votes))
        except ValueError:
            bad_rows.append((curr_row, votes))

    if bad_rows == []:
        return (True, None)
    return (
     False, bad_rows)


def format_total_votes_type_error_rr(bad_rows):
    err_msgs = [
     'The following rows have an invalid entry under "TotalVotes":']
    err_msgs += list(map((lambda x: f"Row {x[0]}: {x[1]} is not a nonnegative integer"), bad_rows))
    return err_msgs


totalVotesValidation_rr = Validator(check_total_votes_nn_rr, format_total_votes_type_error_rr, "Type-checking TotalVotes")

def checkOutcome(data):
    bad_rows = []
    curr_row = 2
    outcomes = {"Plurality", "Uncontested", "Recount"}
    for row in data:
        if row["Outcome"] not in outcomes:
            bad_rows.append((curr_row, row["Outcome"]))
        curr_row += 1

    if bad_rows == []:
        return (True, None)
    return (
     False, bad_rows)


def format_outcome_errors(bad_rows):
    err_msgs = [
     'The following rows have an invalid entry under "Outcome":']
    err_msgs += list(map((lambda x: f"Row {x[0]}: {x[1]} is not a valid outcome"), bad_rows))


outcomeValidation = Validator(checkOutcome, format_outcome_errors, name="Outcome validation")

def check_winner(data):
    bad_rows = []
    curr_row = 2
    pattern = "^[A-Za-z]+ [A-Za-z]+ \\([A-Za-z]+\\)$"
    for row in data:
        winner = row["Winner"]
        if not bool(re.match(pattern, winner)):
            bad_rows.append((curr_row, winner))
        curr_row += 1

    if bad_rows == []:
        return (True, None)
    return (
     False, bad_rows)


def format_winner_errors(bad_rows):
    err_msgs = [
     "The following rows do not adhere to the requirements for formatting the winner:"]
    err_msgs += list(map((lambda x: f"Row {x[0]}: {x[1]}"), bad_rows))
    return err_msgs


winnerValidation = Validator(check_winner, format_winner_errors)

def check_unique_ridingNum_ridingNames(data):
    nums = [row["RidingNum"] for row in data]
    unique_nums = len(nums) == len(set(nums))
    names = [row["Riding"] for row in data]
    unique_names = len(names) == len(set(names))
    if not (unique_names and unique_nums):
        return False
    return True


def check_vot_pct(data):
    bad_rows = []
    curr_row = 2
    for row in data:
        vote_pct = row["%vote"].strip()
        try:
            if len(vote_pct) > 7:
                bad_rows.append((curr_row, vote_pct))
            vp = float(vote_pct)
            if vp > 100.0 or vp < 0.0:
                bad_rows.append((curr_row, vote_pct))
        except ValueError:
            bad_rows.append((curr_row, vote_pct))

    if bad_rows == []:
        return (True, None)
    return (
     False, bad_rows)


def format_vote_pct_type_error_rr(bad_rows):
    err_msgs = [
     'The following rows have an invalid entry under "%vote":']
    err_msgs += list(map((lambda x: f"Row {x[0]}: {x[1]} is not a valid vote percentage; must be at most 6 significant digits between 0.000 and 100.000"), bad_rows))
    return err_msgs


votePctValidation = Validator(check_vot_pct, format_vote_pct_type_error_rr, name="Vote % validation")

def check_vote_margin(data):
    bad_rows = []
    curr_row = 2
    for row in data:
        vote_pct = row["%margin"].strip()
        try:
            if len(vote_pct) > 7:
                bad_rows.append((curr_row, vote_pct))
            vp = float(vote_pct)
            if vp > 100.0 or vp < 0.0:
                bad_rows.append((curr_row, vote_pct))
        except ValueError:
            bad_rows.append((curr_row, vote_pct))

    if bad_rows == []:
        return (True, None)
    return (
     False, bad_rows)


def format_margin_type_error_rr(bad_rows):
    err_msgs = [
     'The following rows have an invalid entry under "%margin":']
    err_msgs += list(map((lambda x: f"Row {x[0]}: {x[1]} is not a victory margin; must be at most 6 significant digits between 0.000 and 100.000"), bad_rows))
    return err_msgs


voteMarginValidation = Validator(check_vote_margin, format_margin_type_error_rr, name="Vote margin validtion")

def check_empty_cells_rr(data):
    bad_rows = []
    curr_row = 2
    for row in data:
        essentialkeys = [
         "RidingNum", "Riding", "TotalVotes", "Outcome"]
        problems = [col for col, x in row.items() if col in essentialkeys if not x is None if str(x).strip() == ""]
        if problems != []:
            bad_rows += [(curr_row, problems)]
        curr_row += 1

    if bad_rows == []:
        return (True, None)
    return (
     False, bad_rows)


def format_empty_cells_rr(bad_rows):
    err_msgs = [
     "The following rows are missing entries under essential columns :"]
    err_msgs += list(map((lambda x: f"Row {x[0]}: {x[1]} require values but are left empty"), bad_rows))


emptyCellValidation_rr = Validator(check_empty_cells_rr, format_empty_cells_rr, name="Empty Cell Checks")

def check_outcome_consistency(data):
    bad_rows = []
    curr_row = 2
    for row in data:
        outcome = row["Outcome"].strip()
        winner = row["Winner"].strip()
        votes = row["Votes"].strip()
        votepct = row["%vote"].strip()
        vote_margin = row["%margin"].strip()
        if outcome == "Plurality":
            if winner is None or winner == "" or votes is None or votes == "" or votepct is None or votepct == "" or vote_margin is None or winner == "" or float(vote_margin) <= float(0.1):
                bad_rows.append(curr_row)
        if outcome == "Uncontested":
            if winner is None or winner == "" or votes is None or votes == "" or votepct is None or winner == "" or vote_margin is not None and vote_margin != "":
                bad_rows.append(curr_row)
            if outcome == "Recount":
                if winner is not None:
                    if not winner != "":
                        if votes is not None:
                            if not not votes != "":
                                pass
                            if votepct is not None:
                                if not not votepct != "":
                                    pass
                                if float(vote_margin) > 0.1:
                                    pass
                                bad_rows.append(curr_row)
                    else:
                        curr_row += 1

    if bad_rows == []:
        return (True, None)
    return (
     False, bad_rows)


def format_outcome_errors_rr(bad_rows):
    err_msgs = [
     "The following rows do not adhere to the requirements for their respective election outcomes:"]
    err_msgs += list(map((lambda x: f"Row {x[0]}"), bad_rows))


outcomeResultValidation = Validator(check_outcome_consistency, format_outcome_errors_rr, name="Outcome Result Validation")

class RidingResultValue(Enum):
    Uncontested = 1
    Recount = 2
    Plurality = 3


class RidingPartyResult:

    def __init__(self, partyname, votes):
        self.name = partyname
        self.votes = votes


class RidingResult:

    def __init__(self, data: List[Dict[(str, Any)]]):
        self.local_candidates = data
        self.ridingID = data[0]["RidingNum"]
        self.ridingName = data[0]["Riding"]
        self.total_votes = 0
        self.top_vote = 0.0
        self.sorted_candidates = []
        self.result_type = None
        self.winner = None
        self.margin = None
        self.results_per_party = None
        self._analyze()

    def __str__(self):
        return str(self.summarize())

    def __repr__(self):
        return str(self)

    def summarize(self):
        if self.result_type != RidingResultValue.Recount:
            return {'RidingNum':self.ridingID, 
             'Riding':self.ridingName, 
             'TotalVotes':self.total_votes, 
             'Outcome':(self.result_type).name, 
             'Winner':f'{self.winner["FirstName"]} {self.winner["LastName"]} ({self.winner["Party"]})', 
             'Votes':self.top_vote, 
             '%vote':round(self.top_vote / self.total_votes * 100, 3) if (self.total_votes > 0) else 0, 
             '%margin':"%.3f" % self.margin if (self.result_type == RidingResultValue.Plurality) else None}
        return {'RidingNum':self.ridingID, 
         'Riding':self.ridingName, 
         'TotalVotes':self.total_votes, 
         'Outcome':(self.result_type).name, 
         '%margin':"%.3f" % (self.margin)}

    def count_each_parties_votes(self):
        results_per_party = {}
        for candidate in self.local_candidates:
            party = candidate["Party"]
            results_per_party[party] = RidingPartyResult(party, candidate["Votes"])

        self.results_per_party = results_per_party

    def get_candidate_percentages(self):
        for candidate in self.local_candidates:
            candidate["pct"] = round(int(candidate["Votes"]) / self.total_votes * 100, 3) if self.total_votes > 0 else 0

    def sort_by_num_votes(self):
        self.sorted_candidates = sorted((self.local_candidates), key=(lambda x: (int(x["Votes"]), x["Party"])), reverse=True)

    def get_victory_margin(self):
        if len(self.local_candidates) == 1:
            self.margin = None
        else:
            self.margin = round((self.top_vote - int(self.sorted_candidates[1]["Votes"])) / self.total_votes * 100, 3)

    def decide_election_outcome(self):
        if len(self.local_candidates) == 1:
            self.result_type = RidingResultValue.Uncontested
            self.winner = self.sorted_candidates[0]
        elif self.margin < float(0.1):
            self.result_type = RidingResultValue.Recount
        else:
            self.result_type = RidingResultValue.Plurality
            self.winner = self.sorted_candidates[0]

    def _analyze(self):
        self.total_votes = sum((int(candidate["Votes"]) for candidate in self.local_candidates))
        self.count_each_parties_votes()
        self.get_candidate_percentages()
        self.sort_by_num_votes()
        self.top_vote = int(self.sorted_candidates[0]["Votes"])
        self.get_victory_margin()
        self.decide_election_outcome()

    def print_result(self):
        if self.result_type != RidingResultValue.Recount:
            winning_party = self.winner["Party"]
            print(f"{self.ridingName} (ID: {self.ridingID}), winner = {winning_party}")
        else:
            print(f"{self.ridingName} (ID: {self.ridingID}), recount needed (" + " margin = %.3f" % self.margin + "%)")


def get_candidates_per_riding(data):
    candidates_of_riding = dict()
    for row in data:
        ridingID = row["RidingNum"]
        if ridingID not in candidates_of_riding.keys():
            candidates_of_riding[ridingID] = [
             row]
        else:
            candidates_of_riding[ridingID] += [row]

    return candidates_of_riding


def get_results_per_riding(data):
    results_of_riding = {}
    candidates_per_riding = get_candidates_per_riding(data)
    for (riding, candidates) in candidates_per_riding.items():
        results_of_riding[riding] = RidingResult(candidates)

    return results_of_riding


class FederalResultValue(Enum):
    MAJORITY = 1
    MINORITY = 2
    TIE = 3


class FederalPartyResult:

    def __init__(self, partyname):
        self.name = partyname
        self.votes = 0
        self.seats = 0
        self.pct_vote = 0.0
        self.role = None

    def add_seat(self):
        self.seats = self.seats + 1

    def add_seats(self, seats):
        self.seats += seats

    def add_votes(self, votes):
        self.votes = self.votes + int(votes)

    def set_pct(self, pct):
        self.pct_vote = round(pct, 4)

    def set_role(self, role):
        self.role = role

    def summarize(self):
        return {'Party':self.name, 
         'Seats':self.seats, 
         'Votes':self.votes, 
         '%vote':self.pct_vote, 
         'Role':self.role}


class FederalElectionResult:

    def __init__(self, raw_data, ridings, parties, riding_results, num_ridings, total_votes):
        self.raw_data = raw_data
        self.ridings = sorted(ridings)
        self.parties = parties
        self.riding_results = riding_results
        self.num_ridings = num_ridings
        self.total_votes = total_votes
        self.majority_threshold = floor(self.num_ridings / 2)
        self.party_results = None
        self.recounts = None
        self.government_type = None
        self.governing_party = None
        self.tied_parties = None
        self.sorted_parties = None
        self.aggregate = None
        self._tabulate_results()

    def count_each_parties_votes(self):
        for party in self.parties:
            party_votes = collect_all_party_votes(self.raw_data, party)
            self.party_results[party].add_votes(party_votes)

    def add_up_won_seats(self):
        for riding_result in self.riding_results.values():
            if riding_result.result_type != RidingResultValue.Recount:
                winning_party = riding_result.winner["Party"]
                self.party_results[winning_party].add_seat()

    def determine_party_percent_votes(self):
        for (party, result) in self.party_results.items():
            party_pct = round(result.votes / self.total_votes * 100, 3) if self.total_votes > 0 else 0
            self.party_results[party].set_pct(party_pct)

    def get_results_per_party(self):
        results_of_party = {}
        for party in self.parties:
            results_of_party[party] = FederalPartyResult(party)

        self.party_results = results_of_party
        self.count_each_parties_votes()
        self.add_up_won_seats()
        self.determine_party_percent_votes()
        self.sorted_parties = sorted((results_of_party.values()), key=(lambda x: (
         x.seats, x.pct_vote, x.name)),
          reverse=True)

    def get_seats_to_parties(self):
        seats_to_parties = {}
        for (party, result) in self.party_results.items():
            if result.seats not in seats_to_parties.keys():
                seats_to_parties[result.seats] = [
                 party]
            else:
                seats_to_parties[result.seats].append(party)

        return seats_to_parties

    def find_winner_and_runner_up(self):
        won_seat_counts = self.get_seats_to_parties()
        tied_for_first = []
        first_place_seats = None
        won_seats = sorted((won_seat_counts.keys()), reverse=True)
        for seat_count in won_seats:
            parties_with_this_many_seats = won_seat_counts[seat_count]
            if parties_with_this_many_seats == ["independent"]:
                continue
            else:
                tied_for_first = parties_with_this_many_seats
                first_place_seats = seat_count
                break

        won_seats_filtered = [n for n in won_seats if n < first_place_seats]
        tied_for_second = []
        for seat_count in won_seats_filtered:
            parties_with_this_many_seats = won_seat_counts[seat_count]
            tied_for_second = parties_with_this_many_seats
            break

        tied_for_second = [p for p in tied_for_second if p != "independent"]
        return (
         tied_for_first, tied_for_second)

    def decide_government_type(self, tied_for_first):
        if len(tied_for_first) > 1:
            self.government_type = FederalResultValue.TIE
        if len(tied_for_first) == 1:
            self.governing_party = tied_for_first[0]
            if self.party_results[self.governing_party].seats >= self.majority_threshold:
                self.government_type = FederalResultValue.MAJORITY
            else:
                self.government_type = FederalResultValue.MINORITY

    def assign_roles(self, tied_for_first, tied_for_second):
        has_opp = False
        if len([p for p in self.sorted_parties if p.name != "independent"]) > 1:
            has_opp = True
        if self.government_type == FederalResultValue.TIE:
            for party in tied_for_first:
                self.party_results[party].set_role("tie (government)")

            return ()
        if self.government_type == FederalResultValue.MAJORITY:
            winning_party = tied_for_first[0]
            self.party_results[winning_party].set_role("government (majority)")
        elif self.government_type == FederalResultValue.MINORITY:
            winning_party = tied_for_first[0]
            self.party_results[winning_party].set_role("government (minority)")
        if has_opp:
            if len(tied_for_second) == 1:
                party = tied_for_second[0]
                self.party_results[party].set_role("official opposition")
            if len(tied_for_second) > 1:
                for party in tied_for_second:
                    self.party_results[party].set_role("tie (opposition)")

    def _tabulate_results(self):
        self.get_results_per_party()
        (tied_for_first, tied_for_second) = self.find_winner_and_runner_up()
        self.decide_government_type(tied_for_first)
        self.assign_roles(tied_for_first, tied_for_second)

    def print_summary(self):
        print("-----------------------------------------------------------")
        print("Parties/Affiliations with representation in Parliament:")
        party_seats = []
        for party in self.party_results.keys():
            if int(self.party_results[party].seats) > 0:
                party_seats += [(party, self.party_results[party].seats)]
            party_seats = sorted(party_seats, key=(lambda x: x[1]), reverse=True)

        for (party, seats) in party_seats:
            print(f"{party} : {seats} seats")

        return ()

    def write_riding_results(self, outfile):
        with open(outfile, mode="w", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=["RidingNum","Riding","TotalVotes","Outcome","Winner","Votes","%vote","%margin"])
            writer.writeheader()
            for riding in self.ridings:
                result_dict = self.riding_results[riding].summarize()
                writer.writerow(result_dict)

    def aggregate_results(self):
        agg = FederalPartyResult("total")
        total_votes = 0
        total_seats = 0
        total_pct = 0
        for result in self.sorted_parties:
            total_votes += result.votes
            total_seats += result.seats
            total_pct += result.pct_vote

        agg.add_seats(self.num_ridings)
        agg.add_votes(total_votes)
        if total_votes == self.total_votes:
            agg.set_pct(100)
        else:
            agg.set_pct(total_pct)
        self.aggregate = agg

    def write_federal_results(self, outfile):
        self.aggregate_results()
        with open(outfile, mode="w", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=["Party","Seats","Votes","%vote","Role"])
            writer.writeheader()
            for result in self.sorted_parties:
                result_dict = result.summarize()
                writer.writerow(result_dict)

            writer.writerow(self.aggregate.summarize())


def validate_data(data, reader):
    headerValidation.validate(reader)
    rowLengthValidation.validate(data)
    emptyCellValidation.validate(data)
    ridingNumValidation.validate(data)
    ridingNameValidation.validate(data)
    lastNameValidation.validate(data)
    firstNameValidation.validate(data)
    partyNameValidation.validate(data)
    voteTypeValidation.validate(data)
    maxOneCandidateValidation.validate(data)
    data = normalize_strings(data)
    ridingIdNameMatch.validate(data)
    duplicateNameValidation.validate(data)
    return data


def import_data(filename):
    with open(filename, encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file, delimiter=",")
        data = list(reader)
        if data == []:
            print("\nInput Validation Failed: received empty file", file=(sys.stderr))
            sys.exit(1)
        data = validate_data(data, reader)
        return data


def main(input_file, riding_out, federal_out):
    data = import_data(input_file)
    parties = get_parties(data)
    riding_ids = get_riding_ids(data)
    riding_results = get_results_per_riding(data)
    total_votes = get_total_votes(data)
    federal_result = FederalElectionResult(data, riding_ids, parties, riding_results, len(riding_results.keys()), total_votes)
    federal_result.write_riding_results(riding_out)
    federal_result.write_federal_results(federal_out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Tabulate riding-level and federal results from raw election data")
    parser.add_argument("file", nargs=3, help="Input and output files")
    args = parser.parse_args()
    if len(args.file) != 3:
        parser.error("Expects exactly one input file (raw electiond data) and two output files (for riding-level and federal results)")
        sys.exit(1)
    (infile, out1, out2) = args.file
    main(infile, out1, out2)

# okay decompiling election.pyc
