from decimal import Decimal
from typing import Optional
from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from database import Session
from Modelos import Order, OrderDetail, Product, Table
from schemas import OrderCreate, OrderResponse

router = APIRouter(prefix="/orders", tags=["Pedidos"])


def _cargar_pedido(session, order_id: int) -> Order | None:
    """Obtiene un pedido con su detalle ya cargado."""
    return session.execute(
        select(Order).options(selectinload(Order.details)).where(Order.id == order_id)
    ).scalar_one_or_none()


@router.get("", status_code=200, response_model=list[OrderResponse])
def listar_pedidos(
    status_filter: Optional[str] = Query(None, alias="status", description="abierto o pagado"),
    min_total: Optional[Decimal] = Query(None, ge=0, description="Monto total minimo"),
):
    with Session() as session:
        query = select(Order).options(selectinload(Order.details))
        if status_filter:
            query = query.where(Order.status == status_filter)
        if min_total is not None:
            query = query.where(Order.total >= min_total)
        return session.execute(query.order_by(Order.id)).scalars().all()


@router.post("", status_code=201, response_model=OrderResponse)
def crear_pedido(data: OrderCreate):
    with Session() as session:
        # 1. Validar mesa
        table = session.get(Table, data.table_id)
        if not table:
            raise HTTPException(status_code=404, detail="Mesa no encontrada")

        abierto = session.execute(
            select(Order).where(Order.table_id == data.table_id, Order.status == "abierto")
        ).scalar_one_or_none()
        if abierto or not table.availability:
            raise HTTPException(status_code=409, detail=f"La mesa numero {table.number} ya tiene un pedido abierto.")

        # 2. Agrupar cantidades por producto (por si vienen repetidos)
        cantidades: dict[int, int] = {}
        for item in data.items:
            cantidades[item.product_id] = cantidades.get(item.product_id, 0) + item.quantity

        productos = {
            p.id: p
            for p in session.execute(
                select(Product).where(Product.id.in_(list(cantidades))).with_for_update()
            ).scalars()
        }

        # 3. Validar todo antes de modificar nada
        for pid, qty in cantidades.items():
            producto = productos.get(pid)
            if producto is None:
                raise HTTPException(status_code=404, detail=f"El producto con ID {pid} no existe.")
            if not producto.is_active:
                raise HTTPException(status_code=400, detail=f"El producto '{producto.name}' no está activo.")
            if producto.stock < qty:
                raise HTTPException(
                    status_code=409,
                    detail=f"Stock insuficiente para '{producto.name}'. Disponible: {producto.stock}, solicitado: {qty}.",
                )

        # 4. Crear pedido, descontar stock y calcular total
        table.availability = False
        nuevo = Order(table_id=table.id, notes=data.notes, status="abierto", total=Decimal("0.00"))
        session.add(nuevo)
        session.flush()

        total = Decimal("0.00")
        for pid, qty in cantidades.items():
            producto = productos[pid]
            producto.stock -= qty
            if producto.stock == 0:
                producto.availability = False

            subtotal = producto.price * qty
            total += subtotal
            session.add(OrderDetail(
                order_id=nuevo.id, product_id=pid,
                quantity=qty, unit_price=producto.price, subtotal=subtotal,
            ))

        nuevo.total = total
        session.commit()
        return _cargar_pedido(session, nuevo.id)


@router.get("/{order_id}", status_code=200, response_model=OrderResponse)
def obtener_pedido(order_id: int):
    with Session() as session:
        order = _cargar_pedido(session, order_id)
        if not order:
            raise HTTPException(status_code=404, detail="Pedido no encontrado")
        return order


@router.post("/{order_id}/pay", status_code=200, response_model=OrderResponse)
def pagar_pedido(order_id: int):
    with Session() as session:
        order = _cargar_pedido(session, order_id)
        if not order:
            raise HTTPException(status_code=404, detail="Pedido no encontrado")
        if order.status != "abierto":
            raise HTTPException(
                status_code=409,
                detail=f"El pedido ya no esta abierto (estado actual: '{order.status}').",
            )

        order.status = "pagado"
        mesa = session.get(Table, order.table_id)
        if mesa:
            mesa.availability = True

        session.commit()
        return _cargar_pedido(session, order_id)