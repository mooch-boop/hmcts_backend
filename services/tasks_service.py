from database_operations import tasks_operations

def create_task_service(title, description, due_date):
    task_id = tasks_operations.create_task(title, description, due_date)
    return task_id

def get_tasks_service():
    tasks = tasks_operations.get_tasks()
    return tasks

def mark_complete_service(task_id):
    result = tasks_operations.mark_complete(task_id)
    return result

def delete_task_service(task_id):
    tasks_operations.delete_task(task_id)