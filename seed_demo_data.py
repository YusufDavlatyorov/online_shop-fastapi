from __future__ import annotations

import sys
from decimal import Decimal
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT_DIR))

import bcrypt
import account.models
import categories.models
import chat.models
import delivery.models
import markets.models
import notifications.models
import orders_cart.models
import products.models
import reviews.models
from account.models import Account, User, UserRole
from categories.models import Category, CategoryField
from chat.models import ChatConversation, ChatMessage, AIChatMessage
from database import Base, SessionLocal, engine
from delivery.models import Address, Delivery, DeliveryStatus
from markets.models import Market
from notifications.models import Notification
from orders_cart.models import Cart, CartItem, Order, OrderStatus, Payment, PaymentStatus
from products.models import Product, ProductImage, ProductVariant
from reviews.models import Review
from sqlalchemy import select


DEMO_PASSWORD = "demo12345"


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def one_or_none(session, model, **filters):
    return session.execute(select(model).filter_by(**filters)).scalar_one_or_none()


def get_or_create_user(session, email: str, full_name: str, role: UserRole, balance: Decimal) -> User:
    user = one_or_none(session, User, email=email)
    if user is None:
        user = User(
            email=email,
            full_name=full_name,
            role=role,
            hashed_password=hash_password(DEMO_PASSWORD),
            is_active=True,
        )
        session.add(user)
        session.flush()
    account = one_or_none(session, Account, user_id=user.id)
    if account is None:
        account = Account(user_id=user.id, balance=balance, currency="USD")
        session.add(account)
    else:
        account.balance = balance
    return user


def get_or_create_category(session, name: str, slug: str, description: str) -> Category:
    category = one_or_none(session, Category, slug=slug)
    if category is None:
        category = Category(name=name, slug=slug, description=description, is_active=True)
        session.add(category)
        session.flush()
    else:
        category.name = name
        category.description = description
        category.is_active = True
    return category


def ensure_category_field(
    session,
    category: Category,
    name: str,
    slug: str,
    field_type: str = "text",
    is_required: bool = False,
    options: str = "",
) -> None:
    field = one_or_none(session, CategoryField, category_id=category.id, slug=slug)
    if field is None:
        session.add(
            CategoryField(
                category_id=category.id,
                name=name,
                slug=slug,
                field_type=field_type,
                is_required=is_required,
                options=options,
            )
        )
    else:
        field.name = name
        field.field_type = field_type
        field.is_required = is_required
        field.options = options


def get_or_create_market(session, seller: User, slug: str, **values) -> Market:
    market = one_or_none(session, Market, slug=slug)
    if market is None:
        market = Market(seller_id=seller.id, slug=slug, **values)
        session.add(market)
        session.flush()
    else:
        for key, value in values.items():
            setattr(market, key, value)
        market.seller_id = seller.id
    return market


def get_or_create_product(session, market: Market, category_model: Category, sku: str, **values) -> Product:
    product = one_or_none(session, Product, sku=sku)
    if product is None:
        product = Product(market_id=market.id, category_id=category_model.id, sku=sku, **values)
        session.add(product)
        session.flush()
    else:
        for key, value in values.items():
            setattr(product, key, value)
        product.market_id = market.id
        product.category_id = category_model.id
        product.category = category_model.name
    return product


def ensure_image(session, product: Product, image_url: str, alt_text: str, sort_order: int, is_primary: bool) -> None:
    image = one_or_none(session, ProductImage, product_id=product.id, image_url=image_url)
    if image is None:
        session.add(
            ProductImage(
                product_id=product.id,
                image_url=image_url,
                alt_text=alt_text,
                sort_order=sort_order,
                is_primary=is_primary,
            )
        )
    else:
        image.alt_text = alt_text
        image.sort_order = sort_order
        image.is_primary = is_primary


def ensure_variant(session, product: Product, sku: str, **values) -> ProductVariant:
    variant = one_or_none(session, ProductVariant, sku=sku)
    if variant is None:
        variant = ProductVariant(product_id=product.id, sku=sku, **values)
        session.add(variant)
        session.flush()
    else:
        for key, value in values.items():
            setattr(variant, key, value)
        variant.product_id = product.id
    return variant


def ensure_address(session, user: User) -> Address:
    address = one_or_none(session, Address, user_id=user.id, postal_code="10001")
    if address is None:
        address = Address(
            user_id=user.id,
            full_name=user.full_name,
            phone="+1 555 0100",
            country="USA",
            city="New York",
            street="25 Market Street",
            postal_code="10001",
            is_default=True,
        )
        session.add(address)
        session.flush()
    return address


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        admin = get_or_create_user(session, "admin@demo.shop", "Demo Admin", UserRole.admin, Decimal("5000.00"))
        seller = get_or_create_user(session, "seller@demo.shop", "Aruzhan Seller", UserRole.seller, Decimal("1250.00"))
        buyer = get_or_create_user(session, "buyer@demo.shop", "Demo Buyer", UserRole.buyer, Decimal("950.00"))

        electronics = get_or_create_category(
            session,
            "Electronics",
            "electronics",
            "Phones, laptops, audio devices, accessories, and smart home products.",
        )
        fashion = get_or_create_category(
            session,
            "Fashion",
            "fashion",
            "Clothing, shoes, bags, and everyday style products.",
        )
        home = get_or_create_category(
            session,
            "Home & Kitchen",
            "home-kitchen",
            "Kitchen tools, home decor, storage, and practical household items.",
        )
        beauty = get_or_create_category(
            session,
            "Beauty",
            "beauty",
            "Skincare, cosmetics, wellness, and personal care products.",
        )

        ensure_category_field(session, electronics, "Brand", "brand", is_required=True)
        ensure_category_field(session, electronics, "Warranty", "warranty", options="6 months,1 year,2 years")
        ensure_category_field(session, fashion, "Size", "size", "select", True, "XS,S,M,L,XL")
        ensure_category_field(session, fashion, "Color", "color", "text", True)
        ensure_category_field(session, home, "Material", "material")
        ensure_category_field(session, beauty, "Skin type", "skin-type", "select", False, "dry,oily,normal,mixed")

        tech_market = get_or_create_market(
            session,
            seller,
            "nova-tech",
            name="Nova Tech Store",
            description="A verified electronics shop with phones, accessories, and smart devices for everyday work and study.",
            short_description="Modern electronics and accessories.",
            logo_url="https://images.unsplash.com/photo-1516321318423-f06f85e504b3",
            banner_url="https://images.unsplash.com/photo-1498049794561-7780e7231661",
            country="Kazakhstan",
            city="Almaty",
            address="Abay Avenue 42",
            phone="+7 701 000 1111",
            email="hello@novatech.example",
            website="https://novatech.example",
            average_rating=Decimal("4.80"),
            total_sales=42,
            is_active=True,
            is_verified=True,
            return_policy="Returns accepted within 14 days if the product is unused and complete.",
            shipping_policy="Standard, express, and pickup delivery are available.",
        )
        style_market = get_or_create_market(
            session,
            seller,
            "urban-style",
            name="Urban Style",
            description="Casual clothing, shoes, and accessories selected for everyday city life.",
            short_description="Everyday clothes and accessories.",
            logo_url="https://images.unsplash.com/photo-1445205170230-053b83016050",
            banner_url="https://images.unsplash.com/photo-1483985988355-763728e1935b",
            country="Kazakhstan",
            city="Astana",
            address="Turan Avenue 18",
            phone="+7 701 000 2222",
            email="team@urbanstyle.example",
            website="https://urbanstyle.example",
            average_rating=Decimal("4.60"),
            total_sales=31,
            is_active=True,
            is_verified=True,
            return_policy="Size exchanges are available within 7 days.",
            shipping_policy="Pickup is free. Courier delivery is available in major cities.",
        )

        phone = get_or_create_product(
            session,
            tech_market,
            electronics,
            "NT-PHONE-X1",
            name="NovaPhone X1",
            description="A fast smartphone with an AMOLED display, long battery life, NFC, and a clean modern design.",
            short_description="AMOLED smartphone with 128 GB storage.",
            price=Decimal("499.00"),
            compare_at_price=Decimal("549.00"),
            stock_count=35,
            barcode="880000000001",
            weight_kg=Decimal("0.190"),
            category=electronics.name,
            brand="Nova",
            tags="phone,smartphone,android,nfc",
            is_active=True,
            is_featured=True,
            average_rating=Decimal("4.80"),
            total_reviews=2,
            total_sold=18,
        )
        headphones = get_or_create_product(
            session,
            tech_market,
            electronics,
            "NT-AUDIO-PRO",
            name="PulseWave Pro Headphones",
            description="Wireless noise-cancelling headphones with soft ear pads, deep bass, and 40 hours of battery life.",
            short_description="Wireless headphones with noise cancellation.",
            price=Decimal("129.00"),
            compare_at_price=Decimal("159.00"),
            stock_count=58,
            barcode="880000000002",
            weight_kg=Decimal("0.280"),
            category=electronics.name,
            brand="PulseWave",
            tags="audio,headphones,wireless,noise-cancelling",
            is_active=True,
            is_featured=True,
            average_rating=Decimal("4.70"),
            total_reviews=1,
            total_sold=24,
        )
        jacket = get_or_create_product(
            session,
            style_market,
            fashion,
            "US-JACKET-01",
            name="City Lightweight Jacket",
            description="A water-resistant lightweight jacket with a relaxed fit and practical inner pockets.",
            short_description="Water-resistant jacket for daily wear.",
            price=Decimal("79.00"),
            compare_at_price=Decimal("99.00"),
            stock_count=44,
            barcode="880000000003",
            weight_kg=Decimal("0.520"),
            category=fashion.name,
            brand="Urban Style",
            tags="jacket,outerwear,casual",
            is_active=True,
            is_featured=False,
            average_rating=Decimal("4.60"),
            total_reviews=1,
            total_sold=11,
        )
        blender = get_or_create_product(
            session,
            tech_market,
            home,
            "HK-BLEND-700",
            name="KitchenFlow Blender 700",
            description="A compact blender with a glass jar, three speed modes, and stainless steel blades.",
            short_description="Compact 700W blender with glass jar.",
            price=Decimal("64.00"),
            compare_at_price=None,
            stock_count=27,
            barcode="880000000004",
            weight_kg=Decimal("2.100"),
            category=home.name,
            brand="KitchenFlow",
            tags="kitchen,blender,home",
            is_active=True,
            is_featured=False,
            average_rating=Decimal("4.40"),
            total_reviews=1,
            total_sold=8,
        )

        ensure_image(session, phone, "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9", "NovaPhone X1 front view", 0, True)
        ensure_image(session, headphones, "https://images.unsplash.com/photo-1505740420928-5e560c06d30e", "PulseWave Pro headphones", 0, True)
        ensure_image(session, jacket, "https://images.unsplash.com/photo-1542291026-7eec264c27ff", "City jacket lifestyle photo", 0, True)
        ensure_image(session, blender, "https://images.unsplash.com/photo-1570222094114-d054a817e56b", "KitchenFlow blender", 0, True)

        phone_black = ensure_variant(
            session,
            phone,
            "NT-PHONE-X1-BLK",
            title="Black / 128 GB",
            option1_name="Color",
            option1_value="Black",
            option2_name="Storage",
            option2_value="128 GB",
            price_delta=Decimal("0.00"),
            stock_count=20,
            image_url="https://images.unsplash.com/photo-1511707171634-5f897ff02aa9",
            weight_kg=Decimal("0.190"),
            is_active=True,
        )
        ensure_variant(
            session,
            phone,
            "NT-PHONE-X1-BLU",
            title="Blue / 256 GB",
            option1_name="Color",
            option1_value="Blue",
            option2_name="Storage",
            option2_value="256 GB",
            price_delta=Decimal("80.00"),
            stock_count=15,
            image_url="https://images.unsplash.com/photo-1598327105666-5b89351aff97",
            weight_kg=Decimal("0.190"),
            is_active=True,
        )
        ensure_variant(
            session,
            jacket,
            "US-JACKET-01-M",
            title="Olive / M",
            option1_name="Color",
            option1_value="Olive",
            option2_name="Size",
            option2_value="M",
            price_delta=Decimal("0.00"),
            stock_count=14,
            image_url="https://images.unsplash.com/photo-1542291026-7eec264c27ff",
            weight_kg=Decimal("0.520"),
            is_active=True,
        )

        address = ensure_address(session, buyer)

        cart = one_or_none(session, Cart, user_id=buyer.id, is_active=True)
        if cart is None:
            cart = Cart(user_id=buyer.id, is_active=True)
            session.add(cart)
            session.flush()
        if one_or_none(session, CartItem, user_id=buyer.id, product_id=headphones.id) is None:
            session.add(CartItem(cart_id=cart.id, user_id=buyer.id, product_id=headphones.id, quantity=1))
        if one_or_none(session, CartItem, user_id=buyer.id, product_id=phone.id, variant_id=phone_black.id) is None:
            session.add(CartItem(cart_id=cart.id, user_id=buyer.id, product_id=phone.id, variant_id=phone_black.id, quantity=1))

        order = session.execute(
            select(Order).where(Order.buyer_id == buyer.id, Order.product_id == phone.id, Order.note == "Demo order for seeded marketplace")
        ).scalar_one_or_none()
        if order is None:
            order = Order(
                buyer_id=buyer.id,
                product_id=phone.id,
                variant_id=phone_black.id,
                address_id=address.id,
                quantity=1,
                unit_price=phone.price,
                total_price=phone.price,
                status=OrderStatus.Paid,
                note="Demo order for seeded marketplace",
            )
            session.add(order)
            session.flush()
        else:
            order.status = OrderStatus.Paid

        buyer_account = one_or_none(session, Account, user_id=buyer.id)
        if one_or_none(session, Payment, external_id="seed_payment_phone_x1") is None:
            session.add(
                Payment(
                    account_id=buyer_account.id,
                    order_id=order.id,
                    amount=order.total_price,
                    currency="USD",
                    status=PaymentStatus.Succeeded,
                    provider="demo_balance",
                    external_id="seed_payment_phone_x1",
                )
            )

        if one_or_none(session, Delivery, order_id=order.id) is None:
            session.add(
                Delivery(
                    order_id=order.id,
                    address_id=address.id,
                    option_code="express",
                    tracking_number="DEMO-TRACK-1001",
                    status=DeliveryStatus.InTransit,
                )
            )

        review_rows = [
            (buyer.id, phone.id, 5, "Fast phone, bright screen, and the battery easily lasts a full day."),
            (buyer.id, headphones.id, 5, "Comfortable headphones with strong noise cancellation for the price."),
            (buyer.id, jacket.id, 4, "Nice lightweight jacket. The medium size fits as expected."),
            (admin.id, blender.id, 4, "Compact and simple to clean, good for smoothies and sauces."),
        ]
        for user_id, product_id, rating, text in review_rows:
            if one_or_none(session, Review, user_id=user_id, product_id=product_id) is None:
                session.add(Review(user_id=user_id, product_id=product_id, rating=rating, text=text))

        conversation = one_or_none(session, ChatConversation, buyer_id=buyer.id, seller_id=seller.id, product_id=phone.id)
        if conversation is None:
            conversation = ChatConversation(buyer_id=buyer.id, seller_id=seller.id, product_id=phone.id)
            session.add(conversation)
            session.flush()
        if not session.execute(select(ChatMessage).where(ChatMessage.conversation_id == conversation.id)).scalars().first():
            session.add_all(
                [
                    ChatMessage(conversation_id=conversation.id, sender_id=buyer.id, content="Hi, is NovaPhone X1 available in blue?"),
                    ChatMessage(conversation_id=conversation.id, sender_id=seller.id, content="Yes, the blue 256 GB variant is in stock and ready to ship."),
                ]
            )

        if not session.execute(select(AIChatMessage).where(AIChatMessage.user_id == buyer.id)).scalars().first():
            session.add_all(
                [
                    AIChatMessage(user_id=buyer.id, role="user", content="Show me a good phone under $600."),
                    AIChatMessage(user_id=buyer.id, role="assistant", content="NovaPhone X1 is a strong match: AMOLED display, NFC, and 128 GB storage for $499."),
                ]
            )

        notification_messages = [
            "Welcome to the demo marketplace!",
            "Payment successful for Order #1.",
            "Your express delivery is in transit.",
        ]
        for message in notification_messages:
            if one_or_none(session, Notification, user_id=buyer.id, message=message) is None:
                session.add(Notification(user_id=buyer.id, message=message, is_read=False))

        session.commit()
        print("Demo data is ready.")
        print(f"Admin:  admin@demo.shop / {DEMO_PASSWORD}")
        print(f"Seller: seller@demo.shop / {DEMO_PASSWORD}")
        print(f"Buyer:  buyer@demo.shop / {DEMO_PASSWORD}")


if __name__ == "__main__":
    seed()
