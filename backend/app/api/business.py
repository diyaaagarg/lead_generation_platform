# from fastapi import APIRouter, Depends
# from sqlalchemy.orm import Session
# from app.crud.business import get_business_by_id
# from app.database.connection import get_db
# from app.schemas.business import BusinessCreate
# from app.crud.business import create_business
# from app.crud.business import get_all_businesses
# from fastapi import HTTPException
# from app.schemas.business import BusinessUpdate
# from app.crud.business import update_business
# from app.crud.business import delete_business
# from app.schemas.business import BusinessResponse
# router = APIRouter(
#     prefix="/businesses",
#     tags=["Businesses"]
# )
# @router.post("/")
# def create_new_business(
#     business: BusinessCreate,
#     db: Session = Depends(get_db)
# ):
#     new_business = create_business(db, business)
#     return {
#         "message": "Business created successfully",
#         "id": new_business.id
#     }
# @router.get("/")
# def read_businesses(
#     db: Session = Depends(get_db)
# ):
#     return get_all_businesses(db)
# @router.get("/{business_id}")
# def read_business(
#     business_id: int,
#     db: Session = Depends(get_db)
# ):
#     business = get_business_by_id(db, business_id)

#     if business is None:
#         raise HTTPException(
#             status_code=404,
#             detail="Business not found"
#         )

#     return business
# @router.put("/{business_id}", response_model=BusinessResponse)
# def edit_business(
#     business_id: int,
#     business: BusinessUpdate,
#     db: Session = Depends(get_db)
# ):
#     updated = update_business(db, business_id, business)

#     if updated is None:
#         raise HTTPException(status_code=404, detail="Business not found")

#     return updated
# @router.delete("/{business_id}")
# def remove_business(
#     business_id: int,
#     db: Session = Depends(get_db)
# ):
#     deleted = delete_business(db, business_id)

#     if not deleted:
#         raise HTTPException(status_code=404, detail="Business not found")

#     return {
#         "message": "Business deleted successfully"
#     }