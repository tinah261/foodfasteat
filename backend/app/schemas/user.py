"""
Schemas pour User
"""
from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional
from datetime import datetime
from app.models.user import UserRole


class UserBase(BaseModel):
    """Schema de base pour User"""
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=100)
    full_name: str = Field(..., min_length=1, max_length=255)
    phone: str = Field(..., pattern=r'^\+?[\d\s\-()]+$')
    role: UserRole = UserRole.CLIENT


class UserCreate(UserBase):
    """Schema pour création d'utilisateur"""
    password: str = Field(..., min_length=6, max_length=100)
    
    @validator('password')
    def validate_password(cls, v):
        """Valide la complexité du mot de passe"""
        if len(v) < 6:
            raise ValueError('Le mot de passe doit contenir au moins 6 caractères')
        return v


class UserUpdate(BaseModel):
    """Schema pour mise à jour d'utilisateur"""
    full_name: Optional[str] = Field(None, min_length=1, max_length=255)
    phone: Optional[str] = Field(None, pattern=r'^\+?[\d\s\-()]+$')
    avatar_url: Optional[str] = None
    
    class Config:
        extra = "forbid"  # Interdit les champs supplémentaires


class UserResponse(BaseModel):
    """Schema de réponse pour User"""
    id: int
    email: EmailStr
    username: str
    full_name: str
    phone: str
    role: UserRole
    is_active: bool
    is_verified: bool
    avatar_url: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True  # Permet la conversion depuis les modèles SQLAlchemy


class UserLogin(BaseModel):
    """Schema pour connexion"""
    username: str
    password: str

class UserListResponse(BaseModel):
    """Réponse paginée pour la liste des utilisateurs"""
    total: int
    skip: int
    limit: int
    items: list[UserResponse]
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    """Schema pour le token JWT"""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class TokenData(BaseModel):
    """Schema pour les données du token"""
    user_id: Optional[int] = None
    username: Optional[str] = None
    role: Optional[UserRole] = None