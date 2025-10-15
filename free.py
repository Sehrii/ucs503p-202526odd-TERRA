import sqlite3

# Connect to database
frame = sqlite3.connect("draft9.db")
ptr = frame.cursor()

# ---------------------------- Users ----------------------------
ptr.execute("""
CREATE TABLE IF NOT EXISTS Users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(100),
    name VARCHAR(100),
    email VARCHAR(100),
    password VARCHAR(100)
);
""")

# ---------------------------- Preferences ----------------------------
ptr.execute("""
CREATE TABLE IF NOT EXISTS Preferences (
    preference_id INTEGER PRIMARY KEY AUTOINCREMENT,
    preference_type VARCHAR(100),
    description TEXT
);
""")

# Insert all preferences (old + new)
preferences = [
    ("Religious", "Temples, churches, mosques, spiritual retreats"),
    ("Party", "Clubs, pubs, nightlife hubs"),
    ("Nature", "Parks, lakes, gardens, trekking spots"),
    ("Historical", "Forts, museums, monuments"),
    ("Adventure", "Ziplining, rafting, hiking trails, adventure parks"),
    ("Cultural", "Local art, traditions, festivals, performances"),
    ("Shopping", "Street markets, handicrafts, fashion, souvenirs"),
    ("Food & Dining", "Cafes, food courts, fine dining, street food"),
    ("Local Experience", "Traditional areas, local crafts, cultural bazaars"),
    ("Budget-Friendly", "Affordable options for travelers"),
    ("Luxury", "Upscale boutiques, fine dining, high-end experiences"),
    ("Crowd Preference", "Low/Medium/High crowded events or locations"),
    ("Climate Preference", "Hot, cold, pleasant climates"),
    ("Sports & Outdoor", "Local sports events, fitness, outdoor activities"),
    ("Romantic/Leisure", "Cafes, scenic views, quiet locations"),
    ("Educational/Informative", "Museums, memorials, learning experiences"),
    ("Family-Friendly", "Safe and calm places for families"),
    ("Festival/Seasonal", "Events changing by season or festival")
]

ptr.executemany("""
INSERT INTO Preferences (preference_type, description) VALUES (?, ?)
""", preferences)

# ---------------------------- User_Preference ----------------------------
ptr.execute("""
CREATE TABLE IF NOT EXISTS User_Preference (
    user_pref_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INT,
    preference_id INT,
    FOREIGN KEY (user_id) REFERENCES Users(user_id),
    FOREIGN KEY (preference_id) REFERENCES Preferences(preference_id)
);
""")

# ---------------------------- City ----------------------------
ptr.execute("""
CREATE TABLE IF NOT EXISTS City (
    city_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100),
    state VARCHAR(100),
    climate VARCHAR(50),
    avg_price DECIMAL(10, 2),
    estimated_time VARCHAR(50),
    description TEXT
);
""")

cities = [
    ("Delhi", "Delhi", "Hot and Humid", 2000.00, "3-5 days", "Capital of India, known for its historical monuments and vibrant culture."),
    ("Shimla", "Himachal Pradesh", "Cold and Pleasant", 3500.00, "2-4 days", "Hill station with colonial architecture and scenic views."),
    ("Patiala", "Punjab", "Hot in Summer, Mild in Winter", 1500.00, "1-2 days", "City famous for its heritage, traditional attire, and food.")
]

ptr.executemany("""
INSERT INTO City (name, state, climate, avg_price, estimated_time, description)
VALUES (?, ?, ?, ?, ?, ?)
""", cities)

# ---------------------------- Events (formerly Visiting_Sight) ----------------------------
ptr.execute("""
CREATE TABLE IF NOT EXISTS Events (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    city_id INT,
    name VARCHAR(100),
    preference_id INT,
    ticket_price INTEGER,
    timings VARCHAR(100),
    crowd_level VARCHAR(50),
    FOREIGN KEY (city_id) REFERENCES City(city_id),
    FOREIGN KEY (preference_id) REFERENCES Preferences(preference_id)
);
""")

# Sample events (made-up)
events = [
    # Delhi
    (1, "Local Cricket Match", 14, 50, "10 AM - 5 PM", "Medium"),
    (1, "Food Festival", 8, 100, "12 PM - 10 PM", "High"),
    (1, "Diwali Celebration", 18, 0, "6 PM - 11 PM", "High"),
    (1, "Night Club Party", 2, 500, "9 PM - 3 AM", "High"),
    (1, "Art Exhibition", 6, 200, "10 AM - 6 PM", "Medium"),

    # Shimla
    (2, "Shimla Trekking Event", 5, 300, "6 AM - 5 PM", "Low"),
    (2, "Winter Festival", 18, 0, "All Day", "Medium"),
    (2, "Yoga Retreat", 12, 150, "7 AM - 5 PM", "Low"),
    (2, "Local Sports Tournament", 14, 50, "9 AM - 6 PM", "Medium"),
    (2, "Street Food Fair", 8, 50, "11 AM - 9 PM", "High"),

    # Patiala
    (3, "Heritage Walk", 15, 20, "8 AM - 12 PM", "Low"),
    (3, "Patiala Horse Festival", 18, 100, "10 AM - 6 PM", "High"),
    (3, "Local Music Concert", 6, 150, "6 PM - 11 PM", "Medium"),
    (3, "Family Picnic Day", 17, 0, "9 AM - 5 PM", "Low"),
    (3, "Adventure Sports Camp", 5, 200, "7 AM - 6 PM", "Medium")
]

ptr.executemany("""
INSERT INTO Events (city_id, name, preference_id, ticket_price, timings, crowd_level)
VALUES (?, ?, ?, ?, ?, ?)
""", events)

# ---------------------------- Market ----------------------------
ptr.execute("""
CREATE TABLE IF NOT EXISTS Market (
    market_id INTEGER PRIMARY KEY AUTOINCREMENT,
    city_id INT,
    name VARCHAR(100),
    type VARCHAR(50),
    specialty TEXT,
    rating DECIMAL(2, 1),
    FOREIGN KEY (city_id) REFERENCES City(city_id)
);
""")

# Some sample markets (shortened)
markets = [
    (1, "Connaught Place", "Marketplace", "Shopping, dining, cafes", 4.5),
    (2, "Mall Road", "Marketplace", "Souvenirs, handicrafts, local shops", 4.3),
    (3, "Patiala Mall", "Marketplace", "Clothing, accessories, food stalls", 4.2)
]

ptr.executemany("""
INSERT INTO Market (city_id, name, type, specialty, rating)
VALUES (?, ?, ?, ?, ?)
""", markets)

# ---------------------------- Restaurant_Shop ----------------------------
ptr.execute("""
CREATE TABLE IF NOT EXISTS Restaurant_Shop (
    resto_id INTEGER PRIMARY KEY AUTOINCREMENT,
    market_id INT,
    name VARCHAR(100),
    type VARCHAR(50),
    price_lower_limit DECIMAL(10, 2),
    price_upper_limit DECIMAL(10, 2),
    timings VARCHAR(100),
    rating DECIMAL(2, 1),
    FOREIGN KEY (market_id) REFERENCES Market(market_id)
);
""")

restaurants = [
    (1, "Connaught Bistro", "Fine Dining", 1000, 2000, "12 PM - 12 AM", 4.7),
    (2, "Mall Road Cafe", "Cafe", 100, 300, "9 AM - 9 PM", 4.3),
    (3, "Patiala Food Court", "Food Court", 120, 350, "10 AM - 10 PM", 4.2)
]

ptr.executemany("""
INSERT INTO Restaurant_Shop (market_id, name, type, price_lower_limit, price_upper_limit, timings, rating)
VALUES (?, ?, ?, ?, ?, ?, ?)
""", restaurants)

# ---------------------------- Cab ----------------------------
ptr.execute("""
CREATE TABLE IF NOT EXISTS Cab (
    cab_id INTEGER PRIMARY KEY AUTOINCREMENT,
    city_id INT,
    driver_name VARCHAR(100),
    car_name VARCHAR(100),
    rating DECIMAL(2, 1),
    phone_number VARCHAR(15),
    FOREIGN KEY (city_id) REFERENCES City(city_id)
);
""")

cabs = [
    (1, "Rakesh Kumar", "Hyundai Verna", 4.7, "9876543210"),
    (2, "Karan Negi", "Maruti Alto", 4.2, "8001234567"),
    (3, "Harpreet Singh", "Maruti Brezza", 4.5, "9500012345")
]

ptr.executemany("""
INSERT INTO Cab (city_id, driver_name, car_name, rating, phone_number)
VALUES (?, ?, ?, ?, ?)
""", cabs)

# ---------------------------- History ----------------------------
ptr.execute("""
CREATE TABLE IF NOT EXISTS History (
    history_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INT,
    market_id INT,
    event_id INT,
    visit_date DATE,
    FOREIGN KEY (user_id) REFERENCES Users(user_id),
    FOREIGN KEY (market_id) REFERENCES Market(market_id),
    FOREIGN KEY (event_id) REFERENCES Events(event_id),
    CHECK (
        (market_id IS NOT NULL AND event_id IS NULL) OR
        (market_id IS NULL AND event_id IS NOT NULL)
    )
);
""")

# ---------------------------- Review ----------------------------
ptr.execute("""
CREATE TABLE IF NOT EXISTS Review (
    review_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INT,
    history_id INT,
    market_id INT,
    event_id INT,
    rating DECIMAL(2, 1),
    comment TEXT,
    timestamp TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES Users(user_id),
    FOREIGN KEY (history_id) REFERENCES History(history_id),
    FOREIGN KEY (market_id) REFERENCES Market(market_id),
    FOREIGN KEY (event_id) REFERENCES Events(event_id),
    CHECK (
        (market_id IS NOT NULL AND event_id IS NULL) OR
        (market_id IS NULL AND event_id IS NOT NULL)
    )
);
""")

# Commit and close
frame.commit()
frame.close()

print("Database draft6.db created with updated preferences and events!")
