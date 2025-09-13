from flask import Blueprint, render_template, request, redirect, url_for, flash,jsonify,session
from bson.objectid import ObjectId
from app.models.bodeguero_data import bodegueros
from app import mongo, mail  # Asegúrate de importar 'mail' desde donde lo configures
from datetime import datetime


bodegueros_bp = Blueprint('bodegueros_bp', __name__, url_prefix='/bodeguero')

@bodegueros_bp.route('/')
def lista_bodeguero():
    tipo_filtro = request.args.get('tipo_bodeguero', '')
    termino_busqueda = request.args.get('busqueda', '')

    query = {'tipo_usuario': 'bodeguero'}

    if tipo_filtro:
        query['tipo_bodeguero'] = tipo_filtro

    if termino_busqueda:
        try:
            numero = int(termino_busqueda)
        except ValueError:
            numero = None

        condiciones = [
            {'nombre': {'$regex': termino_busqueda, '$options': 'i'}}
        ]

        if numero is not None:
            condiciones.append({'numero_documento': numero})

        query['$or'] = condiciones


    bodegueros_lista = list(mongo.db.usuarios.find(query))

    # Lista única de tipos de vendedor (por si quieres mostrar dinámicamente en el select)
    tipos_disponibles = ['tecnologia', 'bisuteria', 'relogeria']

    return render_template(
        'bodeguero/bodeguero.html',
        bodegueros=bodegueros_lista,
        tipo_actual=tipo_filtro,
        busqueda_actual=termino_busqueda,
        tipos_bodeguero=tipos_disponibles
    )
@bodegueros_bp.route('/agregar', methods=['POST'])
def agregar_bodeguero():
    if request.method == 'POST':
        nombre = request.form.get('nombre')
        apellido = request.form.get('apellido')
        telefono = request.form.get('telefono')
        contraseña = request.form.get('contraseña')
        numero_documento = request.form.get('numero_documento')
        tipo_bodeguero = request.form.get('tipo_bodeguero')
          # texto plano

        tipo_bodeguero_valido = ['bisuteria', 'relogeria', 'tecnologia','ventiladores']
        if tipo_bodeguero not in tipo_bodeguero_valido:
            flash('Tipo de bodeguero inválido.', 'danger')
            return redirect(url_for('bodegueros_bp.lista_bodeguero'))

        if not all([nombre, apellido, telefono, numero_documento, tipo_bodeguero, contraseña]):
            flash('Todos los campos son obligatorios.', 'warning')
            return redirect(url_for('bodegueros_bp.lista_bodeguero'))

        try:
            numero_documento = int(numero_documento)
        except ValueError:
            flash('El número de documento debe ser un número válido.', 'danger')
            return redirect(url_for('bodegueros_bp.lista_bodeguero'))

        # Aquí puedes validar duplicado por documento en lugar de correo
        if mongo.db.usuarios.find_one({'numero_documento': numero_documento}):
            flash('Ya existe un usuario con ese número de documento.', 'danger')
            return redirect(url_for('bodegueros_bp.lista_bodeguero'))

        nuevo_bodeguero = bodegueros(
            nombre=nombre,
            apellido=apellido,
            telefono=telefono,
            numero_documento=numero_documento,
            contraseña=contraseña,
            tipo_bodeguero=tipo_bodeguero,
            tipo_usuario='bodeguero'
        )

        try:
            mongo.db.usuarios.insert_one(nuevo_bodeguero.to_dict())
            flash('Bodeguero agregado correctamente.', 'success')
        except Exception as e:
            flash(f'Ocurrió un error al agregar el bodeguero: {e}', 'danger')

        return redirect(url_for('bodegueros_bp.lista_bodeguero'))

@bodegueros_bp.route('/editar/<bodeguero_id>', methods=['POST'])
def editar_bodeguero(bodeguero_id):
    bodeguero = mongo.db.usuarios.find_one({'_id': ObjectId(bodeguero_id)})

    if not bodeguero:
        flash('Bodeguero no encontrado.', 'danger')
        return redirect(url_for('bodegueros_bp.lista_bodeguero'))

    nombre = request.form.get('nombre')
    apellido = request.form.get('apellido')
    telefono = request.form.get('telefono')
    contraseña = request.form.get('contraseña')
    numero_documento = request.form.get('numero_documento')
    tipo_bodeguero = request.form.get('tipo_bodeguero')
  

    tipo_bodeguero_valido = ['bisuteria', 'relogeria', 'tecnologia','ventiladores']
    if tipo_bodeguero not in tipo_bodeguero_valido:
        flash('Tipo de bodeguero inválido.', 'danger')
        return redirect(url_for('bodegueros_bp.lista_bodeguero'))

    if not all([nombre, apellido, telefono, numero_documento, tipo_bodeguero, contraseña]):
        flash('Todos los campos son obligatorios.', 'warning')
        return redirect(url_for('bodegueros_bp.lista_bodeguero'))

    try:
        numero_documento = int(numero_documento)
    except ValueError:
        flash('El número de documento debe ser numérico.', 'danger')
        return redirect(url_for('bodegueros_bp.lista_bodeguero'))

    try:
        mongo.db.usuarios.update_one(
            {'_id': ObjectId(bodeguero_id)},
            {'$set': {
                'nombre': nombre,
                'apellido': apellido,
                'telefono': telefono,
                'numero_documento': numero_documento,
                'tipo_bodeguero': tipo_bodeguero,
                'contraseña': contraseña
            }}
        )
        flash('Bodeguero actualizado correctamente.', 'success')
    except Exception as e:
        flash(f'Ocurrió un error al actualizar el bodeguero: {e}', 'danger')

    return redirect(url_for('bodegueros_bp.lista_bodeguero'))


@bodegueros_bp.route('/eliminar/<bodeguero_id>', methods=['POST'])
def eliminar_bodeguero(bodeguero_id):
    try:
        # Eliminar el bodeguero de la base de datos
        mongo.db.usuarios.delete_one({'_id': ObjectId(bodeguero_id)})
        return jsonify({"success": True, "message": "bodeguero eliminado correctamente."}), 200
    except Exception as e:
        return jsonify({"success": False, "message": f'Ocurrió un error al eliminar el bodeguero: {e}'}), 500




@bodegueros_bp.route('/pedidos_bodega/<pedido_id>')
def detalle_pedido(pedido_id):
    try:
        pedido = mongo.db.pedidos_bodega.find_one({'_id': ObjectId(pedido_id)})
    except:
        pedido = None
    return render_template('detalles_pedidos/pedidos_bodega.html', pedido=pedido)


@bodegueros_bp.route('/pedido_listo/<pedido_id>', methods=['POST'])
def pedido_listo(pedido_id):
    if 'usuario_id' not in session or session.get('tipo_usuario') != 'bodeguero':
        flash("Acceso no autorizado", "danger")
        return redirect(url_for('auth.login'))

    try:
        # Buscar el pedido original
        pedido = mongo.db.pedidos_bodega.find_one({'_id': ObjectId(pedido_id)})

        if not pedido:
            flash("Pedido no encontrado.", "warning")
            return redirect(url_for('main.inicio_bodega'))

        # Cambiar estado
        mongo.db.pedidos_bodega.update_one(
            {'_id': ObjectId(pedido_id)},
            {'$set': {'estado': 'listo para enviar'}}
        )

        # Guardar en historial
        historial = {
            'pedido_id': pedido['_id'],
            'nombre_comprador': pedido.get('nombre_comprador'),
            'productos': pedido.get('productos'),
            'fecha': pedido.get('fecha'),
            'estado': 'listo para enviar',
            'bodeguero_id': session['usuario_id'],  # ID del bodeguero que lo procesó
            'timestamp': datetime.utcnow()
        }
        mongo.db.historial_bodegueros.insert_one(historial)

        flash('El pedido fue marcado como "listo para enviar" y agregado al historial.', 'success')
    except Exception as e:
        print(e)
        flash('Error al actualizar el pedido.', 'danger')
    
    return redirect(url_for('main.inicio_bodega'))


@bodegueros_bp.route('/historial_bodeguero')
def historial_bodeguero():
    if 'usuario_id' not in session:
        return redirect(url_for('auth.login'))

    tipo_usuario = session.get('tipo_usuario')
    historial = []

    if tipo_usuario == 'bodeguero':
        bodeguero_id = session['usuario_id']  # Este ya es un int
        historial = list(mongo.db.historial_bodegueros.find({
            'bodeguero_id': bodeguero_id
        }).sort('timestamp', -1))

        # Renderiza la vista del bodeguero
        return render_template('detalles_pedidos/historial_bodega.html', historial=historial, tipo_usuario=tipo_usuario)

    elif tipo_usuario == 'administrador':
        bodeguero_id = request.args.get('id')
        if not bodeguero_id:
            flash("No se ha proporcionado el ID del bodeguero.", "danger")
            return redirect(url_for('bodegueros_bp.prevista_bodega'))

        try:
            bodeguero_id = int(bodeguero_id)  # Convertirlo a int, porque en el historial es un número
        except ValueError:
            flash("ID de bodeguero no válido.", "danger")
            return redirect(url_for('bodegueros_bp.lista_bodeguero'))

        historial = list(mongo.db.historial_bodegueros.find({
            'bodeguero_id': bodeguero_id
        }).sort('timestamp', -1))

        # Renderiza la vista del administrador
        return render_template('bodeguero/prevista_bodega.html', historial=historial)

    else:
        return redirect(url_for('auth.login'))


@bodegueros_bp.route('/cambiar_estado/<bodeguero_id>', methods=['POST'])
def cambiar_estado(bodeguero_id):
    bodeguero = mongo.db.usuarios.find_one({'_id': ObjectId(bodeguero_id)})

    if not bodeguero:
        flash("Bodeguero no encontrado", "danger")
        return redirect(url_for('bodegueros_bp.lista_bodeguero'))

    nuevo_estado = 'inactivo' if bodeguero.get('estado') == 'activo' else 'activo'

    mongo.db.usuarios.update_one(
        {'_id': ObjectId(bodeguero_id)},
        {'$set': {'estado': nuevo_estado}}
    )

    flash(f"Estado del bodeguero cambiado a {nuevo_estado}", "success")
    return redirect(url_for('bodegueros_bp.lista_bodeguero'))
