from flask import Flask, jsonify, render_template
from flask_mysqldb import MySQL


app = Flask(__name__)

app.config['MYSQL_HOST'] = "localhost"
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'tienda_db'

mysql = MySQL(app)

@app.route('/testdb')
def testdb():
    cur = mysql.connection.cursor()
    sql = "SELECT 1"
    cur.execute(sql)
    cur.close()
    return "conexion exitosa"

@app.route('/')
def inicio():
    return render_template('index.html')

#endpoints get categorias
@app.route('/categorias', methods=['GET'])
def listar_categorias():
    cursor = mysql.connection.cursor()
    sql = "SELECT id, nombre FROM categoria"
    cursor.execute(sql)
    datos = cursor.fetchall()
    
    categorias = []
    for fila in datos:
        categorias.append(
            {
                "id": fila[0],
                "nombre": fila[1]
            }
        ) 
    cursor.close()
    return jsonify(categorias)
#endponts get /productos/<id>
@app.route('/productos/<int:id>', methods=['GET'])
def producto_id(id):
    cursor = mysql.connection.cursor()
    sql = "SELECT id, nombre, precio, stock, categoria_id FROM producto WHERE id = %s"
    cursor.execute(sql, (id,))
    datos = cursor.fetchone()

    if datos is None:
        msg = {
            "mensage": "no existe el producto"
        }
        return jsonify({"error": "Producto no encontrado"}), 404
    productos = []
    productos.append(
        {
            "id": datos[0],
            "nombre": datos[1],
            "precio": float(datos[2]),
            "stock": datos[3],
            "categoria_id": datos[4]
        }
    )
    cursor.close()
    return jsonify(productos)

#endpoint get /categorias/<id>

@app.route('/categorias/<int:id>', methods=['GET'])
def categoria_id(id):
    cursor = mysql.connection.cursor()
    sql = "SELECT id, nombre FROM categoria WHERE id = %s"
    cursor.execute(sql, (id,))
    datos = cursor.fetchone()

    if datos is None:
        cursor.close()
        return jsonify({"mensaje": "Categoría no encontrada"})

    categoria = {
        "id": datos[0],
        "nombre": datos[1]
    }

    cursor.close()
    return jsonify(categoria)

#get /productos

@app.route('/productos', methods=['GET'])
def productos():
    cursor = mysql.connection.cursor()
    sql = "SELECT id, nombre, precio, stock, categoria_id FROM producto"
    cursor.execute(sql)
    datos = cursor.fetchall()

    productos = []
    for fila in datos:
        productos.append(
            {
                "id": fila[0],
                "nombre": fila[1],
                "precio": float(fila[2]),
                "stock": fila[3],
                "categoria_id": fila[4]
            }
        )

    cursor.close()
    return jsonify(productos)
#get  producto/categorias-------------------------------
'''
@app.route('/productos_categoria', methods=['GET'])
def productos_por_categoria():
    cursor = mysql.connection.cursor()
    sql = """SELECT p.id, p.nombre, p.precio, p.stock, c.nombre from producto p
             JOIN categoria c ON c.id = p.categoria_id"""
    cursor.execute(sql)
    datos = cursor.fetchall()

    productos = []
    for fila in datos:
        productos.append(
            {
                "id": fila[0],
                "nombre": fila[1],
                "precio": float(fila[2]),
                "stock": fila[3],
                "categoria_nombre": fila[4]
            }
        )

    cursor.close()
    return jsonify(productos)
'''
#GET /producto/categoría/<id_categoria>
@app.route('/productos/categoria/<int:id>', methods=['GET'])
def productos_por_categoria(id):
    cursor = mysql.connection.cursor()
    sql = """SELECT p.id, p.nombre, p.precio, p.stock, c.nombre from producto p
             JOIN categoria c ON c.id = p.categoria_id
             WHERE c.id = %s"""
    cursor.execute(sql, (id,))
    datos = cursor.fetchall()

    productos = []
    for fila in datos:
        productos.append(
            {
                "id": fila[0],
                "nombre": fila[1],
                "precio": float(fila[2]),
                "stock": fila[3],
                "categoria_nombre": fila[4]
            }
        )

    cursor.close()
    return jsonify(productos)
# endpoint get producto mas caro
@app.route('/productos/mas-caro', methods=['GET'])
def producto_mas_caro():
    cursor = mysql.connection.cursor()
    sql = """SELECT id, nombre, precio, stock FROM producto ORDER BY precio DESC LIMIT 1"""
    cursor.execute(sql)
    fila = cursor.fetchone()

    if fila:
        producto = {
            "id": fila[0],
            "nombre": fila[1],
            "precio": float(fila[2]),
            "stock": fila[3]
        }
    else:
        producto = None

    cursor.close()
    return jsonify(producto)
# endpoint get producto menor stock
@app.route('/productos/menor-stock', methods=['GET'])
def producto_menor_stock():
    cursor = mysql.connection.cursor()
    sql = """SELECT id, nombre, precio, stock, categoria_id 
             FROM producto 
             ORDER BY stock ASC LIMIT 1"""
    cursor.execute(sql)
    dato = cursor.fetchone()

    cursor.close()

    if dato:
        return jsonify({
            "id": dato[0],
            "nombre": dato[1],
            "precio": float(dato[2]),
            "stock": dato[3],
            "categoria_id": dato[4]
        })
    else:
        return jsonify({"mensaje": "No hay productos"})
#edpoint get categorias con cantidad de productos
@app.route('/categorias/cantidad-productos', methods=['GET'])
def categorias_con_cantidad_productos():
    cursor = mysql.connection.cursor()
    sql = """SELECT c.id, c.nombre, COUNT(p.id) AS cantidad_productos
             FROM categoria c
             LEFT JOIN producto p ON p.categoria_id = c.id
             GROUP BY c.id, c.nombre"""
    cursor.execute(sql)
    datos = cursor.fetchall()

    categorias = []
    for fila in datos:
        categorias.append(
            {
                "id": fila[0],
                "nombre": fila[1],
                "cantidad_productos": fila[2]
            }
        )

    cursor.close()
    return jsonify(categorias)



if __name__ == '__main__':
    app.run(debug=True)