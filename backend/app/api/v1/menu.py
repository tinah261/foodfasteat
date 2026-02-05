"""
Routes pour la gestion du menu
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.database import get_db
from app.schemas.menu import (
    MenuItemCreate,
    MenuItemUpdate,
    MenuItemResponse,
    MenuListResponse
)
from app.models.menu import MenuItem
from app.models.restaurant import Restaurant
from app.models.user import User
from app.api.deps import get_current_user, get_current_restaurant

router = APIRouter()


@router.post("/restaurants/{restaurant_id}/menu", response_model=MenuItemResponse, status_code=status.HTTP_201_CREATED)
def add_menu_item(
    restaurant_id: int,
    item_data: MenuItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_restaurant)
):
    """
    Ajoute un item au menu d'un restaurant
    """
    # Vérifier que le restaurant existe
    restaurant = db.query(Restaurant).filter(
        Restaurant.id == restaurant_id,
        Restaurant.deleted_at.is_(None)
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant not found"
        )
    
    # Vérifier que l'utilisateur est propriétaire
    if restaurant.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Créer l'item
    db_item = MenuItem(
        restaurant_id=restaurant_id,
        **item_data.dict()
    )
    
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return db_item


@router.get("/restaurants/{restaurant_id}/menu", response_model=MenuListResponse)
def get_restaurant_menu(
    restaurant_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=1000),
    category: Optional[str] = None,
    is_available: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """
    Récupère le menu d'un restaurant
    """
    # Vérifier que le restaurant existe
    restaurant = db.query(Restaurant).filter(
        Restaurant.id == restaurant_id,
        Restaurant.deleted_at.is_(None)
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant not found"
        )
    
    # Query de base
    query = db.query(MenuItem).filter(
        MenuItem.restaurant_id == restaurant_id,
        MenuItem.deleted_at.is_(None)
    )
    
    # Filtres
    if category:
        query = query.filter(MenuItem.category.ilike(f"%{category}%"))
    if is_available is not None:
        query = query.filter(MenuItem.is_available == is_available)
    
    # Compter le total
    total = query.count()
    
    # Récupérer les résultats
    items = query.offset(skip).limit(limit).all()
    
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "items": items
    }


@router.get("/menu/{item_id}", response_model=MenuItemResponse)
def get_menu_item(
    item_id: int,
    db: Session = Depends(get_db)
):
    """
    Récupère un item du menu par son ID
    """
    item = db.query(MenuItem).filter(
        MenuItem.id == item_id,
        MenuItem.deleted_at.is_(None)
    ).first()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Menu item not found"
        )
    
    return item


@router.put("/menu/{item_id}", response_model=MenuItemResponse)
def update_menu_item(
    item_id: int,
    item_update: MenuItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_restaurant)
):
    """
    Met à jour un item du menu
    """
    # Récupérer l'item
    item = db.query(MenuItem).filter(
        MenuItem.id == item_id,
        MenuItem.deleted_at.is_(None)
    ).first()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Menu item not found"
        )
    
    # Vérifier que l'utilisateur est propriétaire du restaurant
    restaurant = db.query(Restaurant).filter(Restaurant.id == item.restaurant_id).first()
    if restaurant.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Mettre à jour
    update_data = item_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(item, field, value)
    
    db.commit()
    db.refresh(item)
    
    return item


@router.patch("/menu/{item_id}/toggle-availability", response_model=MenuItemResponse)
def toggle_menu_item_availability(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_restaurant)
):
    """
    Change la disponibilité d'un item du menu
    """
    item = db.query(MenuItem).filter(
        MenuItem.id == item_id,
        MenuItem.deleted_at.is_(None)
    ).first()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Menu item not found"
        )
    
    # Vérifier permissions
    restaurant = db.query(Restaurant).filter(Restaurant.id == item.restaurant_id).first()
    if restaurant.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Toggle
    item.is_available = not item.is_available
    
    db.commit()
    db.refresh(item)
    
    return item


@router.delete("/menu/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_menu_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_restaurant)
):
    """
    Supprime un item du menu (soft delete)
    """
    item = db.query(MenuItem).filter(
        MenuItem.id == item_id,
        MenuItem.deleted_at.is_(None)
    ).first()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Menu item not found"
        )
    
    # Vérifier permissions
    restaurant = db.query(Restaurant).filter(Restaurant.id == item.restaurant_id).first()
    if restaurant.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Soft delete
    item.deleted_at = datetime.utcnow()
    
    db.commit()
    
    return None