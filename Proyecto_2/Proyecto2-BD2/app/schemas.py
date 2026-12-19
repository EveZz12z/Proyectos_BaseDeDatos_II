from datetime import date, datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


#categorias
class CategoryCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=250)
    description: Optional[str] = Field(None, max_length=1050)


class CategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    description: Optional[str]


#Productos
class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=250)
    description: Optional[str] = Field(None, max_length=1050)
    price: Decimal = Field(..., gt=0, description="El precio debe ser mayor a 0")
    stock: int = Field(..., ge=0, description="El stock no puede ser negativo")
    category_id: Optional[int] = Field(None, gt=0)


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=250)
    description: Optional[str] = Field(None, max_length=1050)
    price: Optional[Decimal] = Field(None, gt=0)
    stock: Optional[int] = Field(None, ge=0)
    category_id: Optional[int] = Field(None, gt=0)


class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    description: Optional[str]
    price: Decimal
    stock: int
    availability: bool
    is_active: bool
    category_id: Optional[int]


#Las mesas
class TableCreate(BaseModel):
    number: int = Field(..., gt=0)
    capacity: int = Field(..., gt=0)


class TableUpdate(BaseModel):
    capacity: Optional[int] = Field(None, gt=0)


class TableResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    number: int
    capacity: int
    availability: bool


#Pedidos
class OrderItemCreate(BaseModel):
    product_id: int = Field(..., gt=0)
    quantity: int = Field(..., gt=0)


class OrderCreate(BaseModel):
    table_id: int = Field(..., gt=0)
    notes: Optional[str] = Field(None, max_length=250)
    items: list[OrderItemCreate] = Field(..., min_length=1)


class OrderDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    product_id: int
    quantity: int
    unit_price: Decimal
    subtotal: Decimal


class OrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    table_id: int
    status: str
    notes: Optional[str]
    total: Decimal
    date_creation: datetime
    details: list[OrderDetailResponse]


# ---------- Reportes ----------
class SalesReportResponse(BaseModel):
    fecha: date
    total_ventas: Decimal
    cantidad_pedidos: int


class TopProductResponse(BaseModel):
    product_id: int
    name: str
    total_vendido: int


class TableStatusDetail(BaseModel):
    number: int
    capacity: int
    estado: str


class TablesStatusResponse(BaseModel):
    total_mesas: int
    mesas_libres: int
    mesas_ocupadas: int
    detalle: list[TableStatusDetail]