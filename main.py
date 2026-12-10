import os
from pathlib import Path as FilePath

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, HTTPException, Path, Query, Depends, Request
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field
from typing import Optional

from user_jwt import createToken, validateToken
from bd.database import Session, engine, Base
from models.movie import Movie as ModelMovie

app = FastAPI(
    title='Aprendiendo FastAPI',
    description='API de películas con autenticación JWT',
    version='1.0.0'
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in os.getenv('CORS_ORIGINS', 'http://localhost:5500,http://127.0.0.1:5500,http://localhost:8000,http://127.0.0.1:8000').split(',') if origin.strip()],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

Base.metadata.create_all(bind=engine)

class JWTBearer(HTTPBearer):
    async def __call__(self, request: Request):
        auth = await super().__call__(request)
        data = validateToken(auth.credentials)
        if data.get('email') != os.getenv('ADMIN_EMAIL'):
            raise HTTPException(status_code=403, detail='Credenciales inválidas')
        return data

class User(BaseModel):
    email: str
    password: str

class Movie(BaseModel):
    id: Optional[int] = None
    title: str = Field(default='Titulo de la pelicula', min_length=5, max_length=60)
    overview: str = Field(default='Descripcion de la pelicula', min_length=15, max_length=60)
    year: int = Field(default=2023, le=2026)
    rating: float = Field(default=1, ge=1, le=10)
    category: str = Field(default='Aqui va la categoria', min_length=3, max_length=15)

@app.post('/login', tags=['authentication'], status_code=200)
def login(user: User):
    if user.email == os.getenv('ADMIN_EMAIL') and user.password == os.getenv('ADMIN_PASSWORD'):
        return JSONResponse(status_code=200, content={'token': createToken({'email': user.email})})
    raise HTTPException(status_code=401, detail='Credenciales incorrectas')

@app.get('/', tags=['inicio'])
def read_root():
    return FileResponse(FilePath(__file__).parent / 'frontend' / 'index.html')

@app.get('/movies', tags=['Movies'], status_code=200, dependencies=[Depends(JWTBearer())])
def get_movies():
    db = Session()
    data = db.query(ModelMovie).all()
    return JSONResponse(status_code=200, content=jsonable_encoder(data))

@app.get('/movies/{id}', tags=['Movies'], status_code=200, dependencies=[Depends(JWTBearer())])
def get_movie(id: int = Path(ge=1, le=100)):
    db = Session()
    data = db.query(ModelMovie).filter(ModelMovie.id == id).first()
    if not data:
        raise HTTPException(status_code=404, detail='Película no encontrada')
    return JSONResponse(status_code=200, content=jsonable_encoder(data))

@app.get('/movies/', tags=['Movies'], status_code=200, dependencies=[Depends(JWTBearer())])
def get_movies_by_category(category: str = Query(min_length=3, max_length=15)):
    db = Session()
    data = db.query(ModelMovie).filter(ModelMovie.category.ilike(category)).all()
    return JSONResponse(status_code=200, content=jsonable_encoder(data))

@app.post('/movies', tags=['Movies'], status_code=201, dependencies=[Depends(JWTBearer())])
def create_movie(movie: Movie):
    db = Session()
    new_movie = ModelMovie(**movie.model_dump())
    db.add(new_movie)
    db.commit()
    db.refresh(new_movie)
    return JSONResponse(status_code=201, content={'message': 'Se ha cargado una nueva pelicula', 'movie': jsonable_encoder(new_movie)})

@app.put('/movies/{id}', tags=['Movies'], status_code=200, dependencies=[Depends(JWTBearer())])
def update_movie(id: int, movie: Movie):
    db = Session()
    data = db.query(ModelMovie).filter(ModelMovie.id == id).first()
    if not data:
        raise HTTPException(status_code=404, detail='Película no encontrada')
    data.title = movie.title
    data.overview = movie.overview
    data.year = movie.year
    data.rating = movie.rating
    data.category = movie.category
    db.commit()
    return JSONResponse(status_code=200, content={'message': 'Se ha modificado la película'})

@app.delete('/movies/{id}', tags=['Movies'], status_code=200, dependencies=[Depends(JWTBearer())])
def delete_movie(id: int):
    db = Session()
    data = db.query(ModelMovie).filter(ModelMovie.id == id).first()
    if not data:
        raise HTTPException(status_code=404, detail='Película no encontrada')
    db.delete(data)
    db.commit()
    return JSONResponse(status_code=200, content={'message': 'Se ha eliminado una pelicula'})
