from app.database.database import engine

try:
    with engine.connect() as connection:
        print("MySQL connection successful!")
except Exception as error:
    print("Database connection failed:", error)