
from flask import Flask, request, render_template_string
import sqlite3
from difflib import SequenceMatcher

app = Flask(__name__)


def init_db():
    conn = sqlite3.connect("data.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            normalized TEXT UNIQUE NOT NULL
        )
    """)

    conn.commit()
    conn.close()


@app.route("/", methods=["GET", "POST"])
def home():
    message = ""
    pending = ""

    conn = sqlite3.connect("data.db")
    cursor = conn.cursor()

    if request.method == "POST":

        delete_id = request.form.get("delete_id")

        value = request.form.get("data", "").strip()
        confirm = request.form.get("confirm", "").strip()

        if delete_id:
            cursor.execute(
                "DELETE FROM records WHERE id = ?",
                (delete_id,)
            )
            conn.commit()
            message = "Record deleted successfully!"

        elif confirm:
            normalized = confirm.casefold()

            try:
                cursor.execute(
                    "INSERT INTO records (data, normalized) VALUES (?, ?)",
                    (confirm, normalized)
                )
                conn.commit()
                message = "Verified data added successfully!"

            except sqlite3.IntegrityError:
                message = "Duplicate data already exists!"

        elif value:

            normalized = value.casefold()

            cursor.execute(
                "SELECT data FROM records WHERE normalized = ?",
                (normalized,)
            )

            exact = cursor.fetchone()

            if exact:
                message = "Duplicate data detected! Not added."

            else:
                cursor.execute("SELECT data FROM records")
                all_records = cursor.fetchall()

                similar = [
                    item[0] for item in all_records
                    if SequenceMatcher(
                        None,
                        normalized,
                        item[0].casefold()
                    ).ratio() >= 0.70
                ]

                if similar:
                    message = "Possible duplicate! Please verify."
                    pending = value

                else:
                    cursor.execute(
                        "INSERT INTO records (data, normalized) VALUES (?, ?)",
                        (value, normalized)
                    )
                    conn.commit()
                    message = "Unique data added successfully!"

    search = request.args.get("search", "").strip()

    if search:
        cursor.execute(
            "SELECT data, id FROM records WHERE data LIKE ?",
            ("%" + search + "%",)
        )
    else:
        cursor.execute("SELECT data, id FROM records")

    records = cursor.fetchall()
    total_records = len(records)
    conn.close()

    return render_template_string(
        HTML,
        message=message,
        records=records,
        pending=pending,
        total_records=total_records
    )


HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Data Redundancy Removal System</title>
    <style>
        body {
            font-family: Arial;
            background: #eef2f7;
            text-align: center;
            padding: 40px;
        }
        .container {
            background: white;
            padding: 30px;
            max-width: 650px;
            margin: auto;
            border-radius: 12px;
        }
        input {
            padding: 12px;
            width: 70%;
            margin: 8px;
        }
        button {
            padding: 12px;
            background: #2563eb;
            color: white;
            border: none;
            cursor: pointer;
        }
        .delete {
            background: #dc2626;
        }
        li {
            padding: 8px;
        }
    </style>
</head>

<body>
<div class="container">
<div class="card">
    <h2>Dashboard Overview</h2>

    <h3>Total Stored Records</h3>

    <h1 style="color:#2563eb; font-size:40px;">
        {{ total_records }}
    </h1>

    <p>Records currently available in database</p>
</div>
    <h1>Data Redundancy Removal System</h1>

    <h3>Add New Data</h3>

    <form method="POST">
        <input name="data" placeholder="Enter your data" required>
        <button type="submit">Check Data</button>
    </form>

    <h3>{{ message }}</h3>

    {% if pending %}
    <p>Possible duplicate found: {{ pending }}</p>

    <form method="POST">
        <input type="hidden" name="confirm" value="{{ pending }}">
        <button type="submit">Add Anyway</button>
    </form>
    {% endif %}

    <hr>

    <h3>Search Records</h3>

    <form method="GET">
        <input name="search" placeholder="Search stored data">
        <button type="submit">Search</button>
    </form>

    <h3>Stored Records</h3>

    <ul>
    {% for item in records %}
        <li>
            {{ item[0] }}

            <form method="POST" style="display:inline;">
                <input type="hidden" name="delete_id" value="{{ item[1] }}">
                <button class="delete" type="submit">Delete</button>
            </form>
        </li>
    {% endfor %}
    </ul>

</div>
</body>
</html>
"""
HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Data Redundancy Removal System</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">

    <style>
        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: #f1f5f9;
            color: #1e293b;
        }

        header {
            background: #1e40af;
            color: white;
            padding: 25px;
            text-align: center;
        }

        header h1 {
            margin: 0;
            font-size: 27px;
        }

        header p {
            margin-bottom: 0;
            color: #dbeafe;
        }

        .container {
            max-width: 900px;
            margin: 35px auto;
            padding: 20px;
        }

        .card {
            background: white;
            padding: 25px;
            margin-bottom: 22px;
            border-radius: 12px;
            box-shadow: 0 3px 12px rgba(0,0,0,0.06);
        }

        h2 {
            color: #1e40af;
            margin-top: 0;
        }

        input {
            width: 70%;
            padding: 13px;
            border: 1px solid #cbd5e1;
            border-radius: 7px;
            margin: 8px 0;
        }

        button {
            padding: 12px 20px;
            background: #2563eb;
            color: white;
            border: none;
            border-radius: 7px;
            cursor: pointer;
        }

        button:hover {
            background: #1d4ed8;
        }

        .delete {
            background: #dc2626;
        }

        .delete:hover {
            background: #b91c1c;
        }

        .message {
            color: #166534;
            font-weight: bold;
        }

        li {
            padding: 12px;
            margin: 8px 0;
            background: #f8fafc;
            border-radius: 7px;
            list-style: none;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        footer {
            text-align: center;
            padding: 20px;
            color: #64748b;
        }

        @media(max-width:600px) {
            input {
                width: 100%;
            }

            li {
                flex-wrap: wrap;
                gap: 10px;
            }
        }
    </style>
</head>

<body>

<header>
    <h1>Data Redundancy Removal System</h1>
    <p>Smart Data Management & Duplicate Detection</p>
</header>

<div class="container">

    <div class="card">
        <h2>Add New Data</h2>

        <form method="POST">
            <input name="data"
                   placeholder="Enter your data"
                   required>
            <button type="submit">Check Data</button>
        </form>

        <p class="message">{{ message }}</p>

        {% if pending %}
        <p>Possible duplicate found: {{ pending }}</p>

        <form method="POST">
            <input type="hidden" name="confirm"
                   value="{{ pending }}">
            <button type="submit">Add Anyway</button>
        </form>
        {% endif %}
    </div>

    <div class="card">
        <h2>Search Records</h2>

        <form method="GET">
            <input name="search"
                   placeholder="Search stored data">
            <button type="submit">Search</button>
        </form>
    </div>

    <div class="card">
        <h2>Stored Records</h2>

        <ul>
        {% for item in records %}
            <li>
                <span>{{ item[0] }}</span>

                <form method="POST">
                    <input type="hidden"
                           name="delete_id"
                           value="{{ item[1] }}">
                    <button class="delete"
                            type="submit">Delete</button>
                </form>
            </li>
        {% endfor %}
        </ul>

        {% if not records %}
        <p>No records found.</p>
        {% endif %}
    </div>

</div>

<footer>
    Data Redundancy Removal System | Python Flask Project
</footer>

</body>
</html>
"""

if __name__ == "__main__":
    init_db()
    print("Flask server starting...")
    app.run(host="127.0.0.1", port=5000, debug=True)