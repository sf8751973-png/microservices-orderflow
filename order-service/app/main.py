from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.responses import JSONResponse

from app.config import NotFoundError
from app.database import engine
from app.models import Base
from app.schemas import OrderCreateSchema, OrderReadSchema
from app.service import OrderService
from app.dependencies import get_order_service
#from app.rabbitmq import connect_rabbitmq, start_payments_consume

@asynccontextmanager
async def lifespan (_:FastAPI):
   from app.models import OrderItem, Order
   Base.metadata.create_all(bind=engine)
   #connection = await connect_rabbitmq()
   #await start_payments_consume(connection)
   try:
      yield
   finally:
      await connection.close()

app = FastAPI (lifespan=lifespan)


@app.exception_handler(NotFoundError)
def nout_found(request,exc):
   return JSONResponse(status_code=404, content = {"detail" : "Заказ не найдена"})

@app.post("/orders", response_model=OrderReadSchema)
def create_order(
   payload:OrderCreateSchema,
   order_service: OrderService=Depends(get_order_service),
):
   return order_service.create_order(payload)

@app.get("/orders", response_model=list[OrderReadSchema])
def get_orders(
   order_service: OrderService=Depends(get_order_service),
):
   return order_service.get_all()


@app.get("/orders/{order_id}", response_model=OrderReadSchema)
def get_order(order_id:str, 
   order_service: OrderService=Depends(get_order_service),
):
   return order_service.get(order_id)

@app.delete("/orders/{order_id}", status_code=204)
def delete_order(
   order_id:str,
   order_service: OrderService=Depends(get_order_service),
):
   order_service.delete(order_id)









