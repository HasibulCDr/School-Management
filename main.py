# School Management Systemt

import json
from abc import ABC, abstractmethod
from pathlib import Path

Database = "School_Management_Data.json"
Data = {"Students": [], "Teachers": []}

if Path(Database).exists():
    with open(Database, "r") as dfile:
        content = dfile.read()
        if content:
            Data = json.loads(content)

def save():
    with open(Database, "w") as f:
        json.dump(Data, f, indent=4)


class Management(ABC):

    @abstractmethod
    def Roles(self):
        pass

    @abstractmethod
    def Register(self):
        pass

    @abstractmethod
    def details(self):
        pass

    @staticmethod
    def validate_email(email):
        if "@" in email and "." in email:
            return True
        else:
            return False

class Students(Management):

    def Roles(self):
        return "Students"

    def Register(self):
        Name = input("Enter your name: ")
        Rollno = input("Enter your roll number: ")
        age = int(input("Enter your age: "))
        email = input("Enter your email: ")

        if not Management.validate_email(email):
            print("Invalid Credentials")
            return

        for i in Data["Students"]:
            if i ['Rollno'] == Rollno:
                print("Roll number already exists.")
                return

        Data["Students"].append({
            "name": Name,
            "Rollno": Rollno,
            "age": age,
            "email": email,
            "grade": {}
        })

        save()
        print(f"{Name} registered as Student.")

    def get_grade(self):
        roll_num = input('Enter your roll number: ')
        subject = input("Enter subject: ")
        marks = float(input("Enter your marks: "))

        for i in Data["Students"]:
            if i["Rollno"] == roll_num:
                i["grade"][subject] = marks
                save()
                print("grade added.")
                return
        print("Student not found.")

    def details(self):
        Rollnum = input("Enter your roll number: ")

        for i in Data["Students"]:
            if i["Rollno"] == Rollnum:
                grade = i["grade"]
                get_ave = sum(grade.values()) /len(grade) if grade else 0

                print(f"Your name: {i["name"]}")
                print(f"Roll number: {i["Rollno"]}")
                print(f"Your grade: {grade}")
                print(f"Average: {get_ave} ")
                return


class Teachers(Management):
    
    def Roles(self):
        return "Teachers"

    def Register(self):
        Nam = input("Enter your name: ")
        Email = input("Enter your email: ")
        Age = int(input("Enter your age: "))
        subject = input("Enter Subject: ")
        emp_id = input("Enter your employee id: ")

        if not Management.validate_email(Email):
            print("Invalid email choose different.")
            return

        for i in Data["Teachers"]:
            if i ["empID"] == emp_id:
                print("Id already exist choose diffrent one.")
                return

        Data["Teachers"].append({
            "name": Nam,
            "email": Email,
            "age": Age,
            "subject": subject,
            "empID": emp_id
        })

        save()
        print(f"{Nam} registered as Teacher.")

    def details(self):
        CanId = input("Enter employee id: ")

        for i in Data["Teachers"]:
            if i["empID"] == CanId:
                print(f" Name: {i["name"]}")
                print(f" Age: {i["age"]}")
                print(f" Subject: {i["subject"]}")
                return
            print("Candidate not found")
    

print("Press 1 to Register as a Student.")
print("Press 2 to Register as a Teacher.")
print("Press 3 to Show Student Grades.")
print("Press 4 to Show Student Details.")
print("Press 5 to Show Teacher Details.")

Choice = int(input("Choose and option:  "))

student = Students()
teacher = Teachers()

if Choice == 1:
    student.Register()
if Choice == 2:
    teacher.Register()
if Choice == 3:
    student.get_grade()
if Choice == 4:
    student.details()
if Choice == 5:
    teacher.details()