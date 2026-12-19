PROYECTO 2 - API REST PARA RESTAURANTE
Curso: Base de datos II
Pablo Seron

DPROYECTO 2 - API REST PARA RESTAURANTE (Base de datos II)

API con FastAPI, SQLAlchemy y PostgreSQL para gestionar categorias,
productos, mesas, pedidos y reportes. Migraciones con Alembic.

REQUISITOS
PostgreSQL y uv instalados.

PUESTA EN MARCHA
1. Instalar dependencias:      uv sync
2. Crear la base de datos:     createdb productos
   (la conexion esta en database.py y alembic.ini: postgresql+psycopg:///productos)
3. Crear las tablas:           uv run alembic upgrade head
4. Cargar datos de prueba:     uv run python seed.py
5. Levantar la API:            uv run fastapi dev main.py
6. Documentacion y pruebas:    http://127.0.0.1:8000/docs

ESTRUCTURA
main.py, database.py, Modelos.py, schemas.py, seed.py,
routers/ (categories, products, tables, orders, reports), alembic/

REGLAS PRINCIPALES
- Crear pedido: la mesa no debe tener otro pedido abierto, los productos
  deben estar activos y con stock; se descuenta el stock y se calcula el total.
- Pagar pedido: solo si esta abierto; la mesa queda libre.
- Los productos no se eliminan, se desactivan.
- Las categorias solo se eliminan si no tienen productos.
- Las ventas consideran solo pedidos pagados.
CODIGOS DE ESTADO
200 OK
201 Creado
400 Solicitud invalida
404 No encontrado
409 Conflicto (duplicados, mesa ocupada, stock insuficiente)
422 Error de validacion