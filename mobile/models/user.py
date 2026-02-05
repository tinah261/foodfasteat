"""
Modèle User
"""
from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class User:
    """Modèle utilisateur"""
    
    id: int
    email: str
    username: str
    full_name: str
    phone: str
    role: str
    is_active: bool = True
    is_verified: bool = False
    avatar_url: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: dict) -> 'User':
        """Crée une instance depuis un dictionnaire"""
        return cls(
            id=data.get('id'),
            email=data.get('email'),
            username=data.get('username'),
            full_name=data.get('full_name'),
            phone=data.get('phone'),
            role=data.get('role'),
            is_active=data.get('is_active', True),
            is_verified=data.get('is_verified', False),
            avatar_url=data.get('avatar_url'),
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at')
        )
    
    def to_dict(self) -> dict:
        """Convertit en dictionnaire"""
        return {
            'id': self.id,
            'email': self.email,
            'username': self.username,
            'full_name': self.full_name,
            'phone': self.phone,
            'role': self.role,
            'is_active': self.is_active,
            'is_verified': self.is_verified,
            'avatar_url': self.avatar_url,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    @property
    def is_client(self) -> bool:
        """Vérifie si l'utilisateur est un client"""
        return self.role == 'client'
    
    @property
    def is_restaurant(self) -> bool:
        """Vérifie si l'utilisateur est un restaurant"""
        return self.role == 'restaurant'
    
    @property
    def is_courier(self) -> bool:
        """Vérifie si l'utilisateur est un livreur"""
        return self.role == 'courier'
    
    @property
    def is_admin(self) -> bool:
        """Vérifie si l'utilisateur est un admin"""
        return self.role == 'admin'