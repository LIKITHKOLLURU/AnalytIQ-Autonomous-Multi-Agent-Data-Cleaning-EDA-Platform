
from services.database_service import (
    insert_document,
    find_documents,
    update_document,
    delete_document
)

from datetime import datetime


# Sample dataset information
dataset = {

    "dataset_name": "employee_data.csv",

    "total_rows": 100,

    "total_columns": 5,

    "missing_values": 10,

    "status": "uploaded",

    "created_at": datetime.now()
}


# 1. CREATE
print("\n--- CREATE OPERATION ---")

document_id = insert_document(
    "datasets",
    dataset
)

print("Inserted ID:", document_id)


if document_id:

    # 2. READ
    print("\n--- READ OPERATION ---")

    records = find_documents(
        "datasets",
        {"dataset_name": "employee_data.csv"}
    )

    for record in records:
        print(record)


    # 3. UPDATE
    print("\n--- UPDATE OPERATION ---")

    result = update_document(
        "datasets",
        document_id,
        {
            "status": "analysis_completed"
        }
    )

    print("Update Result:", result)


    # 4. VERIFY UPDATE
    print("\n--- UPDATED RECORD ---")

    updated_records = find_documents(
    "datasets",
    {"dataset_name": "employee_data.csv"}
    )



    print(updated_records)


    # 5. DELETE
    print("\n--- DELETE OPERATION ---")

    deleted = delete_document(
        "datasets",
        document_id
    )

    print("Deleted Successfully:", deleted)

else:

    print("CRUD test stopped because insertion failed.")
