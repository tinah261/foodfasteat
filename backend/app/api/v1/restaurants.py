"""
Routes pour la gestion des restaurants
VERSION AVEC SUPPORT ADMIN
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from geoalchemy2.functions import ST_GeogFromText

from app.database import get_db
from app.schemas.restaurant import (
    RestaurantCreate,
    RestaurantUpdate,
    RestaurantResponse,
    RestaurantListResponse
)
from app.models.restaurant import Restaurant
from app.models.user import User, UserRole
from app.api.deps import get_current_user, get_current_restaurant

router = APIRouter()


@router.post("/", response_model=RestaurantResponse, status_code=status.HTTP_201_CREATED)
def create_restaurant(
    restaurant_data: RestaurantCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)  # 🔥 Changement: get_current_user au lieu de get_current_restaurant
):
    """
    Crée un nouveau restaurant
    
    🔥 NOUVEAU COMPORTEMENT:
    - Si l'utilisateur est ADMIN et fournit owner_id → crée pour cet utilisateur
    - Si l'utilisateur est ADMIN sans owner_id → crée pour lui-même
    - Si l'utilisateur est RESTAURANT → crée pour lui-même (owner_id ignoré)
    - Autres rôles → erreur 403
    
    Permissions:
    - ADMIN: peut créer pour n'importe quel utilisateur
    - RESTAURANT: peut créer uniquement pour lui-même
    """
    
    # Vérifier si l'utilisateur est admin
    is_admin = current_user.role == UserRole.ADMIN
    
    # Déterminer le propriétaire du restaurant
    if is_admin and restaurant_data.owner_id:
        # Admin crée pour un utilisateur spécifique
        owner_id = restaurant_data.owner_id
        
        # Vérifier que l'utilisateur existe
        owner = db.query(User).filter(
            User.id == owner_id,
            User.deleted_at.is_(None)
        ).first()
        
        if not owner:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with id {owner_id} not found"
            )
        
        # Vérifier que l'utilisateur a le rôle 'restaurant'
        if owner.role != UserRole.RESTAURANT:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"User must have role 'restaurant', got '{owner.role}'"
            )
    
    elif current_user.role == UserRole.RESTAURANT or is_admin:
        # Restaurant crée pour lui-même OU Admin sans owner_id
        owner_id = current_user.id
    
    else:
        # Autres rôles (client, courier) ne peuvent pas créer de restaurant
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only users with role 'restaurant' or 'admin' can create restaurants"
        )
    
    # Vérifier si l'utilisateur a déjà un restaurant
    existing_restaurant = db.query(Restaurant).filter(
        Restaurant.owner_id == owner_id,
        Restaurant.deleted_at.is_(None)
    ).first()
    
    if existing_restaurant:
        # Message différent selon qui crée
        if is_admin and owner_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"User with id {owner_id} already has a restaurant (id: {existing_restaurant.id})"
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User already has a restaurant"
            )
    
    # Créer le restaurant
    restaurant_dict = restaurant_data.dict(exclude={'latitude', 'longitude', 'owner_id'})
    
    db_restaurant = Restaurant(
        owner_id=owner_id,  # Utiliser l'owner_id déterminé ci-dessus
        **restaurant_dict,
        latitude=restaurant_data.latitude,
        longitude=restaurant_data.longitude,
        location=ST_GeogFromText(f'POINT({restaurant_data.longitude} {restaurant_data.latitude})')
    )
    
    db.add(db_restaurant)
    db.commit()
    db.refresh(db_restaurant)
    
    return db_restaurant


@router.get("/", response_model=RestaurantListResponse)
def get_restaurants(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=1000),
    city: Optional[str] = None,
    cuisine_type: Optional[str] = None,
    is_open: Optional[bool] = None,
    min_rating: Optional[float] = Query(None, ge=0, le=5),
    db: Session = Depends(get_db)
):
    """
    Récupère tous les restaurants avec filtres
    
    Accessible à tous (pas besoin d'authentification)
    """
    query = db.query(Restaurant).filter(
        Restaurant.deleted_at.is_(None),
        Restaurant.is_active == True
    )
    
    # Filtres
    if city:
        query = query.filter(Restaurant.city.ilike(f"%{city}%"))
    if cuisine_type:
        query = query.filter(Restaurant.cuisine_type.ilike(f"%{cuisine_type}%"))
    if is_open is not None:
        query = query.filter(Restaurant.is_open == is_open)
    if min_rating is not None:
        query = query.filter(Restaurant.average_rating >= min_rating)
    
    # Compter le total
    total = query.count()
    
    # Récupérer les résultats
    restaurants = query.offset(skip).limit(limit).all()
    
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "items": restaurants
    }


@router.get("/{restaurant_id}", response_model=RestaurantResponse)
def get_restaurant(
    restaurant_id: int,
    db: Session = Depends(get_db)
):
    """
    Récupère un restaurant par son ID
    
    Accessible à tous
    """
    restaurant = db.query(Restaurant).filter(
        Restaurant.id == restaurant_id,
        Restaurant.deleted_at.is_(None)
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant not found"
        )
    
    return restaurant


@router.put("/{restaurant_id}", response_model=RestaurantResponse)
def update_restaurant(
    restaurant_id: int,
    restaurant_update: RestaurantUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Met à jour un restaurant
    
    Permissions:
    - ADMIN: peut modifier n'importe quel restaurant
    - RESTAURANT: peut modifier uniquement son propre restaurant
    """
    restaurant = db.query(Restaurant).filter(
        Restaurant.id == restaurant_id,
        Restaurant.deleted_at.is_(None)
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant not found"
        )
    
    # Vérifier les permissions
    is_admin = current_user.role == UserRole.ADMIN
    is_owner = restaurant.owner_id == current_user.id
    
    if not (is_admin or is_owner):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Mettre à jour
    update_data = restaurant_update.dict(exclude_unset=True)
    
    # Si latitude/longitude changent, mettre à jour location
    if 'latitude' in update_data or 'longitude' in update_data:
        lat = update_data.get('latitude', restaurant.latitude)
        lon = update_data.get('longitude', restaurant.longitude)
        restaurant.location = ST_GeogFromText(f'POINT({lon} {lat})')
    
    for field, value in update_data.items():
        setattr(restaurant, field, value)
    
    db.commit()
    db.refresh(restaurant)
    
    return restaurant


@router.patch("/{restaurant_id}/toggle-status", response_model=RestaurantResponse)
def toggle_restaurant_status(
    restaurant_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Change le statut ouvert/fermé du restaurant
    
    Permissions:
    - ADMIN: peut changer le statut de n'importe quel restaurant
    - RESTAURANT: peut changer uniquement son propre statut
    """
    restaurant = db.query(Restaurant).filter(
        Restaurant.id == restaurant_id,
        Restaurant.deleted_at.is_(None)
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant not found"
        )
    
    # Vérifier permissions
    is_admin = current_user.role == UserRole.ADMIN
    is_owner = restaurant.owner_id == current_user.id
    
    if not (is_admin or is_owner):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Toggle
    restaurant.is_open = not restaurant.is_open
    
    db.commit()
    db.refresh(restaurant)
    
    return restaurant


@router.delete("/{restaurant_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_restaurant(
    restaurant_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Supprime un restaurant (soft delete)
    
    Permissions:
    - ADMIN: peut supprimer n'importe quel restaurant
    - RESTAURANT: peut supprimer uniquement son propre restaurant
    """
    restaurant = db.query(Restaurant).filter(
        Restaurant.id == restaurant_id,
        Restaurant.deleted_at.is_(None)
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant not found"
        )
    
    # Vérifier permissions
    is_admin = current_user.role == UserRole.ADMIN
    is_owner = restaurant.owner_id == current_user.id
    
    if not (is_admin or is_owner):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Soft delete
    restaurant.deleted_at = datetime.utcnow()
    restaurant.is_active = False
    
    db.commit()
    
    return None