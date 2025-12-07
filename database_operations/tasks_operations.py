from db.connection import connect_db

def create_task(title, description, due_date):
    connection = connect_db()
    cursor = connection.cursor()
    
    cursor.execute("""
    INSERT INTO tasks (title, description, due_date)
    VALUES (?, ?, ?)
    """, (title, description, due_date))
    
    connection.commit()
    task_id = cursor.lastrowid
    connection.close()
    
    return task_id

def mark_complete(task_id):
    connection = connect_db()
    cursor = connection.cursor()
    
    cursor.execute("""
        UPDATE tasks
        SET status = 1
        WHERE id = ?
    """, (task_id,))
    
    connection.commit()
    connection.close()
    
    return task_id
    
def get_tasks():
    connection = connect_db()
    cursor = connection.cursor()
    
    cursor.execute("SELECT * FROM tasks")
    rows = cursor.fetchall()
    
    tasks = [dict(row) for row in rows]
    
    connection.close()
    return tasks

def delete_task(task_id):
    connection = connect_db()
    cursor = connection.cursor()
    
    cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    
    connection.commit()
    connection.close()