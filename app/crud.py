from decimal import Decimal
from typing import Optional

from sqlalchemy.orm import Session

from . import models, schemas


def create_advertisement(db: Session, data: schemas.AdvertisementCreate) -> models.Advertisement:
    obj = models.Advertisement(
        title=data.title,
        description=data.description,
        price=data.price,
        author=data.author,
    )
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def get_advertisement(db: Session, advertisement_id: int) -> Optional[models.Advertisement]:
    return db.query(models.Advertisement).filter(models.Advertisement.id == advertisement_id).first()


def search_advertisements(
    db: Session,
    title: Optional[str] = None,
    author: Optional[str] = None,
    description: Optional[str] = None,
    min_price: Optional[Decimal] = None,
    max_price: Optional[Decimal] = None,
    skip: int = 0,
    limit: int = 100,
):
    query = db.query(models.Advertisement)

    if title:
        query = query.filter(models.Advertisement.title.ilike(f"%{title}%"))
    if author:
        query = query.filter(models.Advertisement.author.ilike(f"%{author}%"))
    if description:
        query = query.filter(models.Advertisement.description.ilike(f"%{description}%"))
    if min_price is not None:
        query = query.filter(models.Advertisement.price >= min_price)
    if max_price is not None:
        query = query.filter(models.Advertisement.price <= max_price)

    return query.order_by(models.Advertisement.created_at.desc()).offset(skip).limit(limit).all()


def update_advertisement(
    db: Session, advertisement_id: int, data: schemas.AdvertisementUpdate
) -> Optional[models.Advertisement]:
    obj = get_advertisement(db, advertisement_id)
    if obj is None:
        return None
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(obj, field, value)
    db.commit()
    db.refresh(obj)
    return obj


def delete_advertisement(db: Session, advertisement_id: int) -> bool:
    obj = get_advertisement(db, advertisement_id)
    if obj is None:
        return False
    db.delete(obj)
    db.commit()
    return True
