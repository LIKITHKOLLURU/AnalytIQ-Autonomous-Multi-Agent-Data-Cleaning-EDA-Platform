from services.database_service import get_database


# Connect to MongoDB
db = get_database()


if db is not None:

    print("Database Name:", db.name)

    print("MongoDB connection test successful!")

else:

    print("Database connection failed!")