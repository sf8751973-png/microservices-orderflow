from pydantic import BaseModel, ConfigDict, Field   # основа схемы, настройки, правила


# ---------- ЧТО ПРИСЫЛАЕТ КЛИЕНТ ----------

class OrderItemCreateSchema(BaseModel):   # один товар, который хотят купить
    product_id: str                       # номер товара в каталоге
    quantity: int = Field(gt=0)           # сколько штук, больше нуля


class OrderCreateSchema(BaseModel):       # весь новый заказ
    user_id: str                          # кто заказывает
    items: list[OrderItemCreateSchema] = Field(min_length=1)  # товары, минимум один


# ---------- ЧТО МЫ ОТДАЁМ ----------

class OrderItemReadSchema(BaseModel):     # один товар в ответе
    model_config = ConfigDict(from_attributes=True)  # можно читать из объекта базы

    product_id: str                       # номер товара
    product_name: str                     # название
    quantity: int                         # сколько штук
    unit_price: int                       # цена за штуку


class OrderReadSchema(BaseModel):         # весь заказ в ответе
    model_config = ConfigDict(from_attributes=True)  # можно читать из объекта базы

    id: str                               # номер заказа
    user_id: str                          # чей заказ
    status: str                           # состояние, например "created"
    total_amount: int                     # общая сумма
    items: list[OrderItemReadSchema]      # товары заказа



