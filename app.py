from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "student_management_secret_key"

DB_NAME = "students.db"


# ---------------- DATABASE ----------------

FIELDS = {
    "specialization": "TEXT",
    "year": "TEXT",
    "section": "TEXT",
    "semester": "TEXT",
    "email": "TEXT",
    "gender": "TEXT",
    "blood_group": "TEXT",
    "father_name": "TEXT",
    "mother_name": "TEXT",
    "parent_phone": "TEXT",
    **{f"sem{i}_marks": "REAL" for i in range(1, 9)}
}


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll TEXT NOT NULL UNIQUE,
            class_name TEXT
        )
    """)

    # Add missing columns to an existing database
    existing = {
        row["name"]
        for row in conn.execute("PRAGMA table_info(students)").fetchall()
    }

    for field, data_type in FIELDS.items():
        if field not in existing:
            conn.execute(
                f"ALTER TABLE students ADD COLUMN {field} {data_type}"
            )

    conn.execute("""
        CREATE TABLE IF NOT EXISTS roadmap_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            language TEXT NOT NULL,
            topic TEXT NOT NULL,
            year TEXT,
            completed INTEGER DEFAULT 0,
            UNIQUE(student_id, language, topic)
        )
    """)

    conn.commit()
    conn.close()


# ---------------- ROADMAP DATA ----------------

LANGUAGES = [
    "C", "C++", "Python", "Java", "HTML", "CSS",
    "JavaScript", "SQL", "DSA", "PHP", "TypeScript",
    "Go", "Rust"
]

YEARS = ["1st Year", "2nd Year", "3rd Year", "4th Year"]

ROADMAPS = {
    "C": [
        ("C Basics", "Variables, data types, input and output"),
        ("Operators", "Arithmetic, logical and relational operators"),
        ("Conditions", "if, else and switch"),
        ("Loops", "for, while and do-while"),
        ("Functions", "Functions and recursion"),
        ("Arrays", "One-dimensional and two-dimensional arrays"),
        ("Strings", "String handling"),
        ("Pointers", "Pointers and memory basics"),
        ("Structures", "Structures and unions"),
        ("Mini Project", "Build a simple student record program")
    ],
    "C++": [
        ("C++ Basics", "Syntax, variables and data types"),
        ("Conditions and Loops", "Decision making and repetition"),
        ("Functions", "Functions and function overloading"),
        ("Arrays and Strings", "Working with collections"),
        ("Pointers and References", "Memory concepts"),
        ("OOP", "Classes and objects"),
        ("Inheritance", "Inheritance and polymorphism"),
        ("STL", "Vector, map, set and algorithms"),
        ("File Handling", "Read and write files"),
        ("Mini Project", "Build a library management program")
    ],
    "Python": [
        ("Python Basics", "Variables, data types and print"),
        ("Conditions", "if, elif and else"),
        ("Loops", "for and while loops"),
        ("Collections", "Lists, tuples, sets and dictionaries"),
        ("Functions", "Functions and modules"),
        ("File Handling", "Reading and writing files"),
        ("OOP", "Classes and objects"),
        ("Exceptions", "Error handling"),
        ("Libraries", "Using Python libraries"),
        ("Mini Project", "Build a student management program")
    ],
    "Java": [
        ("Java Basics", "Syntax, variables and data types"),
        ("Conditions and Loops", "Decision making and loops"),
        ("Arrays and Strings", "Array and string operations"),
        ("Methods", "Methods and parameters"),
        ("OOP", "Classes and objects"),
        ("Inheritance", "Inheritance and polymorphism"),
        ("Interfaces", "Interfaces and abstraction"),
        ("Exceptions", "Exception handling"),
        ("Collections", "List, Set and Map"),
        ("Mini Project", "Build a simple Java application")
    ],
    "HTML": [
        ("HTML Basics", "HTML document structure"),
        ("Text Elements", "Headings, paragraphs and formatting"),
        ("Links and Images", "Add links and images"),
        ("Lists and Tables", "Create lists and tables"),
        ("Forms", "Input fields and form elements"),
        ("Semantic HTML", "Header, main, section and footer"),
        ("Audio and Video", "Media elements"),
        ("Accessibility", "Accessible page structure"),
        ("SEO Basics", "Useful page metadata"),
        ("Mini Project", "Create a personal portfolio page")
    ],
    "CSS": [
        ("CSS Basics", "Selectors and properties"),
        ("Colors and Fonts", "Colors, typography and backgrounds"),
        ("Box Model", "Margin, padding and border"),
        ("Display", "Block, inline and none"),
        ("Flexbox", "Flexible layouts"),
        ("Grid", "CSS grid layouts"),
        ("Positioning", "Position and z-index"),
        ("Responsive Design", "Media queries"),
        ("Animations", "Transitions and animations"),
        ("Mini Project", "Style a portfolio website")
    ],
    "JavaScript": [
        ("JavaScript Basics", "Variables and data types"),
        ("Operators", "Expressions and operators"),
        ("Conditions", "if, else and switch"),
        ("Loops", "for and while"),
        ("Functions", "Functions and arrow functions"),
        ("Arrays and Objects", "Working with data"),
        ("DOM", "Selecting and changing page elements"),
        ("Events", "Handling user interactions"),
        ("Async JavaScript", "Promises and async/await"),
        ("Mini Project", "Build an interactive webpage")
    ],
    "SQL": [
        ("Database Basics", "Tables, rows and columns"),
        ("SELECT", "Read data from tables"),
        ("WHERE", "Filter records"),
        ("Sorting", "ORDER BY and LIMIT"),
        ("INSERT", "Add records"),
        ("UPDATE", "Modify records"),
        ("DELETE", "Remove records"),
        ("Joins", "Combine related tables"),
        ("Grouping", "GROUP BY and aggregate functions"),
        ("Mini Project", "Create a small database")
    ],
    "DSA": [
        ("Algorithm Basics", "Time and space complexity"),
        ("Arrays", "Array operations"),
        ("Strings", "String problems"),
        ("Searching", "Linear and binary search"),
        ("Sorting", "Common sorting algorithms"),
        ("Linked Lists", "Singly and doubly linked lists"),
        ("Stacks and Queues", "Linear data structures"),
        ("Trees", "Binary trees and traversals"),
        ("Graphs", "Graph basics and traversal"),
        ("Dynamic Programming", "Introductory DP problems")
    ],
    "PHP": [
        ("PHP Basics", "Syntax, variables and output"),
        ("Conditions and Loops", "Control flow"),
        ("Functions", "Creating reusable functions"),
        ("Arrays", "Working with arrays"),
        ("Forms", "Handling form data"),
        ("Sessions", "Session basics"),
        ("Database", "PHP with MySQL"),
        ("OOP", "Classes and objects"),
        ("Security Basics", "Input validation"),
        ("Mini Project", "Build a simple website")
    ],
    "TypeScript": [
        ("TypeScript Basics", "Types and variables"),
        ("Functions", "Function types"),
        ("Interfaces", "Defining object shapes"),
        ("Classes", "Classes and inheritance"),
        ("Generics", "Generic types"),
        ("Modules", "Import and export"),
        ("Enums", "Enum basics"),
        ("Type Narrowing", "Working with union types"),
        ("Async Code", "Promises and async/await"),
        ("Mini Project", "Build a small typed application")
    ],
    "Go": [
        ("Go Basics", "Variables and data types"),
        ("Conditions and Loops", "Control flow"),
        ("Functions", "Functions and multiple returns"),
        ("Arrays and Slices", "Collections"),
        ("Maps", "Key-value data"),
        ("Structs", "Custom data types"),
        ("Pointers", "Pointer basics"),
        ("Interfaces", "Interface concepts"),
        ("Goroutines", "Concurrency basics"),
        ("Mini Project", "Build a small command-line app")
    ],
    "Rust": [
        ("Rust Basics", "Variables and mutability"),
        ("Data Types", "Scalar and compound types"),
        ("Conditions and Loops", "Control flow"),
        ("Functions", "Functions and parameters"),
        ("Ownership", "Ownership fundamentals"),
        ("Borrowing", "References and borrowing"),
        ("Structs and Enums", "Custom data types"),
        ("Error Handling", "Result and Option"),
        ("Collections", "Vectors and hash maps"),
        ("Mini Project", "Build a small command-line app")
    ]
}

YEAR_PLANS = {
    "1st Year": [
        "Learn programming fundamentals",
        "Practice C or Python basics",
        "Learn HTML and CSS",
        "Understand basic mathematics and logic",
        "Complete small beginner projects"
    ],
    "2nd Year": [
        "Learn OOP using C++ or Java",
        "Study data structures and algorithms",
        "Learn SQL and database concepts",
        "Practice problem solving",
        "Build academic mini projects"
    ],
    "3rd Year": [
        "Choose a specialization",
        "Learn advanced programming",
        "Study web development or core specialization subjects",
        "Build a full-stack or domain-based project",
        "Prepare for internships"
    ],
    "4th Year": [
        "Complete a major project",
        "Practice coding interview questions",
        "Prepare resume and portfolio",
        "Practice aptitude and communication",
        "Prepare for placements or higher studies"
    ]
}


# ---------------- HOME / DASHBOARD ----------------

@app.route("/")
def home():
    conn = get_db()
    students = conn.execute(
        "SELECT * FROM students ORDER BY id DESC"
    ).fetchall()
    conn.close()

    return render_template("index.html", students=students)


# ---------------- ADD STUDENT ----------------

@app.route("/add", methods=["POST"])
def add_student():
    form = request.form

    name = form.get("name", "").strip()
    roll = form.get("roll", "").strip()

    if not name or not roll:
        flash("Student name and roll number are required.")
        return redirect(url_for("home"))

    columns = ["name", "roll", "class_name"] + list(FIELDS.keys())
    values = [
        name,
        roll,
        form.get("class_name", "").strip()
    ]

    for field in FIELDS:
        value = form.get(field, "").strip()
        if field.endswith("_marks") and value:
            try:
                number = float(value)
                if not 0 <= number <= 100:
                    raise ValueError
                value = number
            except ValueError:
                flash(f"Invalid marks entered for {field}. Use 0 to 100.")
                return redirect(url_for("home"))
        values.append(value if value != "" else None)

    placeholders = ", ".join(["?"] * len(columns))
    column_names = ", ".join(columns)

    conn = get_db()
    try:
        conn.execute(
            f"INSERT INTO students ({column_names}) VALUES ({placeholders})",
            values
        )
        conn.commit()
        flash("Student added successfully!")
    except sqlite3.IntegrityError:
        flash("This roll number already exists.")
    finally:
        conn.close()

    return redirect(url_for("home"))


# ---------------- EDIT STUDENT ----------------

@app.route("/edit/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):
    conn = get_db()

    student = conn.execute(
        "SELECT * FROM students WHERE id = ?",
        (student_id,)
    ).fetchone()

    if student is None:
        conn.close()
        flash("Student not found.")
        return redirect(url_for("home"))

    if request.method == "POST":
        form = request.form

        name = form.get("name", "").strip()
        roll = form.get("roll", "").strip()

        if not name or not roll:
            conn.close()
            flash("Name and roll number are required.")
            return redirect(url_for("edit_student", student_id=student_id))

        update_fields = {
            "name": name,
            "roll": roll,
            "class_name": form.get("class_name", "").strip()
        }

        for field in FIELDS:
            value = form.get(field, "").strip()

            if field.endswith("_marks") and value:
                try:
                    number = float(value)
                    if not 0 <= number <= 100:
                        raise ValueError
                    value = number
                except ValueError:
                    conn.close()
                    flash(f"Invalid marks entered for {field}.")
                    return redirect(
                        url_for("edit_student", student_id=student_id)
                    )

            update_fields[field] = value if value != "" else None

        assignments = ", ".join(
            f"{field} = ?" for field in update_fields
        )
        values = list(update_fields.values()) + [student_id]

        try:
            conn.execute(
                f"UPDATE students SET {assignments} WHERE id = ?",
                values
            )
            conn.commit()
            flash("Student details updated successfully!")
        except sqlite3.IntegrityError:
            flash("That roll number is already used by another student.")

        conn.close()
        return redirect(url_for("home"))

    conn.close()
    return render_template("edit.html", student=student)


# ---------------- DELETE STUDENT ----------------

@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    conn = get_db()

    conn.execute(
        "DELETE FROM roadmap_progress WHERE student_id = ?",
        (student_id,)
    )
    conn.execute(
        "DELETE FROM students WHERE id = ?",
        (student_id,)
    )

    conn.commit()
    conn.close()

    flash("Student deleted successfully.")
    return redirect(url_for("home"))


# ---------------- LEARNING ROADMAP ----------------

@app.route("/roadmap")
def roadmap():
    language = request.args.get("language", "Python")
    year = request.args.get("year", "1st Year")
    student_id = request.args.get("student_id", type=int)

    if language not in ROADMAPS:
        language = "Python"

    if year not in YEARS:
        year = "1st Year"

    conn = get_db()

    student = None
    completed_topics = set()

    if student_id:
        student = conn.execute(
            "SELECT * FROM students WHERE id = ?",
            (student_id,)
        ).fetchone()

        if student:
            rows = conn.execute("""
                SELECT topic FROM roadmap_progress
                WHERE student_id = ? AND language = ? AND completed = 1
            """, (student_id, language)).fetchall()

            completed_topics = {row["topic"] for row in rows}
        else:
            student_id = None

    conn.close()

    topics = [
        {
            "title": title,
            "description": description,
            "completed": title in completed_topics
        }
        for title, description in ROADMAPS[language]
    ]

    completed_count = sum(
        1 for topic in topics if topic["completed"]
    )

    return render_template(
        "roadmap.html",
        languages=LANGUAGES,
        years=YEARS,
        selected_year=year,
        selected_language=language,
        selected=language,
        topics=topics,
        year_plan=YEAR_PLANS[year],
        student=student,
        student_id=student_id,
        completed_count=completed_count
    )


# ---------------- UPDATE ROADMAP PROGRESS ----------------

@app.route("/update_roadmap_progress", methods=["POST"])
def update_roadmap_progress():
    student_id = request.form.get("student_id", type=int)
    language = request.form.get("language", "")
    topic = request.form.get("topic", "")
    year = request.form.get("year", "1st Year")
    completed = request.form.get("completed") == "1"

    if (
        not student_id
        or language not in ROADMAPS
        or year not in YEARS
        or topic not in [item[0] for item in ROADMAPS.get(language, [])]
    ):
        flash("Invalid roadmap update.")
        return redirect(url_for("home"))

    conn = get_db()

    student = conn.execute(
        "SELECT id FROM students WHERE id = ?",
        (student_id,)
    ).fetchone()

    if not student:
        conn.close()
        flash("Student not found.")
        return redirect(url_for("home"))

    conn.execute("""
        INSERT INTO roadmap_progress
            (student_id, language, topic, year, completed)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(student_id, language, topic)
        DO UPDATE SET
            year = excluded.year,
            completed = excluded.completed
    """, (
        student_id,
        language,
        topic,
        year,
        1 if completed else 0
    ))

    conn.commit()
    conn.close()

    flash("Roadmap progress updated!")

    return redirect(url_for(
        "roadmap",
        student_id=student_id,
        language=language,
        year=year
    ))


# ---------------- START APPLICATION ----------------

create_table()

if __name__ == "__main__":
    print("Database ready!")
    print("Starting Student Management Website...")
    app.run(debug=True)
