import sqlite3

# Connect to your database
frame = sqlite3.connect('draft5.db')  # replace with your actual DB file
ptr = frame.cursor()

# SQL query to fetch all restaurants in Connaught Place
ptr.execute("select * from market where city_id = 1 order by rating DESC;")
x = (ptr.fetchall())
for i in x:
    print(i)

frame.commit()
frame.close()
