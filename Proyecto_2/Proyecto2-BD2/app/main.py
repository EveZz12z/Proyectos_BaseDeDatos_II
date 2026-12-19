from fastapi import FastAPI
from routers import categories, products, tables, orders, reports

app = FastAPI(
    title="API Restaurante",
    description="Sistema de gestion de carta, mesas, pedidos y reportes",
    version="1.0.0",
)


@app.get("/")
def root():
    return {"mensaje": "API Restaurante Activa"}


app.include_router(categories.router)
app.include_router(products.router)
app.include_router(tables.router)
app.include_router(orders.router)
app.include_router(reports.router)