from app.database.database import Base
from app.database.database import engine

from app.database.models.lead_model import Lead
from app.database.models.chat_history_model import ChatHistory


def create_tables():

    Base.metadata.create_all(
        bind=engine
    )

    print(
        "\nTABLES CREATED SUCCESSFULLY\n"
    )


if __name__ == "__main__":

    create_tables()