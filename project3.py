class Student():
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
        print(f"{f'{self.student_id:04d}':<10}{self.name:<25}{self.calculate_gpa()[0]:<5}{self.calculate_gpa()[1]:<4}")

class HonorsStudent(Student):
    def __init__(self, sid=0000, n="Default", c={"N/A"}, s=[100], h="IDK"):
        Student.__init__(self, sid, n, c, s)
        self.honors_program = h

    def display_summary(self):
        print(f"{f'{self.student_id:04d}':<10}{self.name:<25}{self.calculate_gpa()[0]:<5}{self.calculate_gpa()[1]:<4}| {self.honors_program}")

def display_menu():
    print("\nMENU:\n1. Add New Student Record\n2. Compute GPA Report\n3. Display Sorted Student Roster")
    print("4. Search for Student Record\n5. Class Analytics\n6. Save Records\n7. Load Records\n0. Exit")


GRADE_BOUNDARIES = tuple([90.0, 80.0, 70.0, 60.0]) #create tuple for grade boundaries, i hope i did this right
WEIGHTED_GPAS = tuple([4.0, 3.0, 2.0, 1.0])        #tuple for gpas on a 4.0 scale
GRADE_LETTERS = tuple(["A", "B", "C", "D"])        #tuple for letter grades
ALL_STUDENTS = [
    Student(1000, "Average Joe", {"MATH201", "ENG101"}, [85.5, 80.3, 82.0, 79.7]),
    Student(1001, "Alex Mercer", {"MATH201", "ENG101"}, [66.1, 72.0, 79.0, 95.5]),
    Student(1002, "Jordan Lee", {"MATH201", "ENG101"}, [49.0, 82.5, 75.5, 63.0]),
    HonorsStudent(1003, "Ivo Robotnik", {"MATH201","ENG101", "SCI302"}, [92.0, 85.0, 92.5, 98.5], "National Society of Villains"),
    HonorsStudent(1004, "Lucy Luanne", {"AGR110","CHEM202"}, [86.5, 84.0, 91.5, 98.5], "Squirrel Wranglers of Texas")
]

app_is_active = True


while app_is_active:
    display_menu()
    menu_choice = input()

    try:
        if int(menu_choice) in range(8):
            menu_choice = int(menu_choice)
            if menu_choice==0:
                app_is_active = False
                continue
            elif menu_choice==1:
                for s in ALL_STUDENTS:
                    s.display_summary()
    except Exception as error:
        print("[ERROR]", error)
    input("Press Enter to continue")