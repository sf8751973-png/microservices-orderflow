from decimal import Decimal                # НОВОЕ: точные числа для денег

import httpx                               # НОВОЕ: чтобы ловить ошибки оплаты
from sqlalchemy import select              # запрос «выбери»
from sqlalchemy.orm import Session         # разговор с базой

from app.models import Order, OrderItem       # таблицы заказа и товаров в нём
from app.config import NotFoundError          # наша ошибка «не найдено»
from app.schemas import OrderCreateSchema, OrderReadSchema   # вход и выход
from app.api_clients import CatalogClient, PaymentClient     # клиенты других сервисов


class OrderService:                        # вся логика заказов
    def __init__(
        self,
        session: Session,
        catalog_client: CatalogClient,
        payment_client: PaymentClient,
    ):
        self.session = session             # запоминаем базу
        self.catalog_client = catalog_client   # и клиента каталога
        self.payment_client = payment_client   # и клиента оплаты

    def create_order(self, order_data: OrderCreateSchema) -> OrderReadSchema:
        products = []                      # пустой список для товаров
        for item in order_data.items:      # по очереди каждый товар заказа
            product = self.catalog_client.get_product(item.product_id)   # спрашиваем каталог
            if product is None:            # НОВОЕ: товара нет
                raise NotFoundError        # заказ не создаём
            products.append({              # кладём данные в список
                "product_id": product["id"],
                "product_name": product["name"],
                "quantity": item.quantity,
                "unit_price": Decimal(str(product["price"])),   # НОВОЕ: цена числом
            })

        total_amount = sum(                # общая сумма: цена × количество
            product["unit_price"] * product["quantity"]
            for product in products
        )

        order = Order(                     # новый заказ, пока не в базе
            user_id=order_data.user_id,
            status="created",
            total_amount=total_amount,
        )
        self.session.add(order)            # готовим к сохранению
        self.session.flush()               # отправляем в базу, чтобы получить order.id
        order.items = [                    # товары этого заказа
            OrderItem(order_id=order.id, **product)   # ** раскрывает словарь в поля
            for product in products
        ]
        self.session.commit()              # окончательно сохраняем

        try:                               # НОВОЕ: пробуем создать оплату
            self.payment_client.create_payment(order_id=order.id, amount=total_amount)
        except httpx.HTTPError:            # оплата не прошла
            order.status = "payment_failed"
            self.session.commit()          # сохраняем новый статус

        return OrderReadSchema.model_validate(order)   # ответ по схеме

    def get(self, order_id: str):          # один заказ по id
        order = self.session.get(Order, order_id)
        if order is None:                  # не нашли
            raise NotFoundError
        return order

    def get_all(self):                     # все заказы
        stmt = select(Order)               # запрос: выбрать заказы
        return list(self.session.scalars(stmt).all())   # выполнить и вернуть списком
    
    def delete(self, order_id: str) -> None:
        order = self.get(order_id)
        for item in order.items:
            self.session.delete(item)
        self.session.delete(order)
        self.session.commit()
        