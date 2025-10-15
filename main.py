from flask import Flask, render_template, redirect, request, session, url_for
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Add secret key for session

DB_PATH = 'draft9.db'


# -------------------- Utility functions --------------------
def get_top_20_markets_by_rating(city_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT market_id, name, type, specialty, rating
        FROM Market
        WHERE city_id = ?
        ORDER BY rating DESC
        LIMIT 20
    ''', (city_id,))
    top_markets = [list(row) for row in cursor.fetchall()]
    conn.close()
    return top_markets


def get_top_20_events_by_preference(user_preferences, city_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    if not user_preferences:
        cursor.execute('''
            SELECT event_id, name, crowd_level, ticket_price, timings
            FROM Events
            WHERE city_id = ?
            ORDER BY ticket_price DESC
            LIMIT 20
        ''', (city_id,))
    else:
        placeholders = ','.join(['?'] * len(user_preferences))
        query = f'''
            SELECT e.event_id, e.name, e.crowd_level, e.ticket_price, e.timings
            FROM Events e
            JOIN Preferences p ON e.preference_id = p.preference_id
            WHERE e.city_id = ? AND p.preference_type IN ({placeholders})
            ORDER BY e.ticket_price DESC
            LIMIT 20
        '''
        cursor.execute(query, (city_id, *user_preferences))
    events = cursor.fetchall()
    conn.close()
    return events


def user_pass_check(username, password):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM Users WHERE username = ? AND password = ?", (username, password))
    result = cursor.fetchone()
    conn.close()
    return result is not None


# -------------------- Routes --------------------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/create", methods=["POST", "GET"])
def create():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT preference_id, preference_type FROM Preferences")
    preferences = [{"preference_id": row[0], "preference_type": row[1]} for row in cursor.fetchall()]

    if request.method == "POST":
        username = request.form.get('username')
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('pass')
        selected_preferences = request.form.getlist('preferences[]')

        # Insert user
        cursor.execute(
            "INSERT INTO Users (username, name, email, password) VALUES (?, ?, ?, ?)",
            (username, name, email, password)
        )
        user_id = cursor.lastrowid

        # Insert user preferences
        for pref_id in selected_preferences:
            cursor.execute(
                "INSERT INTO User_Preference (user_id, preference_id) VALUES (?, ?)",
                (user_id, pref_id)
            )

        conn.commit()
        conn.close()
        return redirect('/')

    conn.close()
    return render_template('create.html', preferences=preferences)


@app.route("/login", methods=["POST", "GET"])
def login():
    if request.method == "POST":
        username = request.form['username']
        password = request.form['password']

        if user_pass_check(username, password):
            return redirect(f"/HOME/{username}")
        else:
            return redirect("/login_error")

    return render_template('login.html')


@app.route("/login_error")
def login_error():
    return render_template("loginError.html")


@app.route("/HOME/<user>", methods=["POST", "GET"])
def HOME(user):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT user_id FROM Users WHERE username = ?", (user,))
        user_row = cursor.fetchone()
        if not user_row:
            conn.close()
            return "User not found", 404
        user_id = user_row[0]

        cursor.execute("""
            SELECT preference_type 
            FROM Preferences 
            JOIN User_Preference ON Preferences.preference_id = User_Preference.preference_id 
            WHERE User_Preference.user_id = ?
        """, (user_id,))
        prefs = [row[0] for row in cursor.fetchall()]

        selected_city = None
        if request.method == "POST":
            selected_city = request.form.get("place")
            conn.close()
            return redirect(f'/HOME/{user}/{selected_city}')

        conn.close()
        return render_template("HOME.html", USER=user, PREFS=prefs, SELECTED_CITY=selected_city)
    except Exception as e:
        return f"Error: {e}"


@app.route("/HOME/<user>/<city>")
def MarketOrVisit(user, city):
    return render_template("MarketorVisit.html", user=user, city=city)


@app.route("/cabs/<city>")
def cabs(city):
    city_mapping = {'delhi': 1, 'shimla': 2, 'patiala': 3}
    city_id = city_mapping.get(city.lower())
    if not city_id:
        return "City not found", 404

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT driver_name, car_name, rating, phone_number FROM Cab WHERE city_id=?", (city_id,))
    cabs = cursor.fetchall()
    conn.close()
    return render_template("cabs.html", cabs=cabs, city=city)


# -------------------- Marketplace --------------------
@app.route('/marketplace/<user>/<city>', methods=['GET', 'POST'])
def marketplace(user, city):
    city_dict = {'delhi': 1, 'shimla': 2, 'patiala': 3}
    page = int(request.args.get('page', 0))

    if city.lower() not in city_dict:
        return f"City '{city}' not found", 404

    all_markets = get_top_20_markets_by_rating(city_dict[city.lower()])
    per_page = 1
    start = page * per_page
    end = start + per_page
    markets = all_markets[start:end]
    has_more = end < len(all_markets)

    if request.method == 'POST':
        selected_market_id = request.form.get('selected_market_id')
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT user_id FROM Users WHERE username=?", (user,))
        user_row = cursor.fetchone()
        if not user_row:
            conn.close()
            return f"User '{user}' not found", 404
        user_id = user_row[0]
        visit_date = datetime.now().date()
        cursor.execute("INSERT INTO History (user_id, market_id, event_id, visit_date) VALUES (?, ?, NULL, ?)",
                       (user_id, selected_market_id, visit_date))
        conn.commit()
        conn.close()
        return redirect(url_for('marketplace', user=user, city=city, page=page + 1))

    return render_template('recommendations.html', user=user, city=city, markets=markets, page=page, has_more=has_more)


# -------------------- Visiting Places (Events) --------------------
@app.route('/events/<user>/<city>', methods=['GET', 'POST'])
def visiting_places(user, city):
    city_dict = {'delhi': 1, 'shimla': 2, 'patiala': 3}
    page = int(request.args.get('page', 0))

    if city.lower() not in city_dict:
        return f"City '{city}' not found", 404

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT user_id FROM Users WHERE username=?", (user,))
    user_row = cursor.fetchone()
    if not user_row:
        conn.close()
        return f"User '{user}' not found", 404
    user_id = user_row[0]

    cursor.execute("""
        SELECT p.preference_type
        FROM Preferences p
        JOIN User_Preference up ON p.preference_id = up.preference_id
        WHERE up.user_id = ?
    """, (user_id,))
    user_preferences = [row[0] for row in cursor.fetchall()]

    all_events = get_top_20_events_by_preference(user_preferences, city_dict[city.lower()])
    per_page = 1
    start = page * per_page
    end = start + per_page
    events = all_events[start:end]
    has_more = end < len(all_events)

    if request.method == 'POST':
        selected_event_id = request.form.get('selected_event_id')
        visit_date = datetime.now().date()
        cursor.execute("INSERT INTO History (user_id, market_id, event_id, visit_date) VALUES (?, NULL, ?, ?)",
                       (user_id, selected_event_id, visit_date))
        conn.commit()
        conn.close()
        return redirect(url_for('visiting_places', user=user, city=city, page=page + 1))

    conn.close()
    return render_template('visiting_places.html', user=user, city=city, events=events, page=page, has_more=has_more)


# -------------------- History --------------------
@app.route('/history/<user>', methods=['GET'])
def history(user):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT user_id FROM Users WHERE username=?", (user,))
    user_row = cursor.fetchone()
    if not user_row:
        conn.close()
        return f"User '{user}' not found", 404
    user_id = user_row[0]

    cursor.execute("""
        SELECT 'Market', M.name, M.type, M.specialty, H.visit_date
        FROM History H
        JOIN Market M ON H.market_id = M.market_id
        WHERE H.user_id = ? AND H.market_id IS NOT NULL
    """, (user_id,))
    market_history = cursor.fetchall()

    cursor.execute("""
        SELECT 'Event', E.name, NULL, NULL, H.visit_date
        FROM History H
        JOIN Events E ON H.event_id = E.event_id
        WHERE H.user_id = ? AND H.event_id IS NOT NULL
    """, (user_id,))
    event_history = cursor.fetchall()

    conn.close()
    full_history = market_history + event_history
    full_history.sort(key=lambda x: x[4], reverse=True)

    return render_template('history.html', user=user, history_rows=full_history)


@app.route("/regis/",methods=['GET'])
def regis():
    return render_template('regis.html')

@app.route("/create_event", methods=["GET", "POST"])
def create_event():
    if request.method == "POST":
        category = request.form.get("category")
        sport_type = request.form.get("sport_type")
        event_name = request.form.get("event_name")
        date = request.form.get("date")
        description = request.form.get("description")
        project_description = request.form.get("project_description")

        # Save or print for now
        print({
            "category": category,
            "sport_type": sport_type,
            "event_name": event_name,
            "date": date,
            "description": description,
            "project_description": project_description
        })

        return "Event created successfully!"

    return render_template("create_event.html")

if __name__ == "__main__":
    app.run(debug=True, port=1200)