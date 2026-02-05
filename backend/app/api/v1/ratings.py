"""
Routes pour la gestion des évaluations
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.database import get_db
from app.schemas.rating import (
    RatingCreate,
    RatingUpdate,
    RatingResponse,
    RatingListResponse
)
from app.models.rating import Rating
from app.models.order import Order, OrderStatus
from app.models.restaurant import Restaurant
from app.models.courier import Courier
from app.models.user import User
from app.api.deps import get_current_user, get_current_client

router = APIRouter()


@router.post("/", response_model=RatingResponse, status_code=status.HTTP_201_CREATED)
def create_rating(
    rating_data: RatingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_client)
):
    """
    Crée une évaluation pour une commande livrée
    """
    # Vérifier que la commande existe
    order = db.query(Order).filter(Order.id == rating_data.order_id).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # ✅ VÉRIFICATION 1: Le client est bien celui qui a fait la commande
    if order.customer_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only rate your own orders"
        )
    
    # ✅ VÉRIFICATION 2: La commande est livrée
    if order.status != OrderStatus.DELIVERED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Can only rate delivered orders. Current status: {order.status.value}"
        )
    
    # ✅ VÉRIFICATION 3: La commande a un livreur assigné
    if not order.courier_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Order has no courier assigned. Cannot create rating without courier."
        )
    
    # ✅ VÉRIFICATION 4: Pas de double évaluation
    existing_rating = db.query(Rating).filter(
        Rating.order_id == rating_data.order_id,
        Rating.deleted_at.is_(None)  # ✅ AJOUT: Vérifier aussi les soft-deleted
    ).first()
    
    if existing_rating:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This order has already been rated"
        )
    
    # ✅ CORRECTION 1: Créer l'évaluation avec toutes les données
    db_rating = Rating(
        customer_id=current_user.id,
        order_id=rating_data.order_id,
        restaurant_id=order.restaurant_id,
        courier_id=order.courier_id,  # ✅ On sait qu'il existe grâce à la vérification 3
        **rating_data.dict(exclude={'order_id'})
    )
    
    db.add(db_rating)
    db.flush()  # Pour obtenir l'ID de l'évaluation
    
    # ✅ CORRECTION 2: Mettre à jour la note moyenne du restaurant avec sqlalchemy.func
    from sqlalchemy import func
    
    restaurant = db.query(Restaurant).filter(
        Restaurant.id == order.restaurant_id,
        Restaurant.deleted_at.is_(None)
    ).first()
    
    if restaurant:
        # Recalculer la moyenne avec une requête optimisée
        avg_overall = db.query(func.avg(Rating.overall_rating)).filter(
            Rating.restaurant_id == restaurant.id,
            Rating.deleted_at.is_(None)
        ).scalar()
        
        avg_restaurant = db.query(func.avg(Rating.restaurant_rating)).filter(
            Rating.restaurant_id == restaurant.id,
            Rating.restaurant_rating.isnot(None),
            Rating.deleted_at.is_(None)
        ).scalar()
        
        total_count = db.query(func.count(Rating.id)).filter(
            Rating.restaurant_id == restaurant.id,
            Rating.deleted_at.is_(None)
        ).scalar()
        
        # ✅ CORRECTION 3: Mettre à jour avec les bonnes moyennes
        restaurant.average_rating = round(float(avg_restaurant or avg_overall or 0), 2)
        restaurant.total_ratings = int(total_count or 0)
        
        print(f"✅ Restaurant {restaurant.id} - Note mise à jour: {restaurant.average_rating} ({restaurant.total_ratings} avis)")
    
    # ✅ CORRECTION 4: Mettre à jour la note moyenne du livreur
    from app.models.courier import Courier
    
    courier = db.query(Courier).filter(
        Courier.id == order.courier_id,
        Courier.deleted_at.is_(None)
    ).first()
    
    if courier:
        # Recalculer la moyenne du livreur
        avg_courier = db.query(func.avg(Rating.courier_rating)).filter(
            Rating.courier_id == courier.id,
            Rating.courier_rating.isnot(None),
            Rating.deleted_at.is_(None)
        ).scalar()
        
        total_count = db.query(func.count(Rating.id)).filter(
            Rating.courier_id == courier.id,
            Rating.courier_rating.isnot(None),
            Rating.deleted_at.is_(None)
        ).scalar()
        
        # ✅ CORRECTION 5: Mettre à jour avec les bonnes moyennes
        courier.average_rating = round(float(avg_courier or 0), 2)
        courier.total_ratings = int(total_count or 0)
        
        print(f"✅ Livreur {courier.id} - Note mise à jour: {courier.average_rating} ({courier.total_ratings} avis)")
    
    db.commit()
    db.refresh(db_rating)
    
    print(f"✅ Évaluation créée pour commande {order.id} par client {current_user.id}")
    
    return db_rating


@router.get("/restaurants/{restaurant_id}", response_model=RatingListResponse)
def get_restaurant_ratings(
    restaurant_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Récupère les évaluations d'un restaurant
    """
    query = db.query(Rating).filter(
        Rating.restaurant_id == restaurant_id,
        Rating.deleted_at.is_(None)
    ).order_by(Rating.created_at.desc())
    
    total = query.count()
    ratings = query.offset(skip).limit(limit).all()
    
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "items": ratings
    }


@router.get("/couriers/{courier_id}", response_model=RatingListResponse)
def get_courier_ratings(
    courier_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Récupère les évaluations d'un livreur
    """
    query = db.query(Rating).filter(
        Rating.courier_id == courier_id,
        Rating.courier_rating.isnot(None),
        Rating.deleted_at.is_(None)
    ).order_by(Rating.created_at.desc())
    
    total = query.count()
    ratings = query.offset(skip).limit(limit).all()
    
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "items": ratings
    }


@router.get("/{rating_id}", response_model=RatingResponse)
def get_rating(
    rating_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Récupère une évaluation par son ID
    """
    rating = db.query(Rating).filter(
        Rating.id == rating_id,
        Rating.deleted_at.is_(None)
    ).first()
    
    if not rating:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rating not found"
        )
    
    return rating


@router.put("/{rating_id}", response_model=RatingResponse)
def update_rating(
    rating_id: int,
    rating_update: RatingUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_client)
):
    """
    Met à jour une évaluation
    """
    rating = db.query(Rating).filter(
        Rating.id == rating_id,
        Rating.deleted_at.is_(None)
    ).first()
    
    if not rating:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rating not found"
        )
    
    # Vérifier que c'est le client qui a créé l'évaluation
    if rating.customer_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Mettre à jour
    update_data = rating_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(rating, field, value)
    
    # Recalculer les moyennes si overall_rating a changé
    if 'overall_rating' in update_data:
        # Restaurant
        restaurant = db.query(Restaurant).filter(
            Restaurant.id == rating.restaurant_id
        ).first()
        if restaurant:
            restaurant_ratings = db.query(Rating).filter(
                Rating.restaurant_id == restaurant.id,
                Rating.deleted_at.is_(None)
            ).all()
            if restaurant_ratings:
                total_rating = sum(r.overall_rating for r in restaurant_ratings)
                restaurant.average_rating = round(total_rating / len(restaurant_ratings), 2)
        
        # Courier
        if rating.courier_id and 'courier_rating' in update_data:
            courier = db.query(Courier).filter(Courier.id == rating.courier_id).first()
            if courier:
                courier_ratings = db.query(Rating).filter(
                    Rating.courier_id == courier.id,
                    Rating.courier_rating.isnot(None),
                    Rating.deleted_at.is_(None)
                ).all()
                if courier_ratings:
                    total_rating = sum(r.courier_rating for r in courier_ratings if r.courier_rating)
                    courier.average_rating = round(total_rating / len(courier_ratings), 2)
    
    db.commit()
    db.refresh(rating)
    
    return rating


@router.delete("/{rating_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_rating(
    rating_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_client)
):
    """
    Supprime une évaluation (soft delete)
    """
    rating = db.query(Rating).filter(
        Rating.id == rating_id,
        Rating.deleted_at.is_(None)
    ).first()
    
    if not rating:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rating not found"
        )
    
    # Vérifier que c'est le client qui a créé l'évaluation
    if rating.customer_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Soft delete
    rating.deleted_at = datetime.utcnow()
    
    # Recalculer les moyennes
    # Restaurant
    restaurant = db.query(Restaurant).filter(
        Restaurant.id == rating.restaurant_id
    ).first()
    if restaurant:
        restaurant_ratings = db.query(Rating).filter(
            Rating.restaurant_id == restaurant.id,
            Rating.deleted_at.is_(None)
        ).all()
        if restaurant_ratings:
            total_rating = sum(r.overall_rating for r in restaurant_ratings)
            restaurant.average_rating = round(total_rating / len(restaurant_ratings), 2)
            restaurant.total_ratings = len(restaurant_ratings)
        else:
            restaurant.average_rating = 0.0
            restaurant.total_ratings = 0
    
    # Courier
    if rating.courier_id:
        courier = db.query(Courier).filter(Courier.id == rating.courier_id).first()
        if courier:
            courier_ratings = db.query(Rating).filter(
                Rating.courier_id == courier.id,
                Rating.courier_rating.isnot(None),
                Rating.deleted_at.is_(None)
            ).all()
            if courier_ratings:
                total_rating = sum(r.courier_rating for r in courier_ratings if r.courier_rating)
                courier.average_rating = round(total_rating / len(courier_ratings), 2)
                courier.total_ratings = len(courier_ratings)
            else:
                courier.average_rating = 0.0
                courier.total_ratings = 0
    
    db.commit()
    
    return None