from flask import Flask, request, jsonify, render_template
import mysql.connector

app = Flask(__name__)

# Conexión a MySQL
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",
    database="envios_db"
)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/estados', methods=['GET'])
def get_estados():
    cursor = db.cursor()
    cursor.execute("SELECT id_estado, nombre_estado FROM ESTADOS")
    estados = cursor.fetchall()
    cursor.close()
    return jsonify(estados)

@app.route('/ciudades/<int:estado_id>', methods=['GET'])
def get_ciudades(estado_id):
    cursor = db.cursor()
    cursor.callproc('sp_ObtenerCiudadesPorEstado', (estado_id,))
    ciudades = []
    for result in cursor.stored_results():
        ciudades = result.fetchall()
    cursor.close()
    return jsonify(ciudades)

@app.route('/clientes', methods=['GET'])
def get_clientes():
    cursor = db.cursor()
    cursor.execute("SELECT id_cliente, nombre FROM CLIENTES")
    clientes = cursor.fetchall()
    cursor.close()
    return jsonify(clientes)

@app.route('/registrar_envio', methods=['POST'])
def registrar_envio():
    data = request.json
    nombre_cliente = data['nombre_cliente']
    id_ciudad_destino = data['id_ciudad_destino']
    descripcion = data['descripcion']
    
    try:
        cursor = db.cursor()
        
        # Buscar o insertar cliente
        cursor.execute("SELECT id_cliente FROM CLIENTES WHERE nombre = %s", (nombre_cliente,))
        cliente = cursor.fetchone()
        if not cliente:
            cursor.execute("INSERT INTO CLIENTES (nombre, correo) VALUES (%s, %s)", (nombre_cliente, f"{nombre_cliente.replace(' ', '').lower()}@email.com"))
            id_cliente = cursor.lastrowid
        else:
            id_cliente = cliente[0]
        
        # Llamar al SP con OUT parameter
        resultado = cursor.callproc('registrar_envio', (id_cliente, id_ciudad_destino, descripcion, 'Pendiente', None))
        db.commit()
        cursor.close()
        
        # Capturar el mensaje de salida (OUT p_resultado)
        mensaje = resultado[4]
        return jsonify({"mensaje": mensaje}), 200
    except Exception as e:
        db.rollback()
        return jsonify({"mensaje": f"Error: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(debug=True)