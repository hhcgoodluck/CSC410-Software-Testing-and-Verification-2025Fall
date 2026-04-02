import csv
import sys

# Here is a program that reads a table of student grades from a file, 
# computes their averages, 
# and determines whether they get an award.
# The results are stored in a new output file.

# The specification of the program is as follows:
# 1) The program expects a CSV file with columns named as follows: "Name","ID","CSC384","CSC385","CSC404","CSC410"
# 2) None of the grades can be a negative number 
# 3) On any valid input, the program must calculate the average of the student to 1 decimal point. 
# 4) The program must assign award to exactly those students whose averages are 85% or more.

# Note that this is not meant to be a comprehensive specification. 
# There are lots of additional things we might want to specify!

# data/example.csv is an example of a valid input.

def analyze_grades(input_file, output_file):
    try:
        with open(input_file, mode='r', newline='') as infile:
            reader = csv.DictReader(infile)
            data = list(reader)
            if set(reader.fieldnames) !=  {"Name","ID","CSC384","CSC385","CSC404","CSC410"}:
                sys.exit(1)
            
            for row in data:
                grades = [float(row['CSC384']), float(row['CSC385']), float(row['CSC404']), float(row['CSC410'])]
                if any([g for g in grades if g < 0]):
                    sys.exit(1)

            with open(output_file, mode='w', newline='') as outfile:
                writer = csv.DictWriter(outfile, fieldnames=['Name', 'ID', 'Average', 'Award'])
                writer.writeheader()
                
                for row in data:
                    grades = [float(row['CSC384']), float(row['CSC385']), float(row['CSC404']), float(row['CSC410'])]
                    average = sum(grades) / 4
                    
                    # to introduce a bug, switch '>=' to '>'
                    award = 'Yes' if average >= 85 else 'No'

                    writer.writerow({
                        'Name': row['Name'],
                        'ID': row['ID'],
                        'Average': round(average, 1),
                        'Award': award
                    })

    except FileNotFoundError:
        print(f"cound't open input file", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) == 3:
        analyze_grades(sys.argv[1],sys.argv[2])
    else:
        print('here')
        sys.exit(1)