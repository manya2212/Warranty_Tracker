from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import mysql.connector
from fastapi.middleware.cors import CORSMiddleware

from typing import Literal

app = FastAPI()
mydb = mysql.connector.connect(
    host="127.0.0.1",
    port=3306,
    user="root",
    password="MK@#8529932554",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

cursor = mydb.cursor()
cursor.execute("CREATE DATABASE IF NOT EXISTS warranty_db")
cursor.execute("USE warranty_db")
cursor.execute(
    """CREATE TABLE IF NOT EXISTS warranties (
        product_id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100),
        store VARCHAR(50),
        Warranty TEXT,
        status ENUM('unclaimed', 'claimed', 'in process', 'pending') DEFAULT 'unclaimed'
    )"""
)

class PRODUCT(BaseModel):
    name: str
    store: str
    Warranty: str

class StatusUpdate(BaseModel):
    new_status: Literal["unclaimed", "claimed", "in process", "pending"]
    
@app.post("/product")
def add_product(product_details : PRODUCT):
    product_name = product_details.name
    store_name = product_details.store
    Warranty_details = product_details.Warranty
    cursor.execute(
        "INSERT INTO warranties (name, store, Warranty) VALUES (%s, %s, %s)",
        (product_name, store_name, Warranty_details),
    )
    mydb.commit()
    return {
        "product_id": cursor.lastrowid,
        "message": product_name + " has been added successfully!!"
        }



@app.get("/{product_id}")
def get_product(product_id: int):
    cursor.execute("SELECT * FROM warranties WHERE product_id = %s", (product_id,))
    product = cursor.fetchone() 
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return {
        "product_id": product[0],
        "name": product[1],
        "store": product[2],
        "Warranty": product[3],
        "status": product[4],       
    }
    
    

@app.patch("/update/{product_id}")
def update_status(product_id: int, update: StatusUpdate):
    new_status = update.new_status

    cursor.execute(
        "SELECT * FROM warranties WHERE product_id=%s",
        (product_id,)
    )

    if not cursor.fetchone():
        raise HTTPException(status_code=404, detail="Product not found")

    cursor.execute(
        "UPDATE warranties SET status = %s WHERE product_id = %s",
        (new_status, product_id),
    )
    mydb.commit()
    
    return {"message": "Status updated successfully"}