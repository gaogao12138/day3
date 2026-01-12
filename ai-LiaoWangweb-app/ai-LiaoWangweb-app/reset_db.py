import os
import sys

db_path = "instance/app.db"
if os.path.exists(db_path):
    try:
        os.remove(db_path)
        print(f"Successfully deleted {db_path}")
    except Exception as e:
        print(f"Error deleting {db_path}: {e}")
        print("Continuing without deleting database file...")
else:
    print(f"File {db_path} does not exist")

# Now start the application
os.system("python run.py")