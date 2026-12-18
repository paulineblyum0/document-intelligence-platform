from sqlalchemy import text

from app.db.session import engine

with engine.connect() as connection:
    result = connection.execute(text("SELECT current_database()"))
    print(result.scalar())
