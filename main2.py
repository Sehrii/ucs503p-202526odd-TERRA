from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)
DB_PATH = 'draft8.db'

ALL_PREFERENCES = [
    "Religious", "Party", "Nature", "Historical", "Adventure",
    "Cultural", "Sports", "Music", "Art", "Food", "Theatre", "Shopping",
    "Technology", "Science", "Wellness", "Photography", "Film", "Dance",
    "Education", "Festival"
]

@app.route("/")
def home():
    return redirect("/add_event")
# Route to display the form
@app.route("/add_event", methods=["GET", "POST"])
def add_event():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Fetch cities to populate dropdown
    cursor.execute("SELECT city_id, name FROM City")  # Assuming City table exists
    cities = cursor.fetchall()
    conn.close()

    if request.method == "POST":
        name = request.form['name']
        city_id = request.form['city']
        preference = request.form['preference']
        crowd_level = request.form['crowd_level']
        ticket_price = request.form['ticket_price']
        timings = request.form['timings']

        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()

            # Get preference_id from Preferences table
            cursor.execute("SELECT preference_id FROM Preferences WHERE preference_type=?", (preference,))
            pref_row = cursor.fetchone()
            if not pref_row:
                return f"Preference '{preference}' not found in database!", 400
            preference_id = pref_row[0]

            cursor.execute("""
                INSERT INTO Events (name, city_id, preference_id, crowd_level, ticket_price, timings)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (name, city_id, preference_id, crowd_level, ticket_price, timings))
            conn.commit()
            conn.close()
            return redirect("/add_event?success=1")
        except Exception as e:
            return f"Error inserting event: {e}"

    return render_template("add_event.html", preferences=ALL_PREFERENCES, cities=cities)


if __name__ == "__main__":
    app.run(debug=True, port=1300)
