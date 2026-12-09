from fastapi import FastAPI, HTTPException, Depends, Response, Request
from fastapi.security import OAuth2PasswordRequestForm
from jose import jwt
from sqlalchemy.orm import Session
from datetime import timedelta
import crud
import models
import schemas
import security
from database import engine, SessionLocal, Base

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/register", response_model=schemas.UserResponse)
def register_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    return crud.create_user(db=db, user=user)

@app.post("/login")
def login_user(response: Response, form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = crud.authenticate_user(db, email=form_data.username, password=form_data.password)
    if not user:
        raise HTTPException(status_code=400, detail="Invalid credentials")
    access_token_expires = timedelta(minutes=security.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = security.create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    response.set_cookie(key="access_token", value=f"Bearer {access_token}", httponly=True)
    return {"message": "Successfully logged in"}

def get_current_user_from_token(request: Request, db: Session = Depends(get_db), token: str | None = Depends(security.oauth2_scheme)):
    # Prefer the Authorization header; fall back to the access_token cookie
    if not token:
        token_cookie = request.cookies.get("access_token")
        if not token_cookie:
            raise HTTPException(status_code=401, detail="Not authenticated")
        token = token_cookie.split("Bearer ")[-1]
    try:
       payload = jwt.decode(token, security.SECRET_KEY, algorithms=[security.ALGORITHM])
       email : str = payload.get("sub")
       if email is None:
           raise HTTPException(status_code=401, detail="Could not validate credentials")
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Could not validate credentials")

    user = crud.get_user_by_email(db, email=email)
    if user is None:
        raise HTTPException(status_code=401, detail="Could not validate credentials")
    return user

@app.get("/users/me", response_model=schemas.UserResponse)
def read_users_me(current_user: models.User = Depends(get_current_user_from_token)):
    return current_user

@app.post("/logout")
def logout_user(response: Response):
    response.delete_cookie("access_token")
    return {"message": "Successfully logged out"}