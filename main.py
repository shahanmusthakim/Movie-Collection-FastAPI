from fastapi import FastAPI,Depends,HTTPException,Path,Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import models 
from pydantic import BaseModel,Field
from models import movies
from typing import Annotated
from database import engine,SessionLocal
from typing import Optional

app=FastAPI()

models.Base.metadata.create_all(bind=engine)

class Movie(BaseModel):
    movie_id:Annotated[int,Field(...,description="ID of the movie")]
    title:Annotated[str,Field(...,description="Title of the movie")]
    director:Annotated[str,Field(...,description="Director of the movie")]
    genre:Annotated[str,Field(...,description="Genre of the movie")]
    duration:Annotated[int,Field(...,gt=0,description="Duration of the movie")]
    rating:Annotated[float,Field(...,gt=0,lt=6,description="Duration of the movie")]


class updated_Movie(BaseModel):
    title:Optional[str]=Field(default=None)
    director:Optional[str]=Field(default=None)
    genre:Optional[str]=Field(default=None)
    duration:Optional[int]=Field(gt=0,default=None)
    rating:Optional[float]=Field(ge=0,le=5,default=None)



def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency=Annotated[Session,Depends(get_db)]

@app.get('/')
def home():
    return 'Welcome to Movie Collection'

@app.get('/movies')
def view_db(db:db_dependency):
    return db.query(movies).all()

@app.get("/movies/sort")
def sorted_movie(db:db_dependency,sort_by:str=Query("rating",description="Sort based on duration/rating"),order:str=Query("desc",description="Select order: asc/desc")):
    if sort_by not in ["duration","rating"]:
        raise HTTPException(status_code=400, detail="Invalid field, select from duration/rating")
    if order not in ["asc", "desc"]:
        raise HTTPException(status_code=400, detail="Invalid choice, select from asc/desc")

    column=getattr(movies,sort_by)
    if order == "asc":
        return db.query(movies).order_by(column.asc()).all()
    return db.query(movies).order_by(column.desc()).all()


@app.get('/movies/{movie_id}')
def view_movie(db:db_dependency,movie_id:int):
    specific_movie= db.query(movies).filter(movies.movie_id==movie_id).first()
    if specific_movie is  None:
        raise HTTPException(404,detail='Movie Not found')
    else:
        return specific_movie

@app.post('/create_movies',status_code=201)
def create_movie(db:db_dependency,new_movie:Movie):

    existing_movie = db.query(movies).filter(movies.movie_id == new_movie.movie_id).first()
    if existing_movie is not None:
        raise HTTPException(status_code=400,detail=f"{new_movie.movie_id} already in database, try with unique movie ID")
    
    valid=["action", "comedy", "drama", "thriller"]
    if new_movie.genre not in valid:
        raise HTTPException(status_code=422,detail=f'Only {valid} are acceptable')
    
    new=movies(
        movie_id=new_movie.movie_id,
        title=new_movie.title,
        director=new_movie.director,
        genre=new_movie.genre,
        duration=new_movie.duration,
        rating=new_movie.rating
    )
    db.add(new)
    db.commit()
    db.refresh(new)
    return new


@app.put('/movies/{movie_id}')
def update_movie(db: db_dependency,movie_id: Annotated[int, Path(..., description="ID of the movie to update", gt=0)],update: updated_Movie):
    movie= db.query(movies).filter(movies.movie_id==movie_id).first()
    if movie is None:
        raise HTTPException(status_code=404,detail="Movie not found")

    valid=["action", "comedy", "drama", "thriller"]
    if update.genre is not None and update.genre not in valid:
        raise HTTPException(status_code=422,detail=f'Only {valid} are acceptable')
        

    updated_data=update.model_dump(exclude_unset=True)
    for key,value in updated_data.items():
        setattr(movie,key,value)
    db.commit()
    db.refresh(movie)
    return movie

@app.delete('/movies/{movie_id}')
def delete_movie(db:db_dependency,movie_id:int):
    movie= db.query(movies).filter(movies.movie_id==movie_id).first()
    if movie is None:
        raise HTTPException(status_code=404,detail="Movie not found")
    db.query(movies).filter(movies.movie_id==movie_id).delete()
    db.commit()
    return JSONResponse(status_code=200,content={'message':"Movie delete successfully"})


