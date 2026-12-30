import httpx
from decimal import Decimal


class PaymentClient:
    def __init__(self,base_url:str):
        self.base_url=base_url

    def create_payment(self,order_id:str,amount:Decimal):
        json_data = {"order_id" : order_id , "amount" : str(amount)}
        response = httpx.post(f"{self.base_url}/payments", json=json_data)
        response.raise_for_status()
        return response.json()










