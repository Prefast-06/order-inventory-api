from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from . import models, schemas
from .database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title='Order & Inventory REST API', version='1.0.0')


@app.get('/')
def root():
    return {'message': 'Order & Inventory REST API is running', 'docs': '/docs'}


@app.post('/users', status_code=201)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.email == user.email).first():
        raise HTTPException(status_code=400, detail='Email already registered')
    new_user = models.User(**user.model_dump())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@app.post('/products', status_code=201)
def create_product(product: schemas.ProductCreate, db: Session = Depends(get_db)):
    if db.query(models.Product).filter(models.Product.sku == product.sku).first():
        raise HTTPException(status_code=400, detail='SKU already exists')
    new_product = models.Product(**product.model_dump())
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product


@app.get('/products')
def list_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    in_stock_only: bool = False,
    db: Session = Depends(get_db),
):
    query = db.query(models.Product)
    if in_stock_only:
        query = query.filter(models.Product.stock > 0)
    return query.offset(skip).limit(limit).all()


@app.post('/orders', status_code=201)
def create_order(order_data: schemas.OrderCreate, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == order_data.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail='User not found')

    try:
        new_order = models.Order(user_id=user.id, total_amount=0.0)
        db.add(new_order)
        db.flush()

        total = 0.0
        for item in order_data.items:
            product = (
                db.query(models.Product)
                .filter(models.Product.id == item.product_id)
                .first()
            )
            if not product:
                raise HTTPException(
                    status_code=404, detail=f'Product {item.product_id} not found'
                )
            if product.stock < item.quantity:
                raise HTTPException(
                    status_code=400,
                    detail=f'Insufficient stock for {product.sku}',
                )

            product.stock -= item.quantity
            line_total = product.price * item.quantity
            total += line_total

            order_item = models.OrderItem(
                order_id=new_order.id,
                product_id=product.id,
                quantity=item.quantity,
                unit_price=product.price,
            )
            db.add(order_item)

        new_order.total_amount = round(total, 2)
        db.commit()
        db.refresh(new_order)
        return {
            'order_id': new_order.id,
            'status': new_order.status,
            'total_amount': new_order.total_amount,
        }

    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail='Transaction failed')


@app.get('/users/{user_id}/orders')
def get_user_orders(user_id: int, db: Session = Depends(get_db)):
    orders = db.query(models.Order).filter(models.Order.user_id == user_id).all()
    return [
        {
            'order_id': o.id,
            'total_amount': o.total_amount,
            'created_at': o.created_at,
            'items_count': len(o.items),
        }
        for o in orders
    ]
