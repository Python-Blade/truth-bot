from pyngrok import ngrok
from pydantic import BaseModel
from datetime import datetime, timedelta, timezone
from typing import Annotated

import jwt
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash

import random
import uvicorn
import sqlite3




SECRET_KEY = "1d453ea9a4ba399381213b47490d20cb881eb34589d31186ce8bf4d4179bdf52"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30






app = FastAPI(title="truth_bot")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")



fake_users_db = {
    "ali": {
        "username": "ali",
        "full_name": "Ali Ateeb",
        "email": "ali@example.com",
        "hashed_password": "$argon2id$v=19$m=65536,t=3,p=4$wagCPXjifgvUFBzq4hqe3w$CYaIb8sB+wtD+Vu/P4uod1+Qof8h+1g7bbDlBID48Rc",
        "disabled": False,
    }
}










class User(BaseModel):
    username: str
    email: str | None = None
    full_name: str | None = None
    disabled: bool | None = None


class UserInDB(User):
    hashed_password: str



def get_user(db, username: str):
    if username in db:
        user_dict = db[username]
        return UserInDB(**user_dict)








class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username:str




def create_access_token(data: dict, expires_delta: timedelta | None = None):


    to_encode = data.copy()

    # set the expiration time
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)

    to_encode.update({"exp": expire})

    #create the token
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return encoded_jwt

async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]):


    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    #decode the token to see if the user is authenticated
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)

    except InvalidTokenError:
        raise credentials_exception
    
    user = get_user(fake_users_db, username=token_data.username)

    if user is None:
        raise credentials_exception
    return user



async def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)],
):
    if current_user.disabled:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user


@app.post("/token")
async def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
) -> Token:
    
    #run this when the user logs in for the first time
    user = authenticate_user(fake_users_db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    #create the access token and return it
    return Token(access_token=access_token, token_type="bearer")








# ---- Password Hashing ----

password_hash = PasswordHash.recommended()

def verify_password(normal,hashed):
    return password_hash.verify(normal,hashed)

def get_password_hash(password):
    return password_hash.hash(password)

def authenticate_user(fake_db, username: str, password: str):
    user = get_user(fake_db, username)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user






class QueryResponse(BaseModel):
    output:str




creative_insults = [
    "Your brain is like a 404 error: plenty of space, but the information just isn't there.",
    "You're the human equivalent of a 'Merge Conflict'—impossible to work with and nobody wants to deal with you.",
    "I'd like to help you out, but I'm pretty sure your logic is O(n^n) complexity.",
    "You have the charisma of a 'NullPointerException'.",
    "If brains were ink, you wouldn't have enough to dot an 'i'.",
    "You are the 'participation trophy' of humans.",
    "I've met bread with more culture than you.",
    "You're like a cloud. When you disappear, it's a beautiful day.",
    "I'd agree with you, but then we'd both be wrong.",
    "You bring everyone so much joy... whenever you leave the room.",
    "You're not the stupidest person on the planet, but you'd better hope he doesn't die.",
    "I'm jealous of the people who haven't met you yet."
]

@app.get(path="/get-truth", response_model=QueryResponse)
async def get_truth(
    current_user: Annotated[User, Depends(get_current_active_user)],
):
    return QueryResponse(output=(random.choice(creative_insults)))





