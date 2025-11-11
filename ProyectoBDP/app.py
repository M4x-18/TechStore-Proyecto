
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mysqldb import MySQL
import MySQLdb.cursors
from werkzeug.security import generate_password_hash, check_password_hash
app = Flask(__name__)
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'Maxi'
app.config['MYSQL_PASSWORD'] = 'mikecrack2021'
app.config['MYSQL_DB'] = 'tech_store'
app.config['SECRET_KEY'] = 'una_clave_secreta_fuerte'
mysql = MySQL(app)
# --------------------------------------------------------
PRODUCTOS_MOCK = {
    'Notebooks': [
        {'nombre': 'Notebook Gaming VICTUS 15-fa2010la', 'marca': 'HP', 'precio': '2.900.000'},
    ]
}

@app.route('/')
def index():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('SELECT * FROM productos')
    productos = cursor.fetchall()
    cursor.close()
    productos_agrupados = {}
    for p in productos:
        tipo = p['tipo']
        if tipo not in productos_agrupados:
            productos_agrupados[tipo] = []
        productos_agrupados[tipo].append(p)
        try:
            precio_str = str(p['precio']).strip() 
            precio_limpio = precio_str.replace('$', '')
            precio_limpio = precio_limpio.replace('.', '')
            p['precio'] = float(precio_limpio)
            
        except Exception as e:
            # Si la conversión falla por datos corruptos o vacíos, asigna 0.0
            print(f"Error de conversión para el producto ID {p.get('id', 'N/A')}. Valor: {p.get('precio', 'N/A')}. Error: {e}")
            p['precio'] = 0.0
    return render_template('index.html', 
        productos_agrupados=productos_agrupados)

@app.route('/login', methods=['GET', 'POST'])
def login():
    msg = ''
    if request.method == 'POST' and 'email' in request.form and 'password' in request.form:
        email = request.form['email']
        password = request.form['password']

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT id, password_hash, rol FROM usuarios WHERE email = %s', (email,))
        usuario = cursor.fetchone()
        cursor.close()

        if usuario and check_password_hash(usuario['password_hash'], password):
            session['loggedin'] = True
            session['id'] = usuario['id']
            session['email'] = email
            session['rol'] = usuario['rol']
            msg = '¡Sesión iniciada con éxito!'
            return redirect(url_for('index'))
        elif usuario:
            msg = 'Contraseña incorrecta. Inténtalo de nuevo.'
        else:
            msg = 'Usuario no encontrado.'
    
    return render_template('login.html', msg=msg)

@app.route('/logout')
def logout():
    session.pop('loggedin', None)
    session.pop('id', None)
    session.pop('email', None)
    session.pop('rol', None)
    return redirect(url_for('index'))

@app.route('/agregar_a_carrito', methods=['POST'])
def agregar_a_carrito():
    if 'loggedin' not in session:
        return redirect(url_for('login')) 
    id_producto = request.form['id_producto']
    cantidad = 1 

    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('UPDATE carrito SET cantidad = cantidad + %s WHERE usuario_id = %s AND id_producto = %s',
                   (cantidad, session['id'], id_producto))
    
    if cursor.rowcount == 0:
        cursor.execute('INSERT INTO carrito (usuario_id, id_producto, cantidad) VALUES (%s, %s, %s)', 
                   (session['id'], id_producto, 1))
        
    mysql.connection.commit()
    cursor.close()
    flash('Producto añadido al carrito!', 'success')
    return redirect(url_for('index'))

@app.route('/ver_carrito')
def ver_carrito():
    # 🌟 Protección de la ruta 🌟
    if 'loggedin' not in session:
        flash('Debes iniciar sesión para ver tu carrito.', 'warning')
        return redirect(url_for('login'))

    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("""
        SELECT 
            c.id_producto, p.nombre, p.marca, p.precio, c.cantidad,
            (REPLACE(REPLACE(p.precio, '.', ''), '$', '') * c.cantidad) AS subtotal
        FROM carrito c
        JOIN productos p ON c.id_producto = p.id_producto 
        WHERE c.usuario_id = %s
    """, (session['id'],))
    
    items_carrito = cursor.fetchall()
    cursor.close()
    total = sum(float(item['subtotal']) for item in items_carrito)

    return render_template('carrito.html', items_carrito=items_carrito, total=total)

@app.route('/eliminar_del_carrito/<int:id_producto>')
def eliminar_del_carrito(id_producto):
    # 1. Proteger la ruta si no hay sesión
    if 'loggedin' not in session:
        return redirect(url_for('login')) 
    cursor = mysql.connection.cursor()
    cursor.execute('DELETE FROM carrito WHERE usuario_id = %s AND id_producto = %s', 
                   (session['id'], id_producto))
    
    mysql.connection.commit()
    cursor.close()

    flash('Producto eliminado del carrito.', 'success')
    
    # 3. Redirigir de nuevo a la vista del carrito
    return redirect(url_for('ver_carrito'))
@app.route('/contacto')
def contacto_vendedores():
    vendedores = [
        {'nombre': 'Mariana Lopez', 'email': 'MarianaLopez@gmail.com', 'rol': 'Especialista en Ventas'},
        {'nombre': 'Lucas Rodriguez', 'email': 'RodriguezLucas@gmail.com', 'rol': 'Soporte Técnico'},
        {'nombre': 'Juan Perez', 'email': 'CarlosJuanPerez@gmail.com', 'rol': 'Asesor Comercial'}
    ]
    
    es_vendedor = session.get('rol') == 'vendedor' if 'loggedin' in session else False
    
    return render_template('contacto.html', vendedores=vendedores, es_vendedor=es_vendedor)

@app.route('/registro', methods=['GET', 'POST'])
def registro():
    msg = ''
    if request.method == 'POST' and 'email' in request.form and 'password' in request.form:
        email = request.form['email']
        password = request.form['password']
        password_hash = generate_password_hash(password) 

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM usuarios WHERE email = %s', (email,))
        usuario_existente = cursor.fetchone()

        if usuario_existente:
            msg = '¡Ese correo electrónico ya está registrado!'
        elif not email or not password:
            msg = 'Por favor, rellena todos los campos.'
        else:
            cursor.execute('INSERT INTO usuarios (email, password_hash, rol) VALUES (%s, %s, %s)', 
                           (email, password_hash, 'cliente'))
            mysql.connection.commit()
            msg = 'Registro exitoso! Ya puedes iniciar sesión.'
            return redirect(url_for('login'))
        
    return render_template('registro.html', msg=msg)

@app.route('/procesar_compra', methods=['POST'])
def procesar_compra():
    if 'loggedin' not in session:
        return redirect(url_for('login'))

    user_id = session['id']
    msg = ''
    
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute("""
            SELECT 
                c.producto_id, p.stock, c.cantidad
            FROM carrito c
            JOIN productos p ON c.producto_id = p.id
            WHERE c.usuario_id = %s
        """, (user_id,))
        items_a_comprar = cursor.fetchall()
        
        if not items_a_comprar:
            msg = 'El carrito está vacío.'
            return render_template('pago_resultado.html', msg=msg)
        for item in items_a_comprar:
            nuevo_stock = item['stock'] - item['cantidad']
            
            if nuevo_stock < 0:
                msg = f"Error: No hay suficiente stock de {item['producto_id']}. Quedan {item['stock']}."
                raise Exception("Stock insuficiente")
            cursor.execute('UPDATE productos SET stock = %s WHERE id = %s',
                           (nuevo_stock, item['producto_id']))
        cursor.execute('DELETE FROM carrito WHERE usuario_id = %s', (user_id,))
        mysql.connection.commit()
        msg = '¡Pago procesado y compra realizada con éxito! Stock actualizado.'
        
    except Exception as e:
        mysql.connection.rollback()
        msg = f'Error en el procesamiento de la compra: {e}. La transacción ha sido revertida.'
        
    finally:
        cursor.close()

    return render_template('pago_resultado.html', msg=msg)

@app.route('/perfil')
def perfil():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('SELECT email, nombre, foto_perfil, rol FROM usuarios WHERE id = %s', (session['id'],))
    usuario = cursor.fetchone()
    cursor.close()
    msg = request.args.get('msg', '') 

    return render_template('perfil.html', usuario=usuario, msg=msg)
@app.route('/actualizar_perfil', methods=['POST'])
def actualizar_perfil():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    
    user_id = session['id']
    nuevo_nombre = request.form.get('nombre')
    nueva_contrasena = request.form.get('password')
    nueva_foto_url = request.form.get('foto_url')

    updates = []
    params = []

    if nuevo_nombre:
        updates.append('nombre = %s')
        params.append(nuevo_nombre)
    
    if nueva_foto_url:
        updates.append('foto_perfil = %s')
        params.append(nueva_foto_url)
        
    if nueva_contrasena:
        password_hash = generate_password_hash(nueva_contrasena)
        updates.append('password_hash = %s')
        params.append(password_hash)

    if updates:
        query = "UPDATE usuarios SET " + ", ".join(updates) + " WHERE id = %s"
        params.append(user_id)
        
        cursor = mysql.connection.cursor()
        cursor.execute(query, tuple(params))
        mysql.connection.commit()
        cursor.close()
        msg = 'Perfil actualizado con éxito!'
    else:
        msg = 'No se proporcionaron datos para actualizar.'
    return redirect(url_for('perfil', msg=msg))
@app.context_processor
def inject_user_data():
    usuario_datos = {}
    if 'loggedin' in session:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT nombre, foto_perfil, rol FROM usuarios WHERE id = %s', (session['id'],))
        usuario_datos = cursor.fetchone() or {}
        cursor.close()
    return dict(session=session, usuario_datos=usuario_datos)
if __name__ == '__main__':
    app.run(debug=True)