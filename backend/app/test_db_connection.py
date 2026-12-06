from sqlalchemy import text

from app.database.database import (
    engine
)

try:

    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT version();")
        )

        print(
            "\nDATABASE CONNECTED\n"
        )

        print(
            result.fetchone()
        )

except Exception as error:

    print(
        "\nDATABASE CONNECTION FAILED\n"
    )

    print(type(error).__name__)