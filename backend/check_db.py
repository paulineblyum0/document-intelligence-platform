from app.db.session import engine
from sqlalchemy import text

with engine.connect() as connection:
    result = connection.execute(text("SELECT current_database()"))
    print(result.scalar())