from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from database import Session
from Modelos import Category
from schemas import CategoryCreate, CategoryResponse

router = APIRouter(prefix="/categories", tags=["Categorias"])


@router.get("", status_code=200, response_model=list[CategoryResponse])
def listar_categorias():
    with Session() as session:
        return session.execute(select(Category).order_by(Category.name)).scalars().all()


@router.post("", status_code=201, response_model=CategoryResponse)
def crear_categoria(category: CategoryCreate):
    with Session() as session:
        existente = session.execute(
            select(Category).where(Category.name == category.name)
        ).scalar_one_or_none()
        if existente:
            raise HTTPException(status_code=409, detail=f"La categoria '{category.name}' ya existe.")

        nueva = Category(**category.model_dump())
        session.add(nueva)
        session.commit()
        session.refresh(nueva)
        return nueva


@router.delete("/{id}", status_code=200)
def eliminar_categoria(id: int):
    with Session() as session:
        category = session.get(Category, id)
        if not category:
            raise HTTPException(status_code=404, detail="Categoria no encontrada")
        if len(category.products) > 0:
            raise HTTPException(
                status_code=409,
                detail="No se puede eliminar la categoria porque tiene productos asociados.",
            )
        session.delete(category)
        session.commit()
        return {"mensaje": "Categoria eliminada exitosamente"}