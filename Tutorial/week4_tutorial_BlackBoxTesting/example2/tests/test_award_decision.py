import unittest
import subprocess
import os 
import csv



# In this test case, we'll test the calculation of averages and allocation of awards.
# here are some helper methods for analyzing the output
# first, to check that we have calculated a given student's average correctly
def student_average_equals(student, average,file):
    with open(file, mode='r', newline='') as results:
        reader = csv.DictReader(results)
        for row in list(reader):
            if row["Name"] == student:
                return float(row["Average"]) == average
        return False

# next, to check whether a student has an award
def student_gets_award(student,file):
    with open(file, mode='r', newline='') as results:
        reader = csv.DictReader(results)
        for row in list(reader):
            if row["Name"] == student:
                return row["Award"] == "Yes"
            
# Let's make a test case the calculation of averages and the assignment of awards
class TestInputHandling(unittest.TestCase):

    def setUp(self):
        self.path_to_program = "analyze_grades.py"
        self.to_cleanup = []
    
    def tearDown(self):
        pass

    def run_script(self, inputfile, outputfile):
        self.to_cleanup.append(outputfile)
        cmd = ["python3", self.path_to_program, inputfile, outputfile]

        return subprocess.run(cmd, capture_output=True,text=True)

    def test_averages_correct(self):
        output_file_path = "data/average_calc_test_output.csv"
        result = self.run_script("data/example.csv",output_file_path)
        
        self.assertEqual(result.returncode,0,msg="Expected program to terminate ok")

        self.assertTrue(student_average_equals("Alice",84.5,output_file_path))
        self.assertTrue(student_average_equals("Bob",85.0,output_file_path))
        self.assertTrue(student_average_equals("Carol",90.0,output_file_path))

    def test_award_allocation(self):
        output_file_path = "data/award_allocation_test_output.csv"
        result = self.run_script("data/example.csv",output_file_path)

        self.assertEqual(result.returncode,0,msg="Expected program to terminate ok")

        self.assertFalse(student_gets_award("Alice",output_file_path))
        self.assertTrue(student_gets_award("Bob",output_file_path))
        self.assertTrue(student_gets_award("Carol",output_file_path))

if __name__ == '__main__':
    unittest.main()