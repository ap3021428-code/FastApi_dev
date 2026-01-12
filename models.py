from sqlalchemy import Column, String, Integer, Float, Enum
from database import Base
import enum

# Enum for gender (same as your Pydantic model)
class GenderEnum(enum.Enum):
    male = "male"
    female = "female"
    others = "others"


class Patient(Base):
    __tablename__ = "patients"

    id = Column(String(10), primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    city = Column(String(100), nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(Enum(GenderEnum), nullable=False)
    height = Column(Float, nullable=False)
    weight = Column(Float, nullable=False)
