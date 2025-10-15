import sqlite3
import random
from datetime import datetime, timedelta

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
    ("Delhi", "Delhi", "Hot and Humid", 2000.00, "3-5 days",
     "Capital of India, known for its historical monuments and vibrant culture."),
    ("Shimla", "Himachal Pradesh", "Cold and Pleasant", 3500.00, "2-4 days",
     "Hill station with colonial architecture and scenic views."),
    ("Patiala", "Punjab", "Hot in Summer, Mild in Winter", 1500.00, "1-2 days",
     "City famous for its heritage, traditional attire, and food.")
]

ptr.executemany("""
INSERT INTO City (name, state, climate, avg_price, estimated_time, description)
VALUES (?, ?, ?, ?, ?, ?)
""", cities)

# ---------------------------- Events Table ----------------------------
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

# ---------------------------- MASSIVE EVENT DATA GENERATION ----------------------------

# Event name templates for each preference type
event_templates = {
    1: [  # Religious
        "Temple Festival at {}", "Sacred Ceremony {}", "Spiritual Retreat {}",
        "Prayer Gathering at {}", "Religious Pilgrimage {}", "Holy Site Visit {}",
        "Meditation Session {}", "Divine Celebration {}", "Faith Festival {}"
    ],
    2: [  # Party
        "Night Club Party at {}", "DJ Night {}", "Rooftop Party {}",
        "Live Music Night {}", "Dance Festival {}", "Club Hopping Experience {}",
        "Sunset Party {}", "Electronic Music Event {}", "Bar Crawl {}"
    ],
    3: [  # Nature
        "Nature Walk at {}", "Botanical Garden Tour {}", "Lake Picnic {}",
        "Sunrise Hike {}", "Bird Watching {}", "Nature Photography Walk {}",
        "Garden Festival {}", "Eco Tour {}", "Forest Trek {}"
    ],
    4: [  # Historical
        "Heritage Walk {}", "Museum Tour {}", "Fort Exploration {}",
        "Historical Monument Visit {}", "Ancient Site Tour {}", "Palace Tour {}",
        "Archaeological Dig Experience {}", "History Lecture {}", "Colonial Architecture Walk {}"
    ],
    5: [  # Adventure
        "Rock Climbing {}", "Zip Lining Adventure {}", "River Rafting {}",
        "Paragliding Experience {}", "Bungee Jumping {}", "Mountain Biking {}",
        "Camping Expedition {}", "Trekking Challenge {}", "Cave Exploration {}"
    ],
    6: [  # Cultural
        "Cultural Festival {}", "Art Exhibition {}", "Local Dance Performance {}",
        "Traditional Music Concert {}", "Craft Fair {}", "Theatre Performance {}",
        "Cultural Workshop {}", "Folk Art Display {}", "Heritage Celebration {}"
    ],
    7: [  # Shopping
        "Shopping Festival at {}", "Flea Market {}", "Handicraft Bazaar {}",
        "Fashion Street {}", "Antique Market {}", "Local Artisan Fair {}",
        "Weekend Market {}", "Textile Exhibition {}", "Designer Showcase {}"
    ],
    8: [  # Food & Dining
        "Food Festival {}", "Street Food Tour {}", "Wine Tasting {}",
        "Culinary Workshop {}", "Food Truck Gathering {}", "Restaurant Week {}",
        "Cooking Class {}", "Gourmet Dinner {}", "Breakfast Brunch Event {}"
    ],
    9: [  # Local Experience
        "Village Tour {}", "Local Craft Workshop {}", "Traditional Bazaar Visit {}",
        "Community Festival {}", "Local Artisan Meet {}", "Cultural Immersion {}",
        "Neighborhood Walk {}", "Local Life Experience {}", "Traditional Market Tour {}"
    ],
    10: [  # Budget-Friendly
        "Free Walking Tour {}", "Budget Market Visit {}", "Community Gathering {}",
        "Public Park Event {}", "Free Concert {}", "Street Festival {}",
        "Open House Event {}", "Free Museum Day {}", "Community Picnic {}"
    ],
    11: [  # Luxury
        "Fine Dining Experience {}", "Luxury Spa Day {}", "Premium Wine Tasting {}",
        "Exclusive Shopping Tour {}", "5-Star Brunch {}", "VIP Club Night {}",
        "Luxury Yacht Party {}", "Premium Golf Day {}", "Elite Fashion Show {}"
    ],
    12: [  # Crowd Preference
        "Intimate Gathering {}", "Small Group Tour {}", "Exclusive Event {}",
        "Private Viewing {}", "Limited Entry Exhibition {}", "Select Group Experience {}",
        "Quiet Hours Tour {}", "Off-Peak Visit {}", "Members Only Event {}"
    ],
    13: [  # Climate Preference
        "Winter Carnival {}", "Summer Festival {}", "Monsoon Celebration {}",
        "Spring Flower Show {}", "Autumn Festival {}", "Weather Watching {}",
        "Seasonal Market {}", "Climate Tour {}", "Outdoor Weather Event {}"
    ],
    14: [  # Sports & Outdoor
        "Cricket Match {}", "Football Tournament {}", "Marathon {}",
        "Cycling Race {}", "Yoga Session {}", "Outdoor Fitness Boot Camp {}",
        "Sports Festival {}", "Adventure Race {}", "Tennis Tournament {}"
    ],
    15: [  # Romantic/Leisure
        "Sunset Viewing {}", "Romantic Dinner {}", "Couples Spa Day {}",
        "Candlelight Concert {}", "Riverside Walk {}", "Scenic Drive {}",
        "Love Festival {}", "Couples Workshop {}", "Romantic Getaway {}"
    ],
    16: [  # Educational/Informative
        "Science Exhibition {}", "Workshop {}", "Lecture Series {}",
        "Educational Tour {}", "Learning Session {}", "Seminar {}",
        "Knowledge Festival {}", "Interactive Museum Tour {}", "Academic Conference {}"
    ],
    17: [  # Family-Friendly
        "Family Picnic {}", "Kids Festival {}", "Family Fun Day {}",
        "Children's Workshop {}", "Family Movie Night {}", "Parent-Child Activity {}",
        "Family Sports Day {}", "Kids Carnival {}", "Family Art Session {}"
    ],
    18: [  # Festival/Seasonal
        "Diwali Celebration {}", "Holi Festival {}", "Christmas Market {}",
        "Eid Celebration {}", "New Year's Eve Party {}", "Harvest Festival {}",
        "Spring Festival {}", "Independence Day Celebration {}", "Cultural Fair {}"
    ]
}

# Location suffixes for variety
locations = [
    "Central Park", "City Square", "Heritage Site", "Main Street", "Riverside",
    "Hilltop", "Downtown", "Old Town", "Market District", "Cultural Center",
    "Plaza", "Garden", "Stadium", "Arena", "Convention Center", "Mall",
    "Beach", "Lakeside", "Mountain View", "Valley", "Forest Area"
]

# City-specific additions
city_specific = {
    1: ["Connaught Place", "India Gate", "Red Fort", "Qutub Minar", "Lotus Temple", "Jantar Mantar"],
    2: ["Mall Road", "Ridge", "Jakhoo Hill", "Christ Church", "Scandal Point", "Kufri"],
    3: ["Baradari Garden", "Qila Mubarak", "Sheesh Mahal", "Moti Bagh Palace", "Kali Temple", "Rajindra Kothi"]
}

crowd_levels = ["Low", "Medium", "High", "Very High"]
timings_options = [
    "9 AM - 5 PM", "10 AM - 6 PM", "11 AM - 8 PM", "12 PM - 10 PM",
    "6 PM - 11 PM", "9 PM - 3 AM", "8 AM - 12 PM", "2 PM - 8 PM",
    "All Day", "Morning", "Evening", "Night", "7 AM - 9 AM", "5 PM - 9 PM"
]

print("Generating massive event data...")
events_data = []

# Generate events for each city and preference
for city_id in range(1, 4):  # 3 cities
    for pref_id in range(1, 19):  # 18 preferences
        templates = event_templates.get(pref_id, ["Event {}"])

        # Generate 30-50 events per preference per city
        num_events = random.randint(30, 50)

        for i in range(num_events):
            template = random.choice(templates)

            # Mix of generic and city-specific locations
            if random.random() > 0.7 and city_id in city_specific:
                location = random.choice(city_specific[city_id])
            else:
                location = random.choice(locations)

            event_name = template.format(location)

            # Vary ticket prices based on preference type
            if pref_id == 10:  # Budget-Friendly
                ticket_price = random.choice([0, 0, 0, 50, 100, 150])
            elif pref_id == 11:  # Luxury
                ticket_price = random.randint(1000, 5000)
            elif pref_id in [2, 8]:  # Party, Food
                ticket_price = random.randint(200, 800)
            elif pref_id in [5, 14]:  # Adventure, Sports
                ticket_price = random.randint(300, 1500)
            else:
                ticket_price = random.choice([0, 50, 100, 150, 200, 250, 300, 500])

            crowd_level = random.choice(crowd_levels)
            timings = random.choice(timings_options)

            events_data.append((city_id, event_name, pref_id, ticket_price, timings, crowd_level))

print(f"Generated {len(events_data)} events!")

ptr.executemany("""
INSERT INTO Events (city_id, name, preference_id, ticket_price, timings, crowd_level)
VALUES (?, ?, ?, ?, ?, ?)
""", events_data)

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

# Market name templates
market_types = ["Marketplace", "Shopping Complex", "Street Market", "Bazaar", "Mall", "Shopping District"]

market_name_prefixes = [
    "Central", "Grand", "Royal", "Heritage", "Modern", "Traditional", "Elite",
    "Premier", "Golden", "Silver", "Diamond", "Pearl", "Emerald", "Ruby"
]

market_name_suffixes = [
    "Market", "Plaza", "Complex", "Mall", "Bazaar", "Arcade", "Gallery",
    "Hub", "Center", "Square", "Junction", "Corner", "Street", "Lane"
]

specialties = [
    "Shopping, dining, cafes", "Handicrafts, souvenirs, local art",
    "Fashion, accessories, jewelry", "Electronics, gadgets, tech",
    "Traditional wear, textiles, fabrics", "Antiques, collectibles, vintage items",
    "Organic food, health products", "Books, stationery, art supplies",
    "Home decor, furniture, furnishings", "Shoes, bags, leather goods",
    "Cosmetics, beauty products, wellness", "Sports gear, fitness equipment",
    "Toys, games, kids items", "Street food, local delicacies",
    "Luxury brands, premium goods", "Budget shopping, affordable items",
    "Wholesale market, bulk buying", "Specialty crafts, unique items"
]

print("Generating massive market data...")
markets_data = []

# Generate 150-200 markets per city
for city_id in range(1, 4):
    num_markets = random.randint(150, 200)

    for i in range(num_markets):
        prefix = random.choice(market_name_prefixes)
        suffix = random.choice(market_name_suffixes)

        # Add city-specific elements sometimes
        if random.random() > 0.7 and city_id in city_specific:
            name = f"{random.choice(city_specific[city_id])} {suffix}"
        else:
            name = f"{prefix} {suffix}"

        market_type = random.choice(market_types)
        specialty = random.choice(specialties)
        rating = round(random.uniform(3.0, 5.0), 1)

        markets_data.append((city_id, name, market_type, specialty, rating))

print(f"Generated {len(markets_data)} markets!")

ptr.executemany("""
INSERT INTO Market (city_id, name, type, specialty, rating)
VALUES (?, ?, ?, ?, ?)
""", markets_data)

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

resto_types = ["Fine Dining", "Cafe", "Food Court", "Fast Food", "Street Food",
               "Bakery", "Ice Cream Parlor", "Juice Bar", "Restaurant", "Dhaba"]

resto_prefixes = ["The", "Cafe", "Restaurant", "Bistro", "Kitchen", "Grill",
                  "House of", "Street", "Corner", "Urban", "Royal", "Traditional"]

resto_suffixes = ["Delight", "Express", "Junction", "Paradise", "Heaven", "Hub",
                  "Corner", "Station", "Kitchen", "Bistro", "Cafe", "Grill"]

print("Generating restaurant data...")
restaurants_data = []

# Get total number of markets
ptr.execute("SELECT COUNT(*) FROM Market")
total_markets = ptr.fetchone()[0]

# Add 2-5 restaurants per market
ptr.execute("SELECT market_id FROM Market")
all_market_ids = [row[0] for row in ptr.fetchall()]

for market_id in all_market_ids:
    num_restos = random.randint(2, 5)

    for i in range(num_restos):
        name = f"{random.choice(resto_prefixes)} {random.choice(resto_suffixes)}"
        resto_type = random.choice(resto_types)

        if resto_type == "Fine Dining":
            price_lower = random.randint(800, 1500)
            price_upper = random.randint(price_lower + 500, 3000)
        elif resto_type in ["Fast Food", "Street Food"]:
            price_lower = random.randint(50, 150)
            price_upper = random.randint(price_lower + 50, 300)
        else:
            price_lower = random.randint(100, 500)
            price_upper = random.randint(price_lower + 200, 1000)

        timings = random.choice(timings_options)
        rating = round(random.uniform(3.5, 5.0), 1)

        restaurants_data.append((market_id, name, resto_type, price_lower, price_upper, timings, rating))

print(f"Generated {len(restaurants_data)} restaurants!")

ptr.executemany("""
INSERT INTO Restaurant_Shop (market_id, name, type, price_lower_limit, price_upper_limit, timings, rating)
VALUES (?, ?, ?, ?, ?, ?, ?)
""", restaurants_data)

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

first_names = ["Raj", "Amit", "Vikram", "Suresh", "Ramesh", "Deepak", "Ajay", "Sanjay",
               "Prakash", "Mahesh", "Rohit", "Rahul", "Karan", "Arjun", "Vishal"]
last_names = ["Kumar", "Singh", "Sharma", "Verma", "Gupta", "Patel", "Reddy", "Nair",
              "Rao", "Joshi", "Mehta", "Kapoor", "Malhotra", "Chopra", "Bhatia"]

car_models = ["Maruti Swift", "Hyundai i20", "Honda City", "Maruti Dzire",
              "Hyundai Verna", "Toyota Innova", "Maruti Alto", "Tata Nexon",
              "Mahindra XUV", "Ford EcoSport", "Renault Duster", "Maruti Brezza"]

print("Generating cab data...")
cabs_data = []

# 100-150 cabs per city
for city_id in range(1, 4):
    num_cabs = random.randint(100, 150)

    for i in range(num_cabs):
        driver_name = f"{random.choice(first_names)} {random.choice(last_names)}"
        car_name = random.choice(car_models)
        rating = round(random.uniform(3.5, 5.0), 1)
        phone_number = f"9{random.randint(100000000, 999999999)}"

        cabs_data.append((city_id, driver_name, car_name, rating, phone_number))

print(f"Generated {len(cabs_data)} cabs!")

ptr.executemany("""
INSERT INTO Cab (city_id, driver_name, car_name, rating, phone_number)
VALUES (?, ?, ?, ?, ?)
""", cabs_data)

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

print("\n" + "=" * 60)
print("DATABASE CREATION COMPLETE!")
print("=" * 60)
print(f"Total Events: {len(events_data)}")
print(f"Total Markets: {len(markets_data)}")
print(f"Total Restaurants: {len(restaurants_data)}")
print(f"Total Cabs: {len(cabs_data)}")
print(f"Total Records: {len(events_data) + len(markets_data) + len(restaurants_data) + len(cabs_data)}")
print("=" * 60)
print("Database 'draft9.db' is ready with thousands of entries!")
print("You can now run your Flask application with: python main.py")