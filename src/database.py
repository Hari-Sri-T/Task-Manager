"""
Handles all database operations for the Task Manager application.
"""
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from bson import ObjectId
from src.config import MONGO_URI # This will be loaded from src/config.py

client = None
db = None

def connect_to_db():
    """
    Establishes a reusable connection to the MongoDB database.
    Returns the database object on success, or None on failure.
    """
    global client, db
    # Only try to connect if we haven't already established a client connection
    if client is None:
        try:
            print("Attempting to connect to MongoDB...")
            client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
            # The ismaster command is cheap and does not require auth.
            client.admin.command('ismaster')
            # The database name is taken from the MONGO_URI
            db = client.get_database() 
            print("✅ Database connection successful.")
        except ConnectionFailure as e:
            print(f"❌ Could not connect to MongoDB: {e}")
            # Reset client and db to allow for retry on next request
            client = None 
            db = None
    return db

def get_all_tasks():
    """Fetches all tasks from the database."""
    db_connection = connect_to_db()
    # CORRECTED: Check for connection using 'is None'
    if db_connection is None:
        return []
    
    try:
        tasks = list(db_connection.tasks.find({}))
        # Convert ObjectId to string so it can be sent as JSON
        for task in tasks:
            task['_id'] = str(task['_id'])
        return tasks
    except Exception as e:
        print(f"An error occurred while fetching tasks: {e}")
        return []

def add_task(content):
    """Adds a new task to the database."""
    db_connection = connect_to_db()
    # CORRECTED: Check for connection using 'is None'
    if db_connection is None:
        return None

    try:
        task_document = {'content': content, 'completed': False}
        result = db_connection.tasks.insert_one(task_document)
        # Find the newly created task to return it
        new_task = db_connection.tasks.find_one({'_id': result.inserted_id})
        if new_task:
            new_task['_id'] = str(new_task['_id'])
        return new_task
    except Exception as e:
        print(f"An error occurred while adding a task: {e}")
        return None

def update_task_status(task_id, completed):
    """Updates the 'completed' status of a specific task."""
    db_connection = connect_to_db()
    if db_connection is None:
        return None
    
    try:
        db_connection.tasks.update_one(
            {'_id': ObjectId(task_id)},
            {'$set': {'completed': completed}}
        )
        updated_task = db_connection.tasks.find_one({'_id': ObjectId(task_id)})
        if updated_task:
            updated_task['_id'] = str(updated_task['_id'])
        return updated_task
    except Exception as e:
        print(f"An error occurred while updating task {task_id}: {e}")
        return None

def delete_task(task_id):
    """Deletes a task from the database by its ID."""
    db_connection = connect_to_db()
    if db_connection is None:
        return {"deleted_count": 0}

    try:
        result = db_connection.tasks.delete_one({'_id': ObjectId(task_id)})
        return {"deleted_count": result.deleted_count}
    except Exception as e:
        print(f"An error occurred while deleting task {task_id}: {e}")
        return {"deleted_count": 0}

