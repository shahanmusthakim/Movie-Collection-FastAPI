from database import Base
from sqlalchemy import Integer,String,Column,Float

class movies(Base):
    __tablename__='Movies'
    movie_id=Column(Integer,primary_key=True)
    title=Column(String)
    director=Column(String)
    genre=Column(String)
    duration=Column(Integer)
    rating=Column(Float)