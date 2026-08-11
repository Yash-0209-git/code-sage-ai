from sqlalchemy import text

from app.infrastructure.database.session import engine

try:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT version();"))

        print(result.fetchone())

        print("Database Connected Successfully!")

except Exception as e:
    print(e)