from datetime import datetime
from uuid import uuid4

from sqlalchemy import DateTime, String, func, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):   # создаём класс-чертёж, от него наследуемся, чтобы не писать id везде
    id : Mapped[str] = mapped_column(   # уникальный номер
        String,                         # тип строка
        primary_key = True,             # главный номер
        default=lambda : str(uuid4()),  # создаётся сам
    )


class Order (Base):   # чертёж заказа
    __tablename__ = "orders"   # таблица с именем orders, заказы
    user_id : Mapped[str]      # id пользователя
    status : Mapped[str] = mapped_column(default="created")   # статус, по умолчанию created
    total_amount : Mapped[int]   # общая цена
    created_at : Mapped[datetime] = mapped_column(   # когда создался
        DateTime(timezone=True),       # часовой пояс: время Москвы или Узбекистана
        server_default = func.now(),   # не написал время: ставится нынешнее
        nullable = False,              # пустым быть не может
    )
    items :  Mapped[list["OrderItem"]] = relationship(   # там много товаров, список
        "OrderItem",               # связываем с товарами в заказе
        back_populates ="order",   # связываем с полем order
        cascade ="all, delete-orphan", 
    )


class OrderItem(Base):   # 1 товар в заказе, чтобы знать его цену и тд
    __tablename__ = "order_items"   # таблица вещей заказа
    order_id : Mapped[str] = mapped_column(   # id заказа, тип строка
        ForeignKey("orders.id"),   # ссылка на orders.id, такой заказ должен существовать
        index= True,               # ускоряет поиск товаров заказа
    )
    product_id :  Mapped[str]    # id товара
    product_name : Mapped[str]   # имя
    quantity : Mapped[int]       # сколько штук
    unit_price : Mapped[int]     # цена за штуку
    order : Mapped["Order"] = relationship(   # связываем с заказом
        "Order",
        back_populates="items",   # связываем с полем items
    )





