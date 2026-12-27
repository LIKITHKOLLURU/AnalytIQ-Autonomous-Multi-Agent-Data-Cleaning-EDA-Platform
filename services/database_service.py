
import os

from dotenv import load_dotenv
from pymongo import MongoClient
from bson import ObjectId

load_dotenv()

# Global MongoDB client
client = None

# Allowed collections
ALLOWED_COLLECTIONS = [
    "users",
    "datasets",
    "cleaning_history",
    "eda_reports",
    "email_logs"
]


# Connect to MongoDB Atlas
def get_database():

    global client

    try:

        mongo_uri = os.getenv("MONGODB_URI")

        if not mongo_uri:
            raise ValueError("MONGODB_URI is missing")

        # Reuse existing client
        if client is None:

            client = MongoClient(
                mongo_uri,
                serverSelectionTimeoutMS=10000
            )

        # Verify connection
        client.admin.command("ping")

        return client["autodata_ai"]

    except Exception as e:

        print("MongoDB Connection Error:", str(e))

        return None


# Get a collection
def get_collection(collection_name):

    if collection_name not in ALLOWED_COLLECTIONS:
        raise ValueError("Invalid collection name")

    db = get_database()

    if db is None:
        raise ConnectionError("MongoDB connection failed")

    return db[collection_name]


# CREATE - Insert a document
def insert_document(collection_name, data):

    try:

        collection = get_collection(collection_name)

        result = collection.insert_one(data)

        print("Document inserted successfully!")

        return str(result.inserted_id)

    except Exception as e:

        print("Insert Error:", str(e))

        return None


# READ - Retrieve documents
def find_documents(
    collection_name,
    query=None,
    limit=100
):

    try:

        collection = get_collection(collection_name)

        documents = list(
            collection.find(query or {}).limit(limit)
        )

        # Convert MongoDB ObjectId into string
        for document in documents:

            document["_id"] = str(document["_id"])

        return documents

    except Exception as e:

        print("Read Error:", str(e))

        return []


# UPDATE - Update a document
def update_document(
    collection_name,
    document_id,
    update_data
):

    try:

        collection = get_collection(collection_name)

        result = collection.update_one(
            {"_id": ObjectId(document_id)},
            {"$set": update_data}
        )

        return {
            "matched_count": result.matched_count,
            "modified_count": result.modified_count
        }

    except Exception as e:

        print("Update Error:", str(e))

        return None


# DELETE - Delete a document
def delete_document(
    collection_name,
    document_id
):

    try:

        collection = get_collection(collection_name)

        result = collection.delete_one(
            {"_id": ObjectId(document_id)}
        )

        return result.deleted_count == 1

    except Exception as e:

        print("Delete Error:", str(e))

        return False


# CREATE - Create required collections
def create_collections():

    db = get_database()

    if db is None:
        return False

    try:

        existing = db.list_collection_names()

        for name in ALLOWED_COLLECTIONS:

            if name not in existing:

                db.create_collection(name)

                print(f"Created collection: {name}")

            else:

                print(f"Collection already exists: {name}")

        return True

    except Exception as e:

        print("Collection Creation Error:", str(e))

        return False
