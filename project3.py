import csv
import os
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
        avg = self.calculate_average()
        qux  = "Good Standing"
        if avg < probation_cutoff:
            qux = "Probation Risk"
        elif avg >= deans_cutoff:
            qux = "Dean's List"
        return qux

    def display_summary(self):
        print(f"{f'{self.student_id:04d}':<6}{self.name:<25}{self.calculate_gpa()[0]:<5}{self.calculate_gpa()[1]:<4}")

class HonorsStudent(Student): #by Matthew M.
    def __init__(self, sid=0000, n="Default", c={"N/A"}, s=[100], h="IDK"):
        Student.__init__(self, sid, n, c, s)
        self.honors_program = h

    def display_summary(self):
        print(f"{f'{self.student_id:04d}':<6}{self.name:<25}{self.calculate_gpa()[0]:<5}{self.calculate_gpa()[1]:<4}| {self.honors_program}")

def display_menu(): #by Matthew M.
    print("\nMENU:\n1. Add New Student Record\n2. Compute GPA Report\n3. Display Sorted Student Roster")
    print("4. Search for Student Record\n5. Class Analytics\n6. Save Records\n7. Load Records\n0. Exit")
    return input("\nSelect menu option (0-7): ")

def validate_student_name(full_name): #by Matthew M.
    """Input: String containing full name
    \nReturns: Formatted name with Title-cased name and intact hyphens"""

    qux = [n.title() for n in full_name.strip().split()]
    fred = " ".join(qux)
    if len(qux) == 1:
        raise ValueError(f"Cannot only have one name: \"{qux[0]}\".")
    if len(fred) !=0:
        for char in fred:
            if not (char.isalpha() or char in ("-"," ")):
                raise ValueError(f"Name can only contain alphabetic characters and hyphens. \"{fred}\"")
    else:
        raise ValueError("Name cannot be empty.")
    
    return fred

def add_student_record(students=None): #by Matthew M. -P.S. I don't know why we need a students parameter for this function
    while True:
        tsid = input("Input 4-digit student ID: ")
        if not (tsid.isdigit() and len(tsid)==4): #Validation for correct ID format
            print(f"{tsid} is not a valid ID.")
        else:
            break
    
    tsid = int(tsid)
    for student in ALL_STUDENTS: #Check for existing student with matching ID, raise error if present
        if tsid == student.student_id:
            raise ValueError(f"ID {tsid} already exists ({student.name}).")

    tname = validate_student_name(input("Student Name: "))
    tcourses = set([c.upper() for c in input("Enter course names separates by commas: ").strip().replace(","," ").split()])
    tscores = []
    for sc in input("Enter grades separated by commas: ").strip().replace(" ","").replace(","," ").split(): #Kind of convoluted but it makes sense I promise
        if (sc.count('.') <=1 and sc.replace('.','').isdigit() and (0 <= float(sc) <= 100)): #Validate if each grade entered is numeric and contains one or fewer decimal points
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

        ALL_STUDENTS.append( HonorsStudent(tsid,tname,tcourses,tscores, t_honsoc) )
        print(f"Successfully added student {tsid}: {tname}")
    else:
        ALL_STUDENTS.append( Student(tsid,tname,tcourses,tscores) )
        print(f"Successfully added student {tsid}: {tname}")

def save_records_to_file(students=None,filename ="students.csv"): #by Matthew M. -P.S. Ditto previous P.S.
    rows = []
    for student in ALL_STUDENTS:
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
            elif menu_choice==1:
                add_student_record()
            elif menu_choice==2:
                for s in ALL_STUDENTS:
                    s.display_summary()
            elif menu_choice==3:
                pass
            elif menu_choice==6:
                save_records_to_file()
            elif menu_choice==7:
                load_records_from_file()
            else:
                print("Unrecognized input.")
        else:
            print("[ERROR] Choice is not valid.")

    except Exception as error:
        print("[ERROR]", error)
    input("Press Enter to continue")