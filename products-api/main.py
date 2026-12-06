# from typing import Callable,Any

# routes:dict[str,Callable[[Any],Any]]={}

# def route(path:str):
#     def registor_routea(func):
#         routes[path] = func
#         return func
#     return registor_routea
# @route("/shipment")
# def get_shipment():
#     return "Shipment<1222, in delivery phase"

# request:str=""
# while request != "quit":
#     request = input(">")
#     if request in routes:
#         response = routes[request]()
#         print(response)
#     else:
#         print("404 Route not found")
   
from fastapi import FastAPI,HTTPException,status
from typing import Any
from pydantic import BaseModel
app =FastAPI()
class Product(BaseModel):
  name:str
  price:float
  stock:int

shipment={
  1:{"weight":1.2,"content":"Wooden Table","status":"in delivery phase"},
  2:{"weight":1.2,"content":"Desk Table","status":"in delivery phase"},
  3:{"weight":1.2,"content":"Ceramic Table","status":"in delivery phase"}   
}
products={
  1001:{"name":"Pen","price":20},
  1002:{"name":"Pencil","price":10},
  1003:{"name":"Eraser","price":5} ,
  1004:{"name":"Sharpener","price":15},
  1005:{"name":"Stapler","price":25},
  1006:{"name":"Scale","price":50},
  1007:{"name":"Calculator","price":100}
}

@app.get("/product")
def get_Product(id:int|None=None)->dict[str,Any]:
  if not id:
    id=max(products.keys())
    return products[id]
  if id not in products:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Product with the given Id was not found",)
  return products[id]


@app.get('/product/{feild}')
def get_product_feild(feild:str,id:int)->dict[str,Any]:
  return {
    feild:products[id][feild]
  }
@app.post("/product")
def create_prodcut(data:Product)->Product:
    name=data.name
    price=data.price
    stock=data.stock
    if price <=0:
      raise HTTPException(
        status_code=status.HTTP_406_NOT_ACCEPTABLE,
        detail="Product price must be greate than 0"
      )
    new_id=max(products.keys())+1
    products[new_id]={"name":name,"price":price,"stock":stock}
    return products[new_id]

@app.put("/product")
def replace_product(id:int,name:str,price:float,stock:int)->dict[str,Any]:
    if id not in products:
      raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Product with the given Id was not found",)  
    product=products[id]
    product={"name":name,"price":price,"stock":stock}
    products[id]=product
    return products[id]

@app.patch("/product")
def patch_product(id:int,
                 body:dict[str,Any])->dict[str,Any]:
    if id not in products:
      raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Product with the given Id was not found",)
    products[id].update(body)
    # if id not in products:
    #   raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Product with the given Id was not found",)  
    # product=products[id]
    # if name is not None:
    #   product["name"]=name
    # if price is not None:
    #   product["price"]=price
    # if stock is not None:
    #   product["stock"]=stock
    # products[id]=product
    return products[id]

@app.delete("/product")
def delete_product(id:int)->dict[str,Any]:
   if id not in products:
     raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Product with the given Id was not found",)
   products.pop(id)
   return {"detail":f"Deleted the product with id {id}"}

@app.get("/shipment/latest")
def get_shipmentLatest()->dict[str,Any]:
    id=max(shipment.keys())
    return shipment[id]

@app.get("/shipment/{id}")
def get_shipmentById(id:int)->dict[str,Any]:
  if id not in shipment:
    raise HTTPException(status_code=status.
    HTTP_404_NOT_FOUND,detail="Invaid id provided")
  return shipment[id]
@app.get("/shipment")   
def get_shipment(id:int)->dict[str,int|str]:
  return{"id":id,"content":"Wooden Table","status":"in delivery phase"}

@app.get("/")
def root():
  return {"message": "Hello World"}