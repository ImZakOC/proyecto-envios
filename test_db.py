import mysql.connector
db = mysql.connector.connect(host="localhost", user="root", password="root", database="envios_db")
cursor = db.cursor()
cursor.execute("SELECT * FROM ESTADOS")
print(cursor.fetchall())
cursor.close()
db.close()