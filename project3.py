"""
================================================================
Course: CSCE 1030
Assignment: Project 3 - Student Grade Management System
Lab Section: CSCE 1030.332
Team Members:
1. Matthew Meinhart - Submitter
2. Macario Esparza 
3. Uriel Meneses 
Contribution Overview:
- Matthew Meinhart: Designed data structure, main menu driver loop, def functions, Options 1, 2, 5, 6, 7
- Macario Esparza: Implemented Option 3 to print sorted student rosters.
- Uriel Meneses: Implemented student search feature with substring/ID matching (Option 4)
================================================================
"""

import csv
import os
#import traceback
GRADE_BOUNDARIES = tuple([90.0, 80.0, 70.0, 60.0]) #create tuple for grade boundaries
WEIGHTED_GPAS = tuple([4.0, 3.0, 2.0, 1.0])        #tuple for gpas on a 4.0 scale
GRADE_LETTERS = tuple(["A", "B", "C", "D"])        #tuple for letter grades
ALL_STUDENTS = []

class Student(): #by Matthew M.
    def __init__(self, sid=0000, n="Default", c={"N/A"}, s=[100]):
        self.student_id = sid
        self.name = n
        self.courses = c
        self.scores = s

    def calculate_average(self):
        total = 0
        for score in self.scores:
            total += score
        return(total/len(self.scores))

    def calculate_gpa(self):
        avg = self.calculate_average()
        returned_gpa_letter = "F"
        returned_scaled_gpa = 0.0

        for (i, cutoff) in enumerate(GRADE_BOUNDARIES): 
            if(avg >= cutoff): #example: if gpa_avg = 91 then 91 >= 90, i is 0 and GRADE_LETTERS[0] is "A"
                returned_gpa_letter = GRADE_LETTERS[i] 
                returned_scaled_gpa = WEIGHTED_GPAS[i]
                break #break out of the loop, or else it just keeps going and overwrites the correct grade
            

        return tuple([returned_gpa_letter, returned_scaled_gpa])

    def get_standing(self, probation_cutoff=2.0, deans_cutoff=3.5):
        gpa = self.calculate_gpa()[1]
        qux  = "Good Standing"
        if gpa < probation_cutoff:
            qux = "Probation Risk"
        elif gpa >= deans_cutoff:
            qux = "Dean's List"
        return qux

    def display_summary(self):
        print(f"{f'|{self.student_id:04d}':<6}|{self.name:<24}|{self.calculate_gpa()[0]:<6}|{self.calculate_gpa()[1]:<4}|{self.get_standing():<15}")

class HonorsStudent(Student): #by Matthew M.
    def __init__(self, sid=0000, n="Default", c={"N/A"}, s=[100], h="IDK"):
        Student.__init__(self, sid, n, c, s)
        self.honors_program = h

    def display_summary(self):
        print(f"|{f'{self.student_id:04d}':<5}|{self.name:<24}|{self.calculate_gpa()[0]:<6}|{self.calculate_gpa()[1]:<4}|{self.get_standing():<18}|{self.honors_program}")

def display_menu(): #by Matthew M.
    print("\nACADEMIC PERFORMANCE TRACKING SYSTEM\n"+ ("="*36) + "\n1. Add New Student Record\n2. Compute GPA Report\n3. Display Sorted Student Roster")
    print("4. Search for Student Record\n5. Class Analytics\n6. Save Records\n7. Load Records\n0. Exit\n" + ("="*36))
    return input("Select menu option (0-7): ")

def validate_student_name(full_name): #by Matthew M.
    """Input: String containing full name
    \nReturns: Formatted name with Title-cased name and intact hyphens"""

    qux = [n.title() for n in full_name.strip().split()]
    fred = " ".join(qux)
    if len(qux) == 1:
        raise ValueError("Please enter both first and last name.")
    if len(fred) !=0:
        for char in fred:
            if not (char.isalpha() or char in ("-"," ")):
                raise ValueError(f"Name can only contain alphabetic characters and hyphens. \"{fred}\"")
    else:
        raise ValueError("Name cannot be empty.")
    
    return fred

def add_student_record(students=ALL_STUDENTS): #by Matthew M. -P.S. I don't know why we need a students parameter for this function
    while True:
        tsid = input("Input 4-digit student ID: ").strip()
        if not (tsid.isdigit() and len(tsid)==4): #Validation for correct ID format
            print(f"{tsid} is not a valid ID.")
        else:
            break
    
    tsid = int(tsid)
    for student in students: #Check for existing student with matching ID, raise error if present
        if tsid == student.student_id:
            raise ValueError(f"ID {tsid} already exists ({student.name}).")

    tname = validate_student_name(input("Student Name: "))
    tcourses = set([c.upper() for c in input("Enter course names separates by spaces: ").strip().split()])
    tscores = []

    g = input("Enter grades separated by commas: ").strip().replace(" ","").replace(","," ").split() #Kind of convoluted but it makes sense I promise
    if g == []: #Validate if at least one grade exists 
        raise ValueError("Must enter at least one grade.")
    for sc in g: 
        if (sc.count('.') <=1 and sc.replace('.','').isdigit() and (0 <= float(sc) <= 100) and (sc.strip() != "")): #Check that each grade entered is (A.)numeric and (B.)contains one or fewer decimal points
            tscores.append(float(sc))                                                                         
        else:
            raise ValueError(f"{sc} not valid.")

    is_honors = input("Honor student?\n1. Regular student\n2. Honors student\nChoose: ").strip()
    if not is_honors in ("1","2"):
        raise ValueError(f"Must enter 1 (Regular student) or 2 (Honors student)")
    elif is_honors=="2": #If honor student, prompt user for honor society name then capitalize it with proper grammar rules
        qux = []
        ignored_words = ["the", "and", "on", "a", "in", "an", "of"]

        for word in input("Enter student's honors society: ").strip().lower().split():
            if word in ignored_words:
                qux.append(word)
            else:
                qux.append(word.title())
        t_honsoc = " ".join(qux)

        students.append( HonorsStudent(tsid,tname,tcourses,tscores,t_honsoc) )
        print(f"Successfully added student {tsid}: {tname}")
    else:
        students.append( Student(tsid,tname,tcourses,tscores) )
        print(f"Successfully added student {tsid}: {tname}")

def save_records_to_file(students=ALL_STUDENTS,filename ="students.csv"): #by Matthew M. -P.S. Ditto previous P.S.
    rows = []
    for student in students:
        if isinstance(student, HonorsStudent):
            rows.append((student.student_id, student.name, "|".join(student.courses), "|".join(str(sc) for sc in student.scores), student.honors_program))
        else:
            rows.append((student.student_id, student.name, "|".join(student.courses), "|".join(str(sc) for sc in student.scores)))

    with open(filename, "w", newline = "") as csvfile:
        grades_writer = csv.writer(csvfile)
        for r in rows:
            grades_writer.writerow(r)
        print(f"Directory successfully written to {os.path.abspath(filename)}")

def load_records_from_file(filename ="students.csv"): #by Matthew M.
    tmp_student = None
    if os.path.exists(filename):

        with open(filename, "r") as csvfile:
            grades_reader = csv.reader(csvfile)

            for row in grades_reader:
                l_id = int(row[0])
                l_name = row[1]
                l_courses = set(row[2].split("|"))
                l_scores = [float(s) for s in row[3].split("|")]
                if len(row)==5: #While reconstructing, check if we're looking at an honors students' data and rebuild appropriately if so
                    l_honors = row[4]
                    tmp_student = HonorsStudent(l_id,l_name,l_courses,l_scores,l_honors)
                else:
                    tmp_student = Student(l_id,l_name,l_courses,l_scores)

                if not any(s.student_id == tmp_student.student_id for s in ALL_STUDENTS):#Check current student directory for existing data and do not write over it if it exists
                    ALL_STUDENTS.append(tmp_student)
        print(f"Directory successfully loaded from {os.path.abspath(filename)}")
    else:
        raise FileNotFoundError(f"{os.path.abspath(filename)} does not exist.")

def generate_class_statistics(students=ALL_STUDENTS): #by Matthew M.
    """Generates tuple containing data in the following order:
    \n num of students|num of honors students|Highest score|Lowest score|Avg Score|Avg GPA|set of all unique course codes"""
    honors_student_count = len([student for student in students if isinstance(student, HonorsStudent)])
    student_count = len([student for student in students if isinstance(student, Student)])
    allscores = [score for student in students for score in student.scores]
    
    highest_score = max(allscores)
    lowest_score = min(allscores)
    score_sum = sum(allscores)
    num_scores = len(allscores)
    overall_avg = score_sum/num_scores
    courses = set([course for student in students for course in student.courses])

    avg_gpa = sum(student.calculate_gpa()[1] for student in students) / len(students)
    return(student_count,honors_student_count,highest_score,lowest_score,overall_avg,avg_gpa,courses)

def filter_students(target_students): #by Uriel Meneses
    filted_students = []
    for student in ALL_STUDENTS:
        if target_students == "1":
            filted_students = ALL_STUDENTS
        elif target_students == "2":
            if student.get_standing() == "Dean's List":
                filted_students.append(student)
        elif target_students == "3":
            if student.get_standing() == "Good Standing":
                filted_students.append(student)
        elif target_students == "4":
            if student.get_standing() == "Probation Risk":
                filted_students.append(student)
    return filted_students

def _sort_internal_DB(): #by Matthew M.
    global ALL_STUDENTS
    ALL_STUDENTS.sort(key=lambda st: st.student_id)
    

app_is_active = True
default_students = ( #Populate ALL_STUDENTS with default info on startup
    Student(1000, "Average Joe", {"MATH201", "ENG101"}, [85.5, 80.3, 82.0, 79.7]),
    Student(1001, "Alex Mercer", {"MATH201", "ENG101"}, [66.1, 72.0, 79.0, 95.5]),
    Student(1002, "Jordan Lee", {"MATH201", "ENG101"}, [49.0, 82.5, 75.5, 63.0]),
    HonorsStudent(1003, "Ivo Robotnik", {"MATH201","ENG101", "SCI302"}, [92.0, 85.0, 92.5, 98.5], "National Society of Villains"),
    HonorsStudent(1004, "Lucy Luanne", {"AGR110","CHEM202"}, [86.5, 84.0, 91.5, 98.5], "Squirrel Wranglers of Texas")
)
for ds in default_students:
    ALL_STUDENTS.append(ds)

while app_is_active:
    menu_choice = display_menu()
    if menu_choice.strip()=="":
        print("[ERROR] Null input.")
        input("Press Enter to continue.")
        continue
    try:
        if int(menu_choice) in range(8):
            menu_choice = int(menu_choice)
            
            if menu_choice==0:
                app_is_active = False
                continue

            elif menu_choice==1: #Option 1: Add New Student Record by Matthew M.
                add_student_record()
                _sort_internal_DB()

            elif menu_choice==2: #Option 2: Compute GPA Report by Matthew M.
                _sort_internal_DB()
                print(f"{'|ID':<6}{'|Name':<25}|Average {'|Grade '}{'|GPA '}{'|Academic Standing '}")
                for s in ALL_STUDENTS:
                    print(f"|{s.student_id:04d} |{s.name:<24}|{s.calculate_average():.2f}   |{s.calculate_gpa()[0]:<6}|{s.calculate_gpa()[1]} |{s.get_standing()}")

            elif menu_choice==3: #Option 3: Display Sorted Student Roster by Macario Esparza
                sub_menu_choice = input("Filter Option \n1. All Students \n2. Dean's List \n3. Good Standing \n4. Probation\n\nSelect Filter:").strip()
                if sub_menu_choice not in ("1","2","3","4"):
                    raise ValueError("Value not accepted")
                reFilted_students = filter_students(sub_menu_choice)
                sub_menu_choice = input("Sort Options\n1. Student ID\n2. Name\n3. Gpa\n4. Average Score\n\nSelect Sort Option:").strip()
                if sub_menu_choice not in ("1","2","3","4"):
                    raise ValueError("Value not accepted")
                if sub_menu_choice == "1":
                    reFilted_students = sorted(reFilted_students, key =lambda st: st.student_id)
                elif sub_menu_choice == "2":
                    reFilted_students = sorted(reFilted_students, key =lambda st: st.name)
                elif sub_menu_choice == "3":
                    reFilted_students = sorted(reFilted_students, key =lambda st: st.calculate_gpa()[1],reverse=True)
                elif sub_menu_choice == "4":
                    reFilted_students = sorted(reFilted_students, key =lambda st: st.calculate_average(),reverse=True)

                print(f"{'|ID':<6}{'|Name':<25}{'|Grade '}{'|GPA '}{'|Academic Standing '}|Honors Program")
                for s in reFilted_students:
                    s.display_summary()

            elif menu_choice==4: #Option 4 by Uriel Meneses
                student_lookup = input("\nEnter student ID or name substring to search for: ").strip()
                search_mode = True
                if student_lookup.isdigit() and len(student_lookup) == 4:
                    search_mode = "id"
                elif student_lookup.replace(" ","").isalpha():
                    search_mode = "name"               
                else:
                    raise ValueError("Invalid input, please enter a student ID or name")
                
                
                if search_mode == "id":
                    student_lookup = int(student_lookup)
                    found_match = False
                    for student in ALL_STUDENTS:
                        if student.student_id == student_lookup:
                            student.display_summary()
                            found_match = True
                            break
                    if not found_match:
                        print("No match found.")

                elif search_mode == "name":
                    found_match = False
                    for student in ALL_STUDENTS:
                        if student_lookup.lower() in student.name.lower():
                            student.display_summary()
                            found_match = True
                            break
                    if not found_match:
                        print("No match found.")


            elif menu_choice==5: #Option 5: Class Analytics by Matthew M.
                g = generate_class_statistics()
                print(f"\n---CLASS ANALYTICS---\n\nTotal students: {g[0]}")
                print(f"Honors students: {g[1]}\nHighest score: {g[2]:.2f}\nLowest score: {g[3]:.2f}\nOverall average: {g[4]:.1f}\nAverage GPA: {g[5]:.1f}\n")
                print("Unique courses:")
                for c in g[6]:
                    print(c)
                print("-"*21)

            elif menu_choice==6:
                save_records_to_file()
            elif menu_choice==7:
                load_records_from_file()
            else:
                print("Unrecognized input.")
        else:
            print("[ERROR] Choice is not valid.")

    except Exception as error:
        #traceback.print_exc()
        print("[ERROR]", error)
    jj = input("Press Enter to continue")
    if jj.lower() == "j":
        print("This is the secret Jalen option")
