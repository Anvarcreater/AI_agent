import sqlite3
import os

DB_PATH = "./data/ai_testing_agent.db"

def migrate():
    if not os.path.exists(DB_PATH):
        print(f"Database not found at {DB_PATH}. Nothing to migrate.")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        print("Adding UI context columns to chat_sessions table...")
        
        # Add ui_description
        try:
            cursor.execute("ALTER TABLE chat_sessions ADD COLUMN ui_description TEXT")
            print("Added ui_description column.")
        except sqlite3.OperationalError:
            print("ui_description column already exists.")

        # Add ui_summary
        try:
            cursor.execute("ALTER TABLE chat_sessions ADD COLUMN ui_summary TEXT")
            print("Added ui_summary column.")
        except sqlite3.OperationalError:
            print("ui_summary column already exists.")

        # Add coverage_summary
        try:
            cursor.execute("ALTER TABLE chat_sessions ADD COLUMN coverage_summary TEXT")
            print("Added coverage_summary column.")
        except sqlite3.OperationalError:
            print("coverage_summary column already exists.")
            
        conn.commit()
        print("Migration successful.")
    except Exception as e:
        print(f"Error during migration: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    migrate()
