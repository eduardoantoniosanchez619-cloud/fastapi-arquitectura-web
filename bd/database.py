import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

sqliteName = "movies.sqlite"
base_dir = os.path.dirname(os.path.realpath(__file__))
sqliteUrl = f"sqlite:///{os.path.join(base_dir, sqliteName)}"

# Render usará Neon; localmente se conservará SQLite.
databaseUrl = os.getenv("DATABASE_URL", sqliteUrl)

# Usa el controlador psycopg para la conexión PostgreSQL de Neon.
if databaseUrl.startswith("postgresql://"):
    databaseUrl = databaseUrl.replace(
        "postgresql://",
        "postgresql+psycopg://",
        1
    )

# Comprueba que la conexión siga activa y renueva las inactivas.
engine = create_engine(
    databaseUrl,
    echo=True,
    pool_pre_ping=True,
    pool_recycle=300,
)

Session = sessionmaker(bind=engine)
Base = declarative_base()
