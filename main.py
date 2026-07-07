from fastapi import FastAPI, status, Request, HTTPException
from datetime import datetime, timezone
from pydantic import BaseModel , ConfigDict
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "mysql+pymysql://root:123456@localhost:3306/ecommerce_db"
engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class ProductModel(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String(50), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    price = Column(Float, nullable=False)

Base.metadata.create_all(bind=engine)

class ProductResponseDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    sku: str
    name: str
    price: float

class ProductCreate(BaseModel):
    sku: str
    name: str
    price: float

def success_create(status_code, message, data, request: Request):
    return {
        'status_code': status_code,
        'message': message,
        'data': data,
        'error': None,
        'timestamp': datetime.now(timezone.utc).isoformat(),
        'path': request.url.path
    }

app = FastAPI()

@app.post("/products", status_code= status.HTTP_201_CREATED)
def create_product(request: Request, product: ProductCreate):
    db = SessionLocal() 
    try:
        existing_product = db.query(ProductModel).filter(
            ProductModel.sku == product.sku
        ).first()

        if existing_product:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="SKU đã tồn tại."
            )
        
        new_product = ProductModel(
            sku=product.sku,
            name=product.name,
            price=product.price
        )
        db.add(new_product)
        db.commit()
        db.refresh(new_product)

        dto = ProductRequetsDTO.model_validate(new_product)
        return success_create(status.HTTP_201_CREATED, 'Tạo sản phẩm thành công', dto, request)
    

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code= status.HTTP_400_BAD_REQUEST,
            detail= 'Thêm sản phẩm thất bại'
        )
    
    finally:
        db.close()