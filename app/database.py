
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Load database settings from the .env file
load_dotenv()

# Get the database connection address
DATABASE_URL = os.getenv("DATABASE_URL")

# Stop the application if the database address is missing
if not DATABASE_URL:
    raise ValueError("DATABASE_URL is missing. Check your .env file.")

# Create the database connection
engine = create_engine(DATABASE_URL)

# Create database sessions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base class for database models
Base = declarative_base()


# Give each API request its own database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
