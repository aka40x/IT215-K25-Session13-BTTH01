from fastapi import FastAPI, Depends, Request
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session

from database import Base, engine, get_db
import schemas
import service
from responses import success_response, error_response

Base.metadata.create_all(bind=engine)

app = FastAPI()

VALID_STATUSES = ("AVAILABLE", "OUT_OF_STOCK")


@app.post("/menu-items")
def create_menu_item(payload: schemas.MenuItemCreate, request: Request, db: Session = Depends(get_db)):
    if payload.status not in VALID_STATUSES:
        return error_response(400, "Trạng thái món ăn không hợp lệ", request.url.path)

    existing = service.get_menu_item_by_code(db, payload.dish_code)
    if existing:
        return error_response(409, "Mã món ăn đã tồn tại", request.url.path)

    try:
        item = service.create_menu_item(db, payload.model_dump())
    except Exception:
        return error_response(500, "Không thể thêm món ăn do lỗi hệ thống", request.url.path)

    data = jsonable_encoder(schemas.MenuItemResponse.model_validate(item))
    return success_response(201, "Thêm món ăn thành công", data, request.url.path)


@app.get("/menu-items")
def list_menu_items(request: Request, db: Session = Depends(get_db)):
    items = service.get_all_menu_items(db)
    data = jsonable_encoder([schemas.MenuItemResponse.model_validate(item) for item in items])
    return success_response(200, "Lấy danh sách món ăn thành công", data, request.url.path)


@app.get("/menu-items/{item_id}")
def get_menu_item(item_id: int, request: Request, db: Session = Depends(get_db)):
    item = service.get_menu_item_by_id(db, item_id)
    if not item:
        return error_response(404, "Menu item not found", request.url.path)

    data = jsonable_encoder(schemas.MenuItemResponse.model_validate(item))
    return success_response(200, "Lấy thông tin món ăn thành công", data, request.url.path)


@app.put("/menu-items/{item_id}")
def update_menu_item(item_id: int, payload: schemas.MenuItemUpdate, request: Request, db: Session = Depends(get_db)):
    item = service.get_menu_item_by_id(db, item_id)
    if not item:
        return error_response(404, "Menu item not found", request.url.path)

    update_data = payload.model_dump(exclude_unset=True)

    if "status" in update_data and update_data["status"] not in VALID_STATUSES:
        return error_response(400, "Trạng thái món ăn không hợp lệ", request.url.path)

    if "dish_code" in update_data:
        duplicate = service.get_menu_item_by_code(db, update_data["dish_code"])
        if duplicate and duplicate.id != item_id:
            return error_response(409, "Mã món ăn đã tồn tại", request.url.path)

    try:
        item = service.update_menu_item(db, item, update_data)
    except Exception:
        return error_response(500, "Không thể cập nhật món ăn do lỗi hệ thống", request.url.path)

    data = jsonable_encoder(schemas.MenuItemResponse.model_validate(item))
    return success_response(200, "Cập nhật món ăn thành công", data, request.url.path)


@app.delete("/menu-items/{item_id}")
def delete_menu_item(item_id: int, request: Request, db: Session = Depends(get_db)):
    item = service.get_menu_item_by_id(db, item_id)
    if not item:
        return error_response(404, "Menu item not found", request.url.path)

    try:
        service.delete_menu_item(db, item)
    except Exception:
        return error_response(500, "Không thể xóa món ăn do lỗi hệ thống", request.url.path)

    return success_response(200, "Xóa món ăn thành công", None, request.url.path)