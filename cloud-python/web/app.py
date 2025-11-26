from fastapi import FastAPI
import mysql.connector

app = FastAPI()

def get_db():
    return mysql.connector.connect(
        host="db",
        user="root",
        password="1234",
        database="empresa"
    )

@app.get("/empleados")
def empleados():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM empleados")
    datos = cursor.fetchall()
    cursor.close()
    db.close()
    return datos
