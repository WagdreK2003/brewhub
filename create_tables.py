# create_tables.py
from app import app, db
from sqlalchemy import inspect

if __name__ == "__main__":
    with app.app_context():
        # create all tables defined in models.py
        db.create_all()
        # print the tables to confirm
        inspector = inspect(db.engine)
        print("Tables in database:", inspector.get_table_names())
