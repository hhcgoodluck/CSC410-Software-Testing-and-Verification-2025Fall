import unittest
import subprocess
import os 
import csv 


class TestInputHandling(unittest.TestCase):

    def setUp(self):
        self.path_to_program = "analyze_grades.py"
        self.to_cleanup = []
    
    def tearDown(self):
        for file in self.to_cleanup:
            try:
                os.remove(file)
            except OSError:
                pass

    def run_script(self, inputfile, outputfile):
        self.to_cleanup.append(outputfile)
        cmd = ["python3", self.path_to_program, inputfile, outputfile]

        return subprocess.run(cmd, capture_output=True,text=True)


    def test_no_inputs(self):
        result = self.run_script("data/this_file_does_not_exist.csv","data/output_shouldnt_exist.csv")
        self.assertEqual(result.returncode,1,msg="expected exit(1) upon problem with opening input file")

    def test_wrong_col_names(self):
        test_file = "data/wrong_col_names.csv"
        result=self.run_script(test_file,"output_shouldnt_exist.csv")
        self.assertEqual(result.returncode,1,msg="expected exit(1) upon finding incorrect column name")

    def test_negative_grade(self):
        test_file = "data/negative_grade.csv"
        result=self.run_script(test_file, "data/output_shouldnt_exist.csv")
        self.assertEqual(result.returncode,1,msg="expected exit(1) upon finding negative grade value")

    def test_ok_example(self):
        test_file = "data/example.csv"
        result=self.run_script(test_file, "example_output.csv")
        self.assertEqual(result.returncode,0,msg="this input is valid, should exit with code 0")

if __name__ == '__main__':
    unittest.main()