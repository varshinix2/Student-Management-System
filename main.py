import tkinter as tk
from tkinter import messagebox
import json
import os

FILE = "students.json"

def load_students():
    if os.path.exists(FILE):
        with open(FILE, "r") as f:
            return json.load(f)
    return []

students = load_students()

def save_students():
    with open(FILE, "w") as f:
        json.dump(students, f, indent=4)

def clear_fields():
    name_entry.delete(0, tk.END)
    roll_entry.delete(0, tk.END)
    course_entry.delete(0, tk.END)

def add_student():
    name = name_entry.get().strip()
    roll = roll_entry.get().strip()
    course = course_entry.get().strip()

    if not name or not roll or not course:
        messagebox.showerror("Error", "Fill all details")
        return

    if any(s["roll"] == roll for s in students):
        messagebox.showerror("Error", "Roll number already exists")
        return

    students.append({
        "name": name,
        "roll": roll,
        "course": course
    })

    save_students()
    clear_fields()
    view_students()
    messagebox.showinfo("Success", "Student Added!")

def view_students():
    result.delete("1.0", tk.END)

    if not students:
        result.insert(tk.END, "No students found!")
        return

    for s in students:
        result.insert(
            tk.END,
            f"Name: {s['name']}\n"
            f"Roll: {s['roll']}\n"
            f"Course: {s['course']}\n"
            "--------------------------\n"
        )

def update_student():
    roll = roll_entry.get().strip()

    for s in students:
        if s["roll"] == roll:
            name = name_entry.get().strip()
            course = course_entry.get().strip()

            if not name or not course:
                messagebox.showerror(
                    "Error", "Enter new name and course"
                )
                return

            s["name"] = name
            s["course"] = course

            save_students()
            clear_fields()
            view_students()
            messagebox.showinfo("Success", "Student Updated!")
            return

    messagebox.showerror("Error", "Student Not Found!")

def delete_student():
    roll = roll_entry.get().strip()

    for s in students:
        if s["roll"] == roll:
            if messagebox.askyesno(
                "Confirm", "Delete this student?"
            ):
                students.remove(s)
                save_students()
                clear_fields()
                view_students()
                messagebox.showinfo(
                    "Success", "Student Deleted!"
                )
            return

    messagebox.showerror("Error", "Student Not Found!")

root = tk.Tk()
root.title("Student Management System")
root.geometry("600x650")
root.configure(bg="#eaf2f8")

tk.Label(
    root,
    text="STUDENT MANAGEMENT SYSTEM",
    font=("Arial", 20, "bold"),
    bg="#eaf2f8",
    fg="#154360"
).pack(pady=20)

form = tk.Frame(root, bg="#eaf2f8")
form.pack()

tk.Label(form, text="Student Name", bg="#eaf2f8").grid(row=0, column=0, pady=8)
name_entry = tk.Entry(form, width=30)
name_entry.grid(row=0, column=1)

tk.Label(form, text="Roll Number", bg="#eaf2f8").grid(row=1, column=0, pady=8)
roll_entry = tk.Entry(form, width=30)
roll_entry.grid(row=1, column=1)

tk.Label(form, text="Course", bg="#eaf2f8").grid(row=2, column=0, pady=8)
course_entry = tk.Entry(form, width=30)
course_entry.grid(row=2, column=1)

buttons = tk.Frame(root, bg="#eaf2f8")
buttons.pack(pady=20)

tk.Button(
    buttons, text="Add Student",
    width=18, command=add_student
).grid(row=0, column=0, padx=5, pady=5)

tk.Button(
    buttons, text="View Students",
    width=18, command=view_students
).grid(row=0, column=1, padx=5, pady=5)

tk.Button(
    buttons, text="Update Student",
    width=18, command=update_student
).grid(row=1, column=0, padx=5, pady=5)

tk.Button(
    buttons, text="Delete Student",
    width=18, command=delete_student
).grid(row=1, column=1, padx=5, pady=5)

tk.Button(
    buttons, text="Clear Fields",
    width=18, command=clear_fields
).grid(row=2, column=0, padx=5, pady=5)

result = tk.Text(root, height=15, width=60)
result.pack(pady=15)

view_students()

root.mainloop()