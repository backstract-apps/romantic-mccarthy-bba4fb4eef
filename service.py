from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_orders(
    request: Request,
    db: Session,
):

    query = db.query(models.Orders)

    orders_all = query.all()
    orders_all = (
        [new_data.to_dict() for new_data in orders_all] if orders_all else orders_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_all": orders_all},
    }
    return res


async def get_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Orders)
    query = query.filter(and_(models.Orders.id == id))

    orders_one = query.first()

    orders_one = (
        (orders_one.to_dict() if hasattr(orders_one, "to_dict") else vars(orders_one))
        if orders_one
        else orders_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_one": orders_one},
    }
    return res


async def post_orders(
    request: Request,
    db: Session,
    raw_data: schemas.PostOrders,
):
    order_number: str = raw_data.order_number
    user_id: Union[int, float] = raw_data.user_id
    guest_email: str = raw_data.guest_email
    coupon_id: Union[int, float] = raw_data.coupon_id
    subtotal: float = raw_data.subtotal
    discount_amount: float = raw_data.discount_amount
    shipping_cost: float = raw_data.shipping_cost
    total: float = raw_data.total
    status: str = raw_data.status
    payment_status: str = raw_data.payment_status
    shipping_address_line1: str = raw_data.shipping_address_line1
    shipping_address_line2: str = raw_data.shipping_address_line2
    shipping_city: str = raw_data.shipping_city
    shipping_state: str = raw_data.shipping_state
    shipping_postal_code: str = raw_data.shipping_postal_code
    shipping_country: str = raw_data.shipping_country
    shipping_full_name: str = raw_data.shipping_full_name
    estimated_delivery_dt: str = convert_to_datetime(raw_data.estimated_delivery_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "total": total,
        "status": status,
        "user_id": user_id,
        "subtotal": subtotal,
        "coupon_id": coupon_id,
        "guest_email": guest_email,
        "order_number": order_number,
        "created_at_dt": created_at_dt,
        "shipping_city": shipping_city,
        "shipping_cost": shipping_cost,
        "updated_at_dt": updated_at_dt,
        "payment_status": payment_status,
        "shipping_state": shipping_state,
        "discount_amount": discount_amount,
        "shipping_country": shipping_country,
        "shipping_full_name": shipping_full_name,
        "shipping_postal_code": shipping_postal_code,
        "estimated_delivery_dt": estimated_delivery_dt,
        "shipping_address_line1": shipping_address_line1,
        "shipping_address_line2": shipping_address_line2,
    }
    new_orders = models.Orders(**record_to_be_added)
    db.add(new_orders)
    db.commit()
    db.refresh(new_orders)
    orders_inserted_record = new_orders.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_inserted_record": orders_inserted_record},
    }
    return res


async def put_orders_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOrdersId,
):
    id: str = raw_data.id
    order_number: str = raw_data.order_number
    user_id: Union[int, float] = raw_data.user_id
    guest_email: str = raw_data.guest_email
    coupon_id: Union[int, float] = raw_data.coupon_id
    subtotal: float = raw_data.subtotal
    discount_amount: float = raw_data.discount_amount
    shipping_cost: float = raw_data.shipping_cost
    total: float = raw_data.total
    status: str = raw_data.status
    payment_status: str = raw_data.payment_status
    shipping_address_line1: str = raw_data.shipping_address_line1
    shipping_address_line2: str = raw_data.shipping_address_line2
    shipping_city: str = raw_data.shipping_city
    shipping_state: str = raw_data.shipping_state
    shipping_postal_code: str = raw_data.shipping_postal_code
    shipping_country: str = raw_data.shipping_country
    shipping_full_name: str = raw_data.shipping_full_name
    estimated_delivery_dt: str = convert_to_datetime(raw_data.estimated_delivery_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Orders)
    query = query.filter(and_(models.Orders.id == id))
    orders_edited_record = query.first()

    if orders_edited_record:
        for key, value in {
            "id": id,
            "total": total,
            "status": status,
            "user_id": user_id,
            "subtotal": subtotal,
            "coupon_id": coupon_id,
            "guest_email": guest_email,
            "order_number": order_number,
            "created_at_dt": created_at_dt,
            "shipping_city": shipping_city,
            "shipping_cost": shipping_cost,
            "updated_at_dt": updated_at_dt,
            "payment_status": payment_status,
            "shipping_state": shipping_state,
            "discount_amount": discount_amount,
            "shipping_country": shipping_country,
            "shipping_full_name": shipping_full_name,
            "shipping_postal_code": shipping_postal_code,
            "estimated_delivery_dt": estimated_delivery_dt,
            "shipping_address_line1": shipping_address_line1,
            "shipping_address_line2": shipping_address_line2,
        }.items():
            setattr(orders_edited_record, key, value)

        db.commit()

        db.refresh(orders_edited_record)

        orders_edited_record = (
            orders_edited_record.to_dict()
            if hasattr(orders_edited_record, "to_dict")
            else vars(orders_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_edited_record": orders_edited_record},
    }
    return res


async def delete_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Orders)
    query = query.filter(and_(models.Orders.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        orders_deleted = record_to_delete.to_dict()
    else:
        orders_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_deleted": orders_deleted},
    }
    return res


async def get_cart_items(
    request: Request,
    db: Session,
):

    query = db.query(models.CartItems)

    cart_items_all = query.all()
    cart_items_all = (
        [new_data.to_dict() for new_data in cart_items_all]
        if cart_items_all
        else cart_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cart_items_all": cart_items_all},
    }
    return res


async def get_cart_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CartItems)
    query = query.filter(and_(models.CartItems.id == id))

    cart_items_one = query.first()

    cart_items_one = (
        (
            cart_items_one.to_dict()
            if hasattr(cart_items_one, "to_dict")
            else vars(cart_items_one)
        )
        if cart_items_one
        else cart_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cart_items_one": cart_items_one},
    }
    return res


async def post_cart_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostCartItems,
):
    cart_id: Union[int, float] = raw_data.cart_id
    product_id: Union[int, float] = raw_data.product_id
    variant_id: Union[int, float] = raw_data.variant_id
    quantity: Union[int, float] = raw_data.quantity
    unit_price: float = raw_data.unit_price
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "cart_id": cart_id,
        "quantity": quantity,
        "product_id": product_id,
        "unit_price": unit_price,
        "variant_id": variant_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_cart_items = models.CartItems(**record_to_be_added)
    db.add(new_cart_items)
    db.commit()
    db.refresh(new_cart_items)
    cart_items_inserted_record = new_cart_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cart_items_inserted_record": cart_items_inserted_record},
    }
    return res


async def put_cart_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCartItemsId,
):
    id: str = raw_data.id
    cart_id: Union[int, float] = raw_data.cart_id
    product_id: Union[int, float] = raw_data.product_id
    variant_id: Union[int, float] = raw_data.variant_id
    quantity: Union[int, float] = raw_data.quantity
    unit_price: float = raw_data.unit_price
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.CartItems)
    query = query.filter(and_(models.CartItems.id == id))
    cart_items_edited_record = query.first()

    if cart_items_edited_record:
        for key, value in {
            "id": id,
            "cart_id": cart_id,
            "quantity": quantity,
            "product_id": product_id,
            "unit_price": unit_price,
            "variant_id": variant_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(cart_items_edited_record, key, value)

        db.commit()

        db.refresh(cart_items_edited_record)

        cart_items_edited_record = (
            cart_items_edited_record.to_dict()
            if hasattr(cart_items_edited_record, "to_dict")
            else vars(cart_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cart_items_edited_record": cart_items_edited_record},
    }
    return res


async def get_product_tags(
    request: Request,
    db: Session,
):

    query = db.query(models.ProductTags)

    product_tags_all = query.all()
    product_tags_all = (
        [new_data.to_dict() for new_data in product_tags_all]
        if product_tags_all
        else product_tags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_tags_all": product_tags_all},
    }
    return res


async def get_product_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductTags)
    query = query.filter(and_(models.ProductTags.id == id))

    product_tags_one = query.first()

    product_tags_one = (
        (
            product_tags_one.to_dict()
            if hasattr(product_tags_one, "to_dict")
            else vars(product_tags_one)
        )
        if product_tags_one
        else product_tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_tags_one": product_tags_one},
    }
    return res


async def post_product_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostProductTags,
):
    product_id: Union[int, float] = raw_data.product_id
    tag: str = raw_data.tag

    record_to_be_added = {"tag": tag, "product_id": product_id}
    new_product_tags = models.ProductTags(**record_to_be_added)
    db.add(new_product_tags)
    db.commit()
    db.refresh(new_product_tags)
    product_tags_inserted_record = new_product_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_tags_inserted_record": product_tags_inserted_record},
    }
    return res


async def put_product_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductTagsId,
):
    id: str = raw_data.id
    product_id: Union[int, float] = raw_data.product_id
    tag: str = raw_data.tag

    query = db.query(models.ProductTags)
    query = query.filter(and_(models.ProductTags.id == id))
    product_tags_edited_record = query.first()

    if product_tags_edited_record:
        for key, value in {"id": id, "tag": tag, "product_id": product_id}.items():
            setattr(product_tags_edited_record, key, value)

        db.commit()

        db.refresh(product_tags_edited_record)

        product_tags_edited_record = (
            product_tags_edited_record.to_dict()
            if hasattr(product_tags_edited_record, "to_dict")
            else vars(product_tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_tags_edited_record": product_tags_edited_record},
    }
    return res


async def delete_cart_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CartItems)
    query = query.filter(and_(models.CartItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        cart_items_deleted = record_to_delete.to_dict()
    else:
        cart_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cart_items_deleted": cart_items_deleted},
    }
    return res


async def get_product_variants(
    request: Request,
    db: Session,
):

    query = db.query(models.ProductVariants)

    product_variants_all = query.all()
    product_variants_all = (
        [new_data.to_dict() for new_data in product_variants_all]
        if product_variants_all
        else product_variants_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_variants_all": product_variants_all},
    }
    return res


async def get_product_variants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductVariants)
    query = query.filter(and_(models.ProductVariants.id == id))

    product_variants_one = query.first()

    product_variants_one = (
        (
            product_variants_one.to_dict()
            if hasattr(product_variants_one, "to_dict")
            else vars(product_variants_one)
        )
        if product_variants_one
        else product_variants_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_variants_one": product_variants_one},
    }
    return res


async def post_product_variants(
    request: Request,
    db: Session,
    raw_data: schemas.PostProductVariants,
):
    product_id: Union[int, float] = raw_data.product_id
    label: str = raw_data.label
    value: str = raw_data.value
    price_modifier: float = raw_data.price_modifier
    stock_quantity: Union[int, float] = raw_data.stock_quantity
    sku: str = raw_data.sku
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "sku": sku,
        "label": label,
        "value": value,
        "product_id": product_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "price_modifier": price_modifier,
        "stock_quantity": stock_quantity,
    }
    new_product_variants = models.ProductVariants(**record_to_be_added)
    db.add(new_product_variants)
    db.commit()
    db.refresh(new_product_variants)
    product_variants_inserted_record = new_product_variants.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_variants_inserted_record": product_variants_inserted_record},
    }
    return res


async def put_product_variants_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductVariantsId,
):
    id: str = raw_data.id
    product_id: Union[int, float] = raw_data.product_id
    label: str = raw_data.label
    value: str = raw_data.value
    price_modifier: float = raw_data.price_modifier
    stock_quantity: Union[int, float] = raw_data.stock_quantity
    sku: str = raw_data.sku
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.ProductVariants)
    query = query.filter(and_(models.ProductVariants.id == id))
    product_variants_edited_record = query.first()

    if product_variants_edited_record:
        for key, value in {
            "id": id,
            "sku": sku,
            "label": label,
            "value": value,
            "product_id": product_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "price_modifier": price_modifier,
            "stock_quantity": stock_quantity,
        }.items():
            setattr(product_variants_edited_record, key, value)

        db.commit()

        db.refresh(product_variants_edited_record)

        product_variants_edited_record = (
            product_variants_edited_record.to_dict()
            if hasattr(product_variants_edited_record, "to_dict")
            else vars(product_variants_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_variants_edited_record": product_variants_edited_record},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def delete_product_variants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductVariants)
    query = query.filter(and_(models.ProductVariants.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        product_variants_deleted = record_to_delete.to_dict()
    else:
        product_variants_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_variants_deleted": product_variants_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """v60-ZdAm3kAIdgWjRZSKvkk9I1jx2NQY37Bm_z4i1Nk="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_product_images(
    request: Request,
    db: Session,
):

    query = db.query(models.ProductImages)

    product_images_all = query.all()
    product_images_all = (
        [new_data.to_dict() for new_data in product_images_all]
        if product_images_all
        else product_images_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_all": product_images_all},
    }
    return res


async def get_product_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductImages)
    query = query.filter(and_(models.ProductImages.id == id))

    product_images_one = query.first()

    product_images_one = (
        (
            product_images_one.to_dict()
            if hasattr(product_images_one, "to_dict")
            else vars(product_images_one)
        )
        if product_images_one
        else product_images_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_one": product_images_one},
    }
    return res


async def post_product_images(
    request: Request,
    db: Session,
    raw_data: schemas.PostProductImages,
):
    product_id: Union[int, float] = raw_data.product_id
    image_url: str = raw_data.image_url
    alt_text: str = raw_data.alt_text
    sort_order: Union[int, float] = raw_data.sort_order
    is_primary: Union[int, float] = raw_data.is_primary
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "alt_text": alt_text,
        "image_url": image_url,
        "is_primary": is_primary,
        "product_id": product_id,
        "sort_order": sort_order,
        "created_at_dt": created_at_dt,
    }
    new_product_images = models.ProductImages(**record_to_be_added)
    db.add(new_product_images)
    db.commit()
    db.refresh(new_product_images)
    product_images_inserted_record = new_product_images.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_inserted_record": product_images_inserted_record},
    }
    return res


async def put_product_images_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductImagesId,
):
    id: str = raw_data.id
    product_id: Union[int, float] = raw_data.product_id
    image_url: str = raw_data.image_url
    alt_text: str = raw_data.alt_text
    sort_order: Union[int, float] = raw_data.sort_order
    is_primary: Union[int, float] = raw_data.is_primary
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ProductImages)
    query = query.filter(and_(models.ProductImages.id == id))
    product_images_edited_record = query.first()

    if product_images_edited_record:
        for key, value in {
            "id": id,
            "alt_text": alt_text,
            "image_url": image_url,
            "is_primary": is_primary,
            "product_id": product_id,
            "sort_order": sort_order,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(product_images_edited_record, key, value)

        db.commit()

        db.refresh(product_images_edited_record)

        product_images_edited_record = (
            product_images_edited_record.to_dict()
            if hasattr(product_images_edited_record, "to_dict")
            else vars(product_images_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_edited_record": product_images_edited_record},
    }
    return res


async def delete_product_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductImages)
    query = query.filter(and_(models.ProductImages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        product_images_deleted = record_to_delete.to_dict()
    else:
        product_images_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_deleted": product_images_deleted},
    }
    return res


async def delete_product_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductTags)
    query = query.filter(and_(models.ProductTags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        product_tags_deleted = record_to_delete.to_dict()
    else:
        product_tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_tags_deleted": product_tags_deleted},
    }
    return res


async def get_coupons(
    request: Request,
    db: Session,
):

    query = db.query(models.Coupons)

    coupons_all = query.all()
    coupons_all = (
        [new_data.to_dict() for new_data in coupons_all] if coupons_all else coupons_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"coupons_all": coupons_all},
    }
    return res


async def get_coupons_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Coupons)
    query = query.filter(and_(models.Coupons.id == id))

    coupons_one = query.first()

    coupons_one = (
        (
            coupons_one.to_dict()
            if hasattr(coupons_one, "to_dict")
            else vars(coupons_one)
        )
        if coupons_one
        else coupons_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"coupons_one": coupons_one},
    }
    return res


async def post_coupons(
    request: Request,
    db: Session,
    raw_data: schemas.PostCoupons,
):
    code: str = raw_data.code
    discount_type: str = raw_data.discount_type
    discount_value: float = raw_data.discount_value
    minimum_order_amount: float = raw_data.minimum_order_amount
    usage_limit: Union[int, float] = raw_data.usage_limit
    usage_count: Union[int, float] = raw_data.usage_count
    is_active: Union[int, float] = raw_data.is_active
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "code": code,
        "is_active": is_active,
        "usage_count": usage_count,
        "usage_limit": usage_limit,
        "created_at_dt": created_at_dt,
        "discount_type": discount_type,
        "expires_at_dt": expires_at_dt,
        "updated_at_dt": updated_at_dt,
        "discount_value": discount_value,
        "minimum_order_amount": minimum_order_amount,
    }
    new_coupons = models.Coupons(**record_to_be_added)
    db.add(new_coupons)
    db.commit()
    db.refresh(new_coupons)
    coupons_inserted_record = new_coupons.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"coupons_inserted_record": coupons_inserted_record},
    }
    return res


async def put_coupons_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCouponsId,
):
    id: str = raw_data.id
    code: str = raw_data.code
    discount_type: str = raw_data.discount_type
    discount_value: float = raw_data.discount_value
    minimum_order_amount: float = raw_data.minimum_order_amount
    usage_limit: Union[int, float] = raw_data.usage_limit
    usage_count: Union[int, float] = raw_data.usage_count
    is_active: Union[int, float] = raw_data.is_active
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Coupons)
    query = query.filter(and_(models.Coupons.id == id))
    coupons_edited_record = query.first()

    if coupons_edited_record:
        for key, value in {
            "id": id,
            "code": code,
            "is_active": is_active,
            "usage_count": usage_count,
            "usage_limit": usage_limit,
            "created_at_dt": created_at_dt,
            "discount_type": discount_type,
            "expires_at_dt": expires_at_dt,
            "updated_at_dt": updated_at_dt,
            "discount_value": discount_value,
            "minimum_order_amount": minimum_order_amount,
        }.items():
            setattr(coupons_edited_record, key, value)

        db.commit()

        db.refresh(coupons_edited_record)

        coupons_edited_record = (
            coupons_edited_record.to_dict()
            if hasattr(coupons_edited_record, "to_dict")
            else vars(coupons_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"coupons_edited_record": coupons_edited_record},
    }
    return res


async def delete_coupons_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Coupons)
    query = query.filter(and_(models.Coupons.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        coupons_deleted = record_to_delete.to_dict()
    else:
        coupons_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"coupons_deleted": coupons_deleted},
    }
    return res


async def get_user_addresses(
    request: Request,
    db: Session,
):

    query = db.query(models.UserAddresses)

    user_addresses_all = query.all()
    user_addresses_all = (
        [new_data.to_dict() for new_data in user_addresses_all]
        if user_addresses_all
        else user_addresses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_addresses_all": user_addresses_all},
    }
    return res


async def get_user_addresses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserAddresses)
    query = query.filter(and_(models.UserAddresses.id == id))

    user_addresses_one = query.first()

    user_addresses_one = (
        (
            user_addresses_one.to_dict()
            if hasattr(user_addresses_one, "to_dict")
            else vars(user_addresses_one)
        )
        if user_addresses_one
        else user_addresses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_addresses_one": user_addresses_one},
    }
    return res


async def post_user_addresses(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserAddresses,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    address_line1: str = raw_data.address_line1
    address_line2: str = raw_data.address_line2
    city: str = raw_data.city
    state: str = raw_data.state
    postal_code: str = raw_data.postal_code
    country: str = raw_data.country
    is_default: Union[int, float] = raw_data.is_default
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "city": city,
        "state": state,
        "country": country,
        "user_id": user_id,
        "full_name": full_name,
        "is_default": is_default,
        "postal_code": postal_code,
        "address_line1": address_line1,
        "address_line2": address_line2,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_user_addresses = models.UserAddresses(**record_to_be_added)
    db.add(new_user_addresses)
    db.commit()
    db.refresh(new_user_addresses)
    user_addresses_inserted_record = new_user_addresses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_addresses_inserted_record": user_addresses_inserted_record},
    }
    return res


async def put_user_addresses_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserAddressesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    address_line1: str = raw_data.address_line1
    address_line2: str = raw_data.address_line2
    city: str = raw_data.city
    state: str = raw_data.state
    postal_code: str = raw_data.postal_code
    country: str = raw_data.country
    is_default: Union[int, float] = raw_data.is_default
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserAddresses)
    query = query.filter(and_(models.UserAddresses.id == id))
    user_addresses_edited_record = query.first()

    if user_addresses_edited_record:
        for key, value in {
            "id": id,
            "city": city,
            "state": state,
            "country": country,
            "user_id": user_id,
            "full_name": full_name,
            "is_default": is_default,
            "postal_code": postal_code,
            "address_line1": address_line1,
            "address_line2": address_line2,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(user_addresses_edited_record, key, value)

        db.commit()

        db.refresh(user_addresses_edited_record)

        user_addresses_edited_record = (
            user_addresses_edited_record.to_dict()
            if hasattr(user_addresses_edited_record, "to_dict")
            else vars(user_addresses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_addresses_edited_record": user_addresses_edited_record},
    }
    return res


async def get_order_items(
    request: Request,
    db: Session,
):

    query = db.query(models.OrderItems)

    order_items_all = query.all()
    order_items_all = (
        [new_data.to_dict() for new_data in order_items_all]
        if order_items_all
        else order_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_all": order_items_all},
    }
    return res


async def get_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OrderItems)
    query = query.filter(and_(models.OrderItems.id == id))

    order_items_one = query.first()

    order_items_one = (
        (
            order_items_one.to_dict()
            if hasattr(order_items_one, "to_dict")
            else vars(order_items_one)
        )
        if order_items_one
        else order_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_one": order_items_one},
    }
    return res


async def post_order_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostOrderItems,
):
    order_id: Union[int, float] = raw_data.order_id
    product_id: Union[int, float] = raw_data.product_id
    variant_id: Union[int, float] = raw_data.variant_id
    product_name: str = raw_data.product_name
    variant_label: str = raw_data.variant_label
    quantity: Union[int, float] = raw_data.quantity
    unit_price: float = raw_data.unit_price

    record_to_be_added = {
        "order_id": order_id,
        "quantity": quantity,
        "product_id": product_id,
        "unit_price": unit_price,
        "variant_id": variant_id,
        "product_name": product_name,
        "variant_label": variant_label,
    }
    new_order_items = models.OrderItems(**record_to_be_added)
    db.add(new_order_items)
    db.commit()
    db.refresh(new_order_items)
    order_items_inserted_record = new_order_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_inserted_record": order_items_inserted_record},
    }
    return res


async def put_order_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOrderItemsId,
):
    id: str = raw_data.id
    order_id: Union[int, float] = raw_data.order_id
    product_id: Union[int, float] = raw_data.product_id
    variant_id: Union[int, float] = raw_data.variant_id
    product_name: str = raw_data.product_name
    variant_label: str = raw_data.variant_label
    quantity: Union[int, float] = raw_data.quantity
    unit_price: float = raw_data.unit_price

    query = db.query(models.OrderItems)
    query = query.filter(and_(models.OrderItems.id == id))
    order_items_edited_record = query.first()

    if order_items_edited_record:
        for key, value in {
            "id": id,
            "order_id": order_id,
            "quantity": quantity,
            "product_id": product_id,
            "unit_price": unit_price,
            "variant_id": variant_id,
            "product_name": product_name,
            "variant_label": variant_label,
        }.items():
            setattr(order_items_edited_record, key, value)

        db.commit()

        db.refresh(order_items_edited_record)

        order_items_edited_record = (
            order_items_edited_record.to_dict()
            if hasattr(order_items_edited_record, "to_dict")
            else vars(order_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_edited_record": order_items_edited_record},
    }
    return res


async def delete_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OrderItems)
    query = query.filter(and_(models.OrderItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        order_items_deleted = record_to_delete.to_dict()
    else:
        order_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_deleted": order_items_deleted},
    }
    return res


async def get_carts(
    request: Request,
    db: Session,
):

    query = db.query(models.Carts)

    carts_all = query.all()
    carts_all = (
        [new_data.to_dict() for new_data in carts_all] if carts_all else carts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"carts_all": carts_all},
    }
    return res


async def get_carts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Carts)
    query = query.filter(and_(models.Carts.id == id))

    carts_one = query.first()

    carts_one = (
        (carts_one.to_dict() if hasattr(carts_one, "to_dict") else vars(carts_one))
        if carts_one
        else carts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"carts_one": carts_one},
    }
    return res


async def post_carts(
    request: Request,
    db: Session,
    raw_data: schemas.PostCarts,
):
    user_id: Union[int, float] = raw_data.user_id
    session_id: str = raw_data.session_id
    coupon_id: Union[int, float] = raw_data.coupon_id
    discount_amount: float = raw_data.discount_amount
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "coupon_id": coupon_id,
        "session_id": session_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "discount_amount": discount_amount,
    }
    new_carts = models.Carts(**record_to_be_added)
    db.add(new_carts)
    db.commit()
    db.refresh(new_carts)
    carts_inserted_record = new_carts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"carts_inserted_record": carts_inserted_record},
    }
    return res


async def put_carts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCartsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    session_id: str = raw_data.session_id
    coupon_id: Union[int, float] = raw_data.coupon_id
    discount_amount: float = raw_data.discount_amount
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Carts)
    query = query.filter(and_(models.Carts.id == id))
    carts_edited_record = query.first()

    if carts_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "coupon_id": coupon_id,
            "session_id": session_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "discount_amount": discount_amount,
        }.items():
            setattr(carts_edited_record, key, value)

        db.commit()

        db.refresh(carts_edited_record)

        carts_edited_record = (
            carts_edited_record.to_dict()
            if hasattr(carts_edited_record, "to_dict")
            else vars(carts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"carts_edited_record": carts_edited_record},
    }
    return res


async def delete_carts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Carts)
    query = query.filter(and_(models.Carts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        carts_deleted = record_to_delete.to_dict()
    else:
        carts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"carts_deleted": carts_deleted},
    }
    return res


async def get_products(
    request: Request,
    db: Session,
):

    query = db.query(models.Products)

    products_all = query.all()
    products_all = (
        [new_data.to_dict() for new_data in products_all]
        if products_all
        else products_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_all": products_all},
    }
    return res


async def get_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))

    products_one = query.first()

    products_one = (
        (
            products_one.to_dict()
            if hasattr(products_one, "to_dict")
            else vars(products_one)
        )
        if products_one
        else products_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_one": products_one},
    }
    return res


async def post_products(
    request: Request,
    db: Session,
    raw_data: schemas.PostProducts,
):
    category_id: Union[int, float] = raw_data.category_id
    name: str = raw_data.name
    description: str = raw_data.description
    price: float = raw_data.price
    compare_at_price: float = raw_data.compare_at_price
    stock_quantity: Union[int, float] = raw_data.stock_quantity
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "price": price,
        "is_active": is_active,
        "category_id": category_id,
        "description": description,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "stock_quantity": stock_quantity,
        "compare_at_price": compare_at_price,
    }
    new_products = models.Products(**record_to_be_added)
    db.add(new_products)
    db.commit()
    db.refresh(new_products)
    products_inserted_record = new_products.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_inserted_record": products_inserted_record},
    }
    return res


async def put_products_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductsId,
):
    id: str = raw_data.id
    category_id: Union[int, float] = raw_data.category_id
    name: str = raw_data.name
    description: str = raw_data.description
    price: float = raw_data.price
    compare_at_price: float = raw_data.compare_at_price
    stock_quantity: Union[int, float] = raw_data.stock_quantity
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))
    products_edited_record = query.first()

    if products_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "price": price,
            "is_active": is_active,
            "category_id": category_id,
            "description": description,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "stock_quantity": stock_quantity,
            "compare_at_price": compare_at_price,
        }.items():
            setattr(products_edited_record, key, value)

        db.commit()

        db.refresh(products_edited_record)

        products_edited_record = (
            products_edited_record.to_dict()
            if hasattr(products_edited_record, "to_dict")
            else vars(products_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_edited_record": products_edited_record},
    }
    return res


async def delete_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        products_deleted = record_to_delete.to_dict()
    else:
        products_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_deleted": products_deleted},
    }
    return res


async def get_promotions(
    request: Request,
    db: Session,
):

    query = db.query(models.Promotions)

    promotions_all = query.all()
    promotions_all = (
        [new_data.to_dict() for new_data in promotions_all]
        if promotions_all
        else promotions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promotions_all": promotions_all},
    }
    return res


async def get_promotions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Promotions)
    query = query.filter(and_(models.Promotions.id == id))

    promotions_one = query.first()

    promotions_one = (
        (
            promotions_one.to_dict()
            if hasattr(promotions_one, "to_dict")
            else vars(promotions_one)
        )
        if promotions_one
        else promotions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promotions_one": promotions_one},
    }
    return res


async def post_promotions(
    request: Request,
    db: Session,
    raw_data: schemas.PostPromotions,
):
    title: str = raw_data.title
    description: str = raw_data.description
    banner_image_url: str = raw_data.banner_image_url
    link_url: str = raw_data.link_url
    is_active: Union[int, float] = raw_data.is_active
    starts_at_dt: str = convert_to_datetime(raw_data.starts_at_dt)
    ends_at_dt: str = convert_to_datetime(raw_data.ends_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "link_url": link_url,
        "is_active": is_active,
        "ends_at_dt": ends_at_dt,
        "description": description,
        "starts_at_dt": starts_at_dt,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "banner_image_url": banner_image_url,
    }
    new_promotions = models.Promotions(**record_to_be_added)
    db.add(new_promotions)
    db.commit()
    db.refresh(new_promotions)
    promotions_inserted_record = new_promotions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promotions_inserted_record": promotions_inserted_record},
    }
    return res


async def put_promotions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPromotionsId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    description: str = raw_data.description
    banner_image_url: str = raw_data.banner_image_url
    link_url: str = raw_data.link_url
    is_active: Union[int, float] = raw_data.is_active
    starts_at_dt: str = convert_to_datetime(raw_data.starts_at_dt)
    ends_at_dt: str = convert_to_datetime(raw_data.ends_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Promotions)
    query = query.filter(and_(models.Promotions.id == id))
    promotions_edited_record = query.first()

    if promotions_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "link_url": link_url,
            "is_active": is_active,
            "ends_at_dt": ends_at_dt,
            "description": description,
            "starts_at_dt": starts_at_dt,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "banner_image_url": banner_image_url,
        }.items():
            setattr(promotions_edited_record, key, value)

        db.commit()

        db.refresh(promotions_edited_record)

        promotions_edited_record = (
            promotions_edited_record.to_dict()
            if hasattr(promotions_edited_record, "to_dict")
            else vars(promotions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promotions_edited_record": promotions_edited_record},
    }
    return res


async def delete_promotions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Promotions)
    query = query.filter(and_(models.Promotions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        promotions_deleted = record_to_delete.to_dict()
    else:
        promotions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promotions_deleted": promotions_deleted},
    }
    return res


async def get_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.Categories)

    categories_all = query.all()
    categories_all = (
        [new_data.to_dict() for new_data in categories_all]
        if categories_all
        else categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_all": categories_all},
    }
    return res


async def get_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    categories_one = query.first()

    categories_one = (
        (
            categories_one.to_dict()
            if hasattr(categories_one, "to_dict")
            else vars(categories_one)
        )
        if categories_one
        else categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_one": categories_one},
    }
    return res


async def post_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostCategories,
):
    name: str = raw_data.name
    slug: str = raw_data.slug
    description: str = raw_data.description
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "slug": slug,
        "is_active": is_active,
        "description": description,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_categories = models.Categories(**record_to_be_added)
    db.add(new_categories)
    db.commit()
    db.refresh(new_categories)
    categories_inserted_record = new_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_inserted_record": categories_inserted_record},
    }
    return res


async def put_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCategoriesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    slug: str = raw_data.slug
    description: str = raw_data.description
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))
    categories_edited_record = query.first()

    if categories_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "slug": slug,
            "is_active": is_active,
            "description": description,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(categories_edited_record, key, value)

        db.commit()

        db.refresh(categories_edited_record)

        categories_edited_record = (
            categories_edited_record.to_dict()
            if hasattr(categories_edited_record, "to_dict")
            else vars(categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_edited_record": categories_edited_record},
    }
    return res


async def delete_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        categories_deleted = record_to_delete.to_dict()
    else:
        categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_deleted": categories_deleted},
    }
    return res


async def delete_user_addresses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserAddresses)
    query = query.filter(and_(models.UserAddresses.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_addresses_deleted = record_to_delete.to_dict()
    else:
        user_addresses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_addresses_deleted": user_addresses_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJob2Jzb25zdGVwaGVuMzEzQGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogIjRmNTMwZjA3ZDZmNDRkOTg5N2YxOWI1OTRmNDgzOTY3IiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMTQiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIlN0ZXBoZW5Ib2Jzb24iLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3NzkxODk3NTAsICJleHBpcnlfdGltZSI6IDE3NzkxODk3NTB92iKUxjtcg9vkiJM-Puk2tJU6eUTNmkz0TRagfjT1200bnjhHW-W4dY73btghXwBxZWx7cuLU__HnE-ESAqnQBw",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_408b83b1e4434d2c9b73a9321bb4eebd",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """v60-ZdAm3kAIdgWjRZSKvkk9I1jx2NQY37Bm_z4i1Nk=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """v60-ZdAm3kAIdgWjRZSKvkk9I1jx2NQY37Bm_z4i1Nk="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
