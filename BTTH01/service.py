from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from models import MenuItem


def get_menu_item_by_code(db: Session, dish_code: str):
    return db.query(MenuItem).filter(MenuItem.dish_code == dish_code).first()


def get_menu_item_by_id(db: Session, item_id: int):
    return db.query(MenuItem).filter(MenuItem.id == item_id).first()


def get_all_menu_items(db: Session):
    return db.query(MenuItem).all()


def create_menu_item(db: Session, data: dict):
    item = MenuItem(**data)
    try:
        db.add(item)
        db.commit()
        db.refresh(item)
    except SQLAlchemyError:
        db.rollback()
        raise
    return item


def update_menu_item(db: Session, item: MenuItem, data: dict):
    for key, value in data.items():
        setattr(item, key, value)
    try:
        db.commit()
        db.refresh(item)
    except SQLAlchemyError:
        db.rollback()
        raise
    return item


def delete_menu_item(db: Session, item: MenuItem):
    try:
        db.delete(item)
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise