
from services.database_service import (
    create_collections,
    get_database
)

# Create collections
result = create_collections()

if result:

    print("\nAll collections are ready!")

    # Display collections
    db = get_database()

    print("\nDATABASE:", db.name)

    print("\nCOLLECTIONS:")

    for name in db.list_collection_names():
        print("-", name)

else:

    print("Collection creation failed!")
