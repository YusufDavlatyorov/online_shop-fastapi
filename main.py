from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from account.routers import router as account_router
from categories.routers import router as categories_router
from chat.routers import chat_router, ai_router
from database import Base, engine
from delivery.routers import router as delivery_router
from main_page.routers import router as main_page_router
from markets.routers import router as markets_router, stores_router
from notifications.routers import router as notifications_router
from orders_cart.routers import router as orders_cart_router
from payment.routers import router as payment_router
from products.routers import router as products_router
from reviews.routers import router as reviews_router

import account.models
import categories.models
import chat.models
import delivery.models
import markets.models
import notifications.models
import orders_cart.models
import products.models
import reviews.models

app = FastAPI(
    title="E-Commerce Marketplace API",
    version="2.0.0",
    description=(
        "Full-featured marketplace — rich market profiles, products with images & variants, "
        "cart + orders with variant support, seller↔buyer chat, and AI assistant via Groq."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)
    with engine.begin() as conn:
        # ── products ──────────────────────────────────────────────────────────
        prod_cols = {r[1] for r in conn.execute(text("PRAGMA table_info(products)")).fetchall()}
        for col, ddl in [
            ("category_id", "INTEGER"),
            ("short_description", "TEXT NOT NULL DEFAULT ''"),
            ("compare_at_price", "REAL"),
            ("sku", "TEXT NOT NULL DEFAULT ''"),
            ("barcode", "TEXT NOT NULL DEFAULT ''"),
            ("weight_kg", "REAL"),
            ("tags", "TEXT NOT NULL DEFAULT ''"),
            ("is_active", "INTEGER NOT NULL DEFAULT 1"),
            ("is_featured", "INTEGER NOT NULL DEFAULT 0"),
            ("average_rating", "REAL NOT NULL DEFAULT 0"),
            ("total_reviews", "INTEGER NOT NULL DEFAULT 0"),
            ("total_sold", "INTEGER NOT NULL DEFAULT 0"),
            ("created_at", "TEXT"),
            ("updated_at", "TEXT"),
        ]:
            if col not in prod_cols:
                conn.execute(text(f"ALTER TABLE products ADD COLUMN {col} {ddl}"))

        # ── markets ───────────────────────────────────────────────────────────
        mkt_cols = {r[1] for r in conn.execute(text("PRAGMA table_info(markets)")).fetchall()}
        for col, ddl in [
            ("slug", "TEXT NOT NULL DEFAULT ''"),
            ("short_description", "TEXT NOT NULL DEFAULT ''"),
            ("logo_url", "TEXT NOT NULL DEFAULT ''"),
            ("banner_url", "TEXT NOT NULL DEFAULT ''"),
            ("country", "TEXT NOT NULL DEFAULT ''"),
            ("city", "TEXT NOT NULL DEFAULT ''"),
            ("address", "TEXT NOT NULL DEFAULT ''"),
            ("phone", "TEXT NOT NULL DEFAULT ''"),
            ("email", "TEXT NOT NULL DEFAULT ''"),
            ("website", "TEXT NOT NULL DEFAULT ''"),
            ("total_sales", "INTEGER NOT NULL DEFAULT 0"),
            ("is_active", "INTEGER NOT NULL DEFAULT 1"),
            ("is_verified", "INTEGER NOT NULL DEFAULT 0"),
            ("return_policy", "TEXT NOT NULL DEFAULT ''"),
            ("shipping_policy", "TEXT NOT NULL DEFAULT ''"),
            ("created_at", "TEXT"),
            ("updated_at", "TEXT"),
        ]:
            if col not in mkt_cols:
                conn.execute(text(f"ALTER TABLE markets ADD COLUMN {col} {ddl}"))

        # ── cart_items ────────────────────────────────────────────────────────
        ci_cols = {r[1] for r in conn.execute(text("PRAGMA table_info(cart_items)")).fetchall()}
        if "cart_id" not in ci_cols:
            conn.execute(text("ALTER TABLE cart_items ADD COLUMN cart_id INTEGER"))
        if "variant_id" not in ci_cols:
            conn.execute(text("ALTER TABLE cart_items ADD COLUMN variant_id INTEGER"))

        # ── orders ────────────────────────────────────────────────────────────
        ord_cols = {r[1] for r in conn.execute(text("PRAGMA table_info(orders)")).fetchall()}
        for col, ddl in [
            ("variant_id", "INTEGER"),
            ("unit_price", "REAL NOT NULL DEFAULT 0"),
            ("note", "TEXT NOT NULL DEFAULT ''"),
            ("created_at", "TEXT"),
        ]:
            if col not in ord_cols:
                conn.execute(text(f"ALTER TABLE orders ADD COLUMN {col} {ddl}"))


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.get("/health", tags=["system"])
async def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(account_router)
app.include_router(categories_router)
app.include_router(markets_router)
app.include_router(stores_router)
app.include_router(products_router)
app.include_router(main_page_router)
app.include_router(orders_cart_router)
app.include_router(payment_router)
app.include_router(chat_router)
app.include_router(ai_router)
app.include_router(reviews_router)
app.include_router(delivery_router)
app.include_router(notifications_router)
