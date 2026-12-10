import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

sqliteName = "movies.sqlite"
base_dir = os.path.dirname(os.path.realpath(__file__))
sqliteUrl = f"sqlite:///{os.path.join(base_dir, sqliteName)}"

# Render usará Neon; localmente seguirá usando SQLite.
databaseUrl = os.getenv("DATABASE_URL", sqliteUrl)

if databaseUrl.startswith("postgresql://"):
    databaseUrl = databaseUrl.replace(
        "postgresql://",
        "postgresql+psycopg://",
        1
    )

engine = create_engine(databaseUrl, echo=True)
Session = sessionmaker(bind=engine)
Base = declarative_base()
