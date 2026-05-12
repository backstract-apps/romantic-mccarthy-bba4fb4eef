from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class CartItems(BaseModel):
    cart_id: int
    product_id: int
    variant_id: Optional[Union[int, float]]=None
    quantity: int
    unit_price: float
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCartItems(BaseModel):
    cart_id: int
    product_id: int
    variant_id: Optional[Union[int, float]]=None
    quantity: int
    unit_price: float
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Carts(BaseModel):
    user_id: Optional[Union[int, float]]=None
    session_id: Optional[str]=None
    coupon_id: Optional[Union[int, float]]=None
    discount_amount: float
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCarts(BaseModel):
    user_id: Optional[Union[int, float]]=None
    session_id: Optional[str]=None
    coupon_id: Optional[Union[int, float]]=None
    discount_amount: float
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Categories(BaseModel):
    name: str
    slug: str
    description: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCategories(BaseModel):
    name: str
    slug: str
    description: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Coupons(BaseModel):
    code: str
    discount_type: str
    discount_value: float
    minimum_order_amount: Optional[float]=None
    usage_limit: Optional[Union[int, float]]=None
    usage_count: int
    is_active: int
    expires_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCoupons(BaseModel):
    code: str
    discount_type: str
    discount_value: float
    minimum_order_amount: Optional[float]=None
    usage_limit: Optional[Union[int, float]]=None
    usage_count: int
    is_active: int
    expires_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class OrderItems(BaseModel):
    order_id: int
    product_id: int
    variant_id: Optional[Union[int, float]]=None
    product_name: str
    variant_label: Optional[str]=None
    quantity: int
    unit_price: float


class ReadOrderItems(BaseModel):
    order_id: int
    product_id: int
    variant_id: Optional[Union[int, float]]=None
    product_name: str
    variant_label: Optional[str]=None
    quantity: int
    unit_price: float
    class Config:
        from_attributes = True


class Orders(BaseModel):
    order_number: str
    user_id: Optional[Union[int, float]]=None
    guest_email: Optional[str]=None
    coupon_id: Optional[Union[int, float]]=None
    subtotal: float
    discount_amount: float
    shipping_cost: float
    total: float
    status: str
    payment_status: str
    shipping_address_line1: str
    shipping_address_line2: Optional[str]=None
    shipping_city: str
    shipping_state: str
    shipping_postal_code: str
    shipping_country: str
    shipping_full_name: str
    estimated_delivery_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadOrders(BaseModel):
    order_number: str
    user_id: Optional[Union[int, float]]=None
    guest_email: Optional[str]=None
    coupon_id: Optional[Union[int, float]]=None
    subtotal: float
    discount_amount: float
    shipping_cost: float
    total: float
    status: str
    payment_status: str
    shipping_address_line1: str
    shipping_address_line2: Optional[str]=None
    shipping_city: str
    shipping_state: str
    shipping_postal_code: str
    shipping_country: str
    shipping_full_name: str
    estimated_delivery_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ProductImages(BaseModel):
    product_id: int
    image_url: str
    alt_text: Optional[str]=None
    sort_order: int
    is_primary: int
    created_at_dt: Optional[Any]=None


class ReadProductImages(BaseModel):
    product_id: int
    image_url: str
    alt_text: Optional[str]=None
    sort_order: int
    is_primary: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ProductTags(BaseModel):
    product_id: int
    tag: str


class ReadProductTags(BaseModel):
    product_id: int
    tag: str
    class Config:
        from_attributes = True


class ProductVariants(BaseModel):
    product_id: int
    label: str
    value: str
    price_modifier: float
    stock_quantity: int
    sku: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProductVariants(BaseModel):
    product_id: int
    label: str
    value: str
    price_modifier: float
    stock_quantity: int
    sku: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Products(BaseModel):
    category_id: Optional[Union[int, float]]=None
    name: str
    description: Optional[str]=None
    price: float
    compare_at_price: Optional[float]=None
    stock_quantity: int
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProducts(BaseModel):
    category_id: Optional[Union[int, float]]=None
    name: str
    description: Optional[str]=None
    price: float
    compare_at_price: Optional[float]=None
    stock_quantity: int
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Promotions(BaseModel):
    title: str
    description: Optional[str]=None
    banner_image_url: Optional[str]=None
    link_url: Optional[str]=None
    is_active: int
    starts_at_dt: Any
    ends_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPromotions(BaseModel):
    title: str
    description: Optional[str]=None
    banner_image_url: Optional[str]=None
    link_url: Optional[str]=None
    is_active: int
    starts_at_dt: Any
    ends_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserAddresses(BaseModel):
    user_id: int
    full_name: str
    address_line1: str
    address_line2: Optional[str]=None
    city: str
    state: str
    postal_code: str
    country: str
    is_default: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserAddresses(BaseModel):
    user_id: int
    full_name: str
    address_line1: str
    address_line2: Optional[str]=None
    city: str
    state: str
    postal_code: str
    country: str
    is_default: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostOrders(BaseModel):
    order_number: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    guest_email: Optional[str]=None
    coupon_id: Optional[Union[int, float]]=None
    subtotal: Any = Field(...)
    discount_amount: Any = Field(...)
    shipping_cost: Any = Field(...)
    total: Any = Field(...)
    status: str = Field(..., max_length=50)
    payment_status: str = Field(..., max_length=50)
    shipping_address_line1: str = Field(..., max_length=255)
    shipping_address_line2: Optional[str]=None
    shipping_city: str = Field(..., max_length=100)
    shipping_state: str = Field(..., max_length=100)
    shipping_postal_code: str = Field(..., max_length=20)
    shipping_country: str = Field(..., max_length=100)
    shipping_full_name: str = Field(..., max_length=255)
    estimated_delivery_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOrdersId(BaseModel):
    id: str = Field(..., max_length=100)
    order_number: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    guest_email: Optional[str]=None
    coupon_id: Optional[Union[int, float]]=None
    subtotal: Any = Field(...)
    discount_amount: Any = Field(...)
    shipping_cost: Any = Field(...)
    total: Any = Field(...)
    status: str = Field(..., max_length=50)
    payment_status: str = Field(..., max_length=50)
    shipping_address_line1: str = Field(..., max_length=255)
    shipping_address_line2: Optional[str]=None
    shipping_city: str = Field(..., max_length=100)
    shipping_state: str = Field(..., max_length=100)
    shipping_postal_code: str = Field(..., max_length=20)
    shipping_country: str = Field(..., max_length=100)
    shipping_full_name: str = Field(..., max_length=255)
    estimated_delivery_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCartItems(BaseModel):
    cart_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    variant_id: Optional[Union[int, float]]=None
    quantity: Union[int, float] = Field(...)
    unit_price: Any = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCartItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    cart_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    variant_id: Optional[Union[int, float]]=None
    quantity: Union[int, float] = Field(...)
    unit_price: Any = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProductTags(BaseModel):
    product_id: Union[int, float] = Field(...)
    tag: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutProductTagsId(BaseModel):
    id: str = Field(..., max_length=100)
    product_id: Union[int, float] = Field(...)
    tag: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostProductVariants(BaseModel):
    product_id: Union[int, float] = Field(...)
    label: str = Field(..., max_length=100)
    value: str = Field(..., max_length=100)
    price_modifier: Any = Field(...)
    stock_quantity: Union[int, float] = Field(...)
    sku: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductVariantsId(BaseModel):
    id: str = Field(..., max_length=100)
    product_id: Union[int, float] = Field(...)
    label: str = Field(..., max_length=100)
    value: str = Field(..., max_length=100)
    price_modifier: Any = Field(...)
    stock_quantity: Union[int, float] = Field(...)
    sku: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostProductImages(BaseModel):
    product_id: Union[int, float] = Field(...)
    image_url: str = Field(..., max_length=1000)
    alt_text: Optional[str]=None
    sort_order: Union[int, float] = Field(...)
    is_primary: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductImagesId(BaseModel):
    id: str = Field(..., max_length=100)
    product_id: Union[int, float] = Field(...)
    image_url: str = Field(..., max_length=1000)
    alt_text: Optional[str]=None
    sort_order: Union[int, float] = Field(...)
    is_primary: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCoupons(BaseModel):
    code: str = Field(..., max_length=100)
    discount_type: str = Field(..., max_length=20)
    discount_value: Any = Field(...)
    minimum_order_amount: Optional[Any]=None
    usage_limit: Optional[Union[int, float]]=None
    usage_count: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    expires_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCouponsId(BaseModel):
    id: str = Field(..., max_length=100)
    code: str = Field(..., max_length=100)
    discount_type: str = Field(..., max_length=20)
    discount_value: Any = Field(...)
    minimum_order_amount: Optional[Any]=None
    usage_limit: Optional[Union[int, float]]=None
    usage_count: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    expires_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserAddresses(BaseModel):
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=255)
    address_line1: str = Field(..., max_length=255)
    address_line2: Optional[str]=None
    city: str = Field(..., max_length=100)
    state: str = Field(..., max_length=100)
    postal_code: str = Field(..., max_length=20)
    country: str = Field(..., max_length=100)
    is_default: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserAddressesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=255)
    address_line1: str = Field(..., max_length=255)
    address_line2: Optional[str]=None
    city: str = Field(..., max_length=100)
    state: str = Field(..., max_length=100)
    postal_code: str = Field(..., max_length=20)
    country: str = Field(..., max_length=100)
    is_default: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOrderItems(BaseModel):
    order_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    variant_id: Optional[Union[int, float]]=None
    product_name: str = Field(..., max_length=255)
    variant_label: Optional[str]=None
    quantity: Union[int, float] = Field(...)
    unit_price: Any = Field(...)

    class Config:
        from_attributes = True



class PutOrderItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    order_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    variant_id: Optional[Union[int, float]]=None
    product_name: str = Field(..., max_length=255)
    variant_label: Optional[str]=None
    quantity: Union[int, float] = Field(...)
    unit_price: Any = Field(...)

    class Config:
        from_attributes = True



class PostCarts(BaseModel):
    user_id: Optional[Union[int, float]]=None
    session_id: Optional[str]=None
    coupon_id: Optional[Union[int, float]]=None
    discount_amount: Any = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCartsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    session_id: Optional[str]=None
    coupon_id: Optional[Union[int, float]]=None
    discount_amount: Any = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProducts(BaseModel):
    category_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=255)
    description: Optional[str]=None
    price: Any = Field(...)
    compare_at_price: Optional[Any]=None
    stock_quantity: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductsId(BaseModel):
    id: str = Field(..., max_length=100)
    category_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=255)
    description: Optional[str]=None
    price: Any = Field(...)
    compare_at_price: Optional[Any]=None
    stock_quantity: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPromotions(BaseModel):
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    banner_image_url: Optional[str]=None
    link_url: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    starts_at_dt: str = Field(..., max_length=100)
    ends_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPromotionsId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    banner_image_url: Optional[str]=None
    link_url: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    starts_at_dt: str = Field(..., max_length=100)
    ends_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCategories(BaseModel):
    name: str = Field(..., max_length=255)
    slug: str = Field(..., max_length=255)
    description: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    slug: str = Field(..., max_length=255)
    description: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetOrdersIdQueryParams(BaseModel):
    """Query parameter validation for get_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOrdersIdQueryParams(BaseModel):
    """Query parameter validation for delete_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCartItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_cart_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_product_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCartItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_cart_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductVariantsIdQueryParams(BaseModel):
    """Query parameter validation for get_product_variants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductVariantsIdQueryParams(BaseModel):
    """Query parameter validation for delete_product_variants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductImagesIdQueryParams(BaseModel):
    """Query parameter validation for get_product_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductImagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_product_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_product_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCouponsIdQueryParams(BaseModel):
    """Query parameter validation for get_coupons_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCouponsIdQueryParams(BaseModel):
    """Query parameter validation for delete_coupons_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserAddressesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_addresses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_order_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_order_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCartsIdQueryParams(BaseModel):
    """Query parameter validation for get_carts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCartsIdQueryParams(BaseModel):
    """Query parameter validation for delete_carts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductsIdQueryParams(BaseModel):
    """Query parameter validation for get_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductsIdQueryParams(BaseModel):
    """Query parameter validation for delete_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPromotionsIdQueryParams(BaseModel):
    """Query parameter validation for get_promotions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePromotionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_promotions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserAddressesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_addresses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
