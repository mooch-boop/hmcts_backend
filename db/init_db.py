from db.connection import connect_db

def init_db():
    connection = connect_db()
    cursor = connection.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            status INTEGER DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            due_date DATETIME
        )
    """)
    
    connection.commit()
    connection.close()
    
if __name__ == '__main__':
    init_db()
    print("Database initialized successfully.")
