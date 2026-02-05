"""
Routes pour la gestion des livreurs
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from geoalchemy2.functions import ST_GeogFromText

from app.database import get_db
from app.schemas.courier import (
    CourierCreate,
    CourierUpdate,
    CourierResponse,
    CourierLocationUpdate,
    CourierListResponse
)
from app.models.courier import Courier, CourierStatus
from app.models.user import User
from app.api.deps import get_current_user, get_current_courier, get_current_admin

router = APIRouter()


@router.post("/", response_model=CourierResponse, status_code=status.HTTP_201_CREATED)
def create_courier_profile(
    courier_data: CourierCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_courier)
):
    """
    Crée un profil de livreur
    """
    # Vérifier si l'utilisateur a déjà un profil courier
    existing_courier = db.query(Courier).filter(
        Courier.user_id == current_user.id,
        Courier.deleted_at.is_(None)
    ).first()
    
    if existing_courier:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already has a courier profile"
        )
    
    # Créer le profil
    db_courier = Courier(
        user_id=current_user.id,
        **courier_data.dict()
    )
    
    db.add(db_courier)
    db.commit()
    db.refresh(db_courier)
    
    return db_courier


@router.get("/me", response_model=CourierResponse)
def get_my_courier_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_courier)
):
    """
    Récupère le profil courier de l'utilisateur connecté
    """
    courier = db.query(Courier).filter(
        Courier.user_id == current_user.id,
        Courier.deleted_at.is_(None)
    ).first()
    
    if not courier:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Courier profile not found"
        )
    
    return courier


@router.get("/", response_model=CourierListResponse)
def get_all_couriers(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=1000),
    is_available: Optional[bool] = None,
    status: Optional[CourierStatus] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """
    Récupère tous les livreurs (ADMIN uniquement)
    """
    query = db.query(Courier).filter(Courier.deleted_at.is_(None))
    
    # Filtres
    if is_available is not None:
        query = query.filter(Courier.is_available == is_available)
    if status:
        query = query.filter(Courier.status == status)
    
    # Compter le total
    total = query.count()
    
    # Récupérer les résultats
    couriers = query.offset(skip).limit(limit).all()
    
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "items": couriers
    }


@router.get("/{courier_id}", response_model=CourierResponse)
def get_courier(
    courier_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Récupère un livreur par son ID
    """
    courier = db.query(Courier).filter(
        Courier.id == courier_id,
        Courier.deleted_at.is_(None)
    ).first()
    
    if not courier:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Courier not found"
        )
    
    return courier


@router.put("/{courier_id}", response_model=CourierResponse)
def update_courier(
    courier_id: int,
    courier_update: CourierUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_courier)
):
    """
    Met à jour un profil courier
    """
    courier = db.query(Courier).filter(
        Courier.id == courier_id,
        Courier.deleted_at.is_(None)
    ).first()
    
    if not courier:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Courier not found"
        )
    
    # Vérifier que c'est le bon utilisateur
    if courier.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Mettre à jour
    update_data = courier_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(courier, field, value)
    
    db.commit()
    db.refresh(courier)
    
    return courier


@router.patch("/{courier_id}/location", response_model=CourierResponse)
def update_courier_location(
    courier_id: int,
    location_update: CourierLocationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_courier)
):
    """
    Met à jour la position du livreur
    """
    courier = db.query(Courier).filter(
        Courier.id == courier_id,
        Courier.deleted_at.is_(None)
    ).first()
    
    if not courier:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Courier not found"
        )
    
    # Vérifier que c'est le bon utilisateur
    if courier.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Mettre à jour la position
    courier.current_latitude = location_update.latitude
    courier.current_longitude = location_update.longitude
    courier.current_location = ST_GeogFromText(
        f'POINT({location_update.longitude} {location_update.latitude})'
    )
    courier.last_location_update = datetime.utcnow()
    
    db.commit()
    db.refresh(courier)
    
    return courier


@router.patch("/{courier_id}/toggle-availability", response_model=CourierResponse)
def toggle_courier_availability(
    courier_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_courier)
):
    """
    Change la disponibilité du livreur (online/offline)
    """
    courier = db.query(Courier).filter(
        Courier.id == courier_id,
        Courier.deleted_at.is_(None)
    ).first()
    
    if not courier:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Courier not found"
        )
    
    # Vérifier que c'est le bon utilisateur
    if courier.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Toggle disponibilité
    courier.is_available = not courier.is_available
    
    # Mettre à jour le statut
    if courier.is_available:
        courier.status = CourierStatus.AVAILABLE
    else:
        courier.status = CourierStatus.OFFLINE
    
    db.commit()
    db.refresh(courier)
    
    return courier


@router.delete("/{courier_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_courier(
    courier_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_courier)
):
    """
    Supprime un profil courier (soft delete)
    """
    courier = db.query(Courier).filter(
        Courier.id == courier_id,
        Courier.deleted_at.is_(None)
    ).first()
    
    if not courier:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Courier not found"
        )
    
    # Vérifier que c'est le bon utilisateur
    if courier.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Soft delete
    courier.deleted_at = datetime.utcnow()
    courier.is_active = False
    
    db.commit()
    
    return None