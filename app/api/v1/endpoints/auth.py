from app.db.session import  get_db
from fastapi import APIRouter, Depends,status
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.auth import ( UserRegister,UserLogin,TokenResponse )
from app.schemas.user import UserResponse
from app.services.auth_service import AuthService
from app.dependencies.rate_limit import rate_limit 
router = APIRouter(
    prefix="/auth",tags=["Authentication"]
)
@router.post("/register",response_model=UserResponse,status_code=status.HTTP_201_CREATED)
async def register(data:UserRegister,db:AsyncSession=Depends(get_db)):
    service = AuthService(db)
    return await service.register(data)
@router.post(
    "/login",
    response_model=TokenResponse,
    dependencies=[
        Depends(
            rate_limit(
                scope="login",
                limit=10,
                window=60
            )
        )
    ]
)
async def login(data:UserLogin,db:AsyncSession=Depends(get_db)):
    service = AuthService(db)
    return await service.login(data)


    
