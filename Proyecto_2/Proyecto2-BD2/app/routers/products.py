from typing import Optional
from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select

from database import Session
from Modelos import Category, Product
from schemas import ProductCreate, ProductUpdate, ProductResponse

router = APIRouter(prefix="/products", tags=["Productos"])


@router.get("", status_code=200, response_model=list[ProductResponse])
def listar_productos(
    category_id: Optional[int] = Query(None, description="Filtrar por categoria"),
    available: Optional[bool] = Query(None, description="Filtrar por disponibilidad"),
    is_active: Optional[bool] = Query(True, description="Filtrar por activo/no activo"),
):
    with Session() as session:
        query = select(Product)
        if available is not None:
            query = query.where(Product.availability == available)
        if category_id is not None:
            query = query.where(Product.category_id == category_id)
        if is_active is not None:
            query = query.where(Product.is_active == is_active)
        return session.execute(query.order_by(Product.id)).scalars().all()


@router.get("/{id}", status_code=200, response_model=ProductResponse)
def obtener_producto(id: int):
    with Session() as session:
        product = session.get(Product, id)
        if product is None:
            raise HTTPException(status_code=404, detail="Producto no encontrado")
        return product


@router.post("", status_code=201, response_model=ProductResponse)
def crear_producto(producto: ProductCreate):
    with Session() as session:
        if producto.category_id is not None and not session.get(Category, producto.category_id):
            raise HTTPException(status_code=404, detail="La categoria indicada no existe")

        nuevo = Product(**producto.model_dump(), availability=producto.stock > 0)
        session.add(nuevo)
        session.commit()
        session.refresh(nuevo)
        return nuevo


@router.put("/{id}", status_code=200, response_model=ProductResponse)
def actualizar_producto(id: int, datos: ProductUpdate):
    with Session() as session:
        producto = session.get(Product, id)
        if not producto:
            raise HTTPException(status_code=404, detail="Producto no encontrado")

        cambios = datos.model_dump(exclude_unset=True)
        if cambios.get("category_id") is not None and not session.get(Category, cambios["category_id"]):
            raise HTTPException(status_code=404, detail="La categoria indicada no existe")

        for clave, valor in cambios.items():
            setattr(producto, clave, valor)

        if "stock" in cambios:
            producto.availability = producto.stock > 0

        session.commit()
        session.refresh(producto)
        return producto


@router.patch("/{id}/deactivate", status_code=200)
def desactivar_producto(id: int):
    with Session() as session:
        producto = session.get(Product, id)
        if not producto:
            raise HTTPException(status_code=404, detail="Producto no encontrado")
        if not producto.is_active:
            raise HTTPException(status_code=409, detail="El producto ya se encuentra desactivado")

        producto.is_active = False
        session.commit()
        return {"mensaje": "Producto desactivado", "id": id, "is_active": False}