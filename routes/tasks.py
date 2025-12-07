from flask import Blueprint, jsonify, request
import services.tasks_service as tasks_service

tasks_bp = Blueprint('tasks', __name__, url_prefix='/api')

@tasks_bp.route('/', methods=['GET'])
def status():
    return jsonify({"status": "hmcts backend running"}), 200

@tasks_bp.route('/create_task', methods=['POST'])
def create_task():
    data = request.get_json()
    title = data.get('title')
    
    if not title:
        return jsonify({"error": "Title is required"}), 400
    
    description = data.get('description', '')
    due_date = data.get("due_date")
    task_id = tasks_service.create_task_service(title, description, due_date)
    return jsonify({"message": "Task created successfully"}), 201

@tasks_bp.route('/mark_complete/<int:task_id>', methods=['PUT'])
def mark_complete_route(task_id):
    try:
        result = tasks_service.mark_complete_service(task_id)
        return jsonify({"message": "Task marked as complete", "id": result}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@tasks_bp.route('/get_tasks', methods=['GET'])
def get_tasks():
    tasks = tasks_service.get_tasks_service()
    return jsonify(tasks), 200

@tasks_bp.route('/delete_task/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    tasks_service.delete_task_service(task_id)
    return jsonify({"message": f"Task {task_id} deleted successfully"}), 200