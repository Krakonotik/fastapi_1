from decimal import Decimal
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy.orm import Session

from . import crud, models, schemas
from .database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Advertisement Service",
    description="Сервис объявлений купли/продажи",
    version="1.0.0",
)


@app.get("/health", tags=["service"])
def health():
    return {"status": "ok"}


# --- ПОИСК (регистрируем раньше, чем путь с {id}) ---
@app.get(
    "/advertisement",
    response_model=List[schemas.AdvertisementResponse],
    tags=["advertisement"],
    summary="Поиск объявлений",
)
def search_advertisements(
    title: Optional[str] = Query(None, description="Подстрока заголовка"),
    author: Optional[str] = Query(None, description="Подстрока автора"),
    description: Optional[str] = Query(None, description="Подстрока описания"),
    min_price: Optional[Decimal] = Query(None, ge=0, description="Минимальная цена"),
    max_price: Optional[Decimal] = Query(None, ge=0, description="Максимальная цена"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    return crud.search_advertisements(
        db,
        title=title,
        author=author,
        description=description,
        min_price=min_price,
        max_price=max_price,
        skip=skip,
        limit=limit,
    )


@app.post(
    "/advertisement",
    response_model=schemas.AdvertisementResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["advertisement"],
    summary="Создать объявление",
)
def create_advertisement(
    advertisement: schemas.AdvertisementCreate,
    db: Session = Depends(get_db),
):
    return crud.create_advertisement(db, advertisement)


@app.get(
    "/advertisement/{advertisement_id}",
    response_model=schemas.AdvertisementResponse,
    tags=["advertisement"],
    summary="Получить объявление по id",
)
def get_advertisement(advertisement_id: int, db: Session = Depends(get_db)):
    obj = crud.get_advertisement(db, advertisement_id)
    if obj is None:
        raise HTTPException(status_code=404, detail="Advertisement not found")
    return obj


@app.patch(
    "/advertisement/{advertisement_id}",
    response_model=schemas.AdvertisementResponse,
    tags=["advertisement"],
    summary="Обновить объявление",
)
def update_advertisement(
    advertisement_id: int,
    advertisement: schemas.AdvertisementUpdate,
    db: Session = Depends(get_db),
):
    obj = crud.update_advertisement(db, advertisement_id, advertisement)
    if obj is None:
        raise HTTPException(status_code=404, detail="Advertisement not found")
    return obj


@app.delete(
    "/advertisement/{advertisement_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["advertisement"],
    summary="Удалить объявление",
)
def delete_advertisement(advertisement_id: int, db: Session = Depends(get_db)):
    if not crud.delete_advertisement(db, advertisement_id):
        raise HTTPException(status_code=404, detail="Advertisement not found")
    return None
