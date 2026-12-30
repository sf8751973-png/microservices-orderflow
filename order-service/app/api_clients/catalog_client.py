import httpx
from fastapi import HTTPException

class CatalogClient:
    def __init__(self , base_url : str) -> None:
        self.base_url = base_url

    def get_product(self, product_id:str) -> dict | None :
        try:
            response = httpx.get(f"{self.base_url}/products/{product_id}")
        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="Каталог недоступен") 
        if response.status_code == 404:
            return None
        response.raise_for_status()
        return response.json()

