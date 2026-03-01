from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
import datetime

SQLALCHEMY_DATABASE_URL = "sqlite:///./waste_analyzer.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# 1. The User Table (Login, Signup, and Global Rewards)
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String) # Stored securely
    total_eco_points = Column(Integer, default=0) # Reward System Global State
    
    # Relationship to their scans
    scans = relationship("WasteLog", back_populates="owner")

# 2. The Waste Log Table (File tracking and individual scan rewards)
class WasteLog(Base):
    __tablename__ = "waste_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id")) # Links to User
    image_filepath = Column(String) # Stores the path to the saved image file
    predicted_class = Column(String, index=True)
    confidence = Column(Float)
    estimated_weight_kg = Column(Float)
    carbon_saved_kg = Column(Float)
    points_awarded = Column(Integer) # Reward System Local State
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

    owner = relationship("User", back_populates="scans")

Base.metadata.create_all(bind=engine)