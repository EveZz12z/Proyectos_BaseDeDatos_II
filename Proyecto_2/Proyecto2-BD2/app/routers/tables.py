from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from database import Session
from Modelos import Table
from schemas import TableCreate, TableUpdate, TableResponse

router = APIRouter(prefix="/tables", tags=["Mesas"])


@router.get("", status_code=200, response_model=list[TableResponse])
def listar_mesas():
    with Session() as session:
        return session.execute(select(Table).order_by(Table.number)).scalars().all()


@router.get("/{number}", status_code=200, response_model=TableResponse)
def obtener_mesa(number: int):
    with Session() as session:
        table = session.execute(select(Table).where(Table.number == number)).scalar_one_or_none()
        if not table:
            raise HTTPException(status_code=404, detail="Mesa no encontrada")
        return table


@router.post("", status_code=201, response_model=TableResponse)
def crear_mesa(tab: TableCreate):
    with Session() as session:
        existente = session.execute(select(Table).where(Table.number == tab.number)).scalar_one_or_none()
        if existente:
            raise HTTPException(status_code=409, detail=f"La mesa numero {tab.number} ya existe")

        nueva = Table(**tab.model_dump())
        session.add(nueva)
        session.commit()
        session.refresh(nueva)
        return nueva


@router.patch("/{number}", status_code=200, response_model=TableResponse)
def actualizar_mesa(number: int, datos: TableUpdate):
    with Session() as session:
        table = session.execute(select(Table).where(Table.number == number)).scalar_one_or_none()
        if not table:
            raise HTTPException(status_code=404, detail="Mesa no encontrada")

        for clave, valor in datos.model_dump(exclude_unset=True).items():
            setattr(table, clave, valor)

        session.commit()
        session.refresh(table)
        return table