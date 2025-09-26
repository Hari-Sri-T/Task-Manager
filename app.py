"""
Main Flask Application

This file contains the backend server logic. It defines the API endpoints
that the frontend will use to interact with the database.
"""
from flask import Flask, render_template, request, jsonify, abort
from src import database as db
from bson import ObjectId

app = Flask(__name__)

# --- HTML Rendering ---
@app.route('/')
def index():
    """Renders the main HTML page."""
    return render_template('index.html')

# --- API Endpoints ---

@app.route('/tasks', methods=['GET'])
def get_tasks():
    """API endpoint to get all tasks."""
    tasks = db.get_all_tasks()
    return jsonify(tasks)

@app.route('/tasks', methods=['POST'])
def add_task():
    """API endpoint to add a new task."""
    if not request.json or not 'content' in request.json:
        abort(400, description="Missing 'content' in request body.")
    
    content = request.json['content']
    new_task = db.add_task(content)
    
    if new_task:
        return jsonify(new_task), 201 # 201 Created
    else:
        abort(500, description="Failed to add task.")

@app.route('/tasks/<string:task_id>', methods=['PUT'])
def update_task(task_id):
    """API endpoint to update a task's status (e.g., mark as completed)."""
    if not request.json or 'completed' not in request.json:
        abort(400, description="Missing 'completed' status in request body.")
    
    # Ensure task_id is a valid ObjectId
    if not ObjectId.is_valid(task_id):
        abort(400, description=f"Invalid task ID format: {task_id}")

    completed = request.json['completed']
    updated_task = db.update_task_status(task_id, completed)

    if updated_task:
        return jsonify(updated_task)
    else:
        abort(404, description=f"Task with ID {task_id} not found or not updated.")

@app.route('/tasks/<string:task_id>', methods=['DELETE'])
def delete_task(task_id):
    """API endpoint to delete a task."""
    if not ObjectId.is_valid(task_id):
        abort(400, description=f"Invalid task ID format: {task_id}")

    result = db.delete_task(task_id)

    if result.get("deleted_count", 0) > 0:
        return jsonify({"success": True, "message": "Task deleted"}), 200
    else:
        abort(404, description=f"Task with ID {task_id} not found.")


if __name__ == '__main__':
    # Setting debug=True enables auto-reloading when you save the file
    app.run(debug=True)