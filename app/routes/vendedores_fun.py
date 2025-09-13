from flask import Blueprint, render_template, request, redirect, url_for, flash,jsonify
from bson.objectid import ObjectId
from app.models.vendedores_data import vendedores
from app import mongo, mail  # Asegúrate de importar 'mail' desde donde lo configures
from werkzeug.security import generate_password_hash
from flask_mail import Message

vendedores_bp = Blueprint('vendedores_bp', __name__, url_prefix='/vendedores')

@vendedores_bp.route('/')
def lista_vendedores():
    tipo_filtro = request.args.get('tipo_vendedor', '')
    termino_busqueda = request.args.get('busqueda', '')

    query = {'tipo_usuario': 'vendedor'}

    if tipo_filtro:
        query['tipo_vendedor'] = tipo_filtro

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


    vendedores_lista = list(mongo.db.usuarios.find(query))

    # Lista única de tipos de vendedor (por si quieres mostrar dinámicamente en el select)
    tipos_disponibles = ['tecnologia', 'bisuteria', 'relogeria']

    return render_template(
        'vendedores/vendedores.html',
        vendedores=vendedores_lista,
        tipo_actual=tipo_filtro,
        busqueda_actual=termino_busqueda,
        tipos_vendedor=tipos_disponibles
    )

@vendedores_bp.route('/agregar', methods=['POST'])
def agregar_vendedor():
    if request.method == 'POST':
        nombre = request.form.get('nombre')
        apellido = request.form.get('apellido')
        telefono = request.form.get('telefono')
        contraseña = request.form.get('contraseña')
        numero_documento = request.form.get('numero_documento')
        tipo_vendedor = request.form.get('tipo_vendedor')
        tipo_vendedor_valido = ['bisuteria','relogeria','tecnologia','ventiladores']
        if tipo_vendedor not in tipo_vendedor_valido:
            return "tipo de vendedor inválida", 400

        if not all([nombre, apellido, telefono, numero_documento,tipo_vendedor,contraseña]):
            flash('Todos los campos son obligatorios.', 'warning')
            return redirect(url_for('vendedores_bp.lista_vendedores'))

        # Asegurarse de que el numero_documento sea un entero
        try:
            numero_documento = int(numero_documento)  # Convertir a int
        except ValueError:
            flash('El número de documento debe ser un número válido.', 'danger')
            return redirect(url_for('vendedores_bp.lista_vendedores'))

        # Validar si el correo ya existe en la colección usuarios
        if mongo.db.usuarios.find_one({'numero_documento': numero_documento}):
            flash('Ya existe un usuario con ese número de documento.', 'danger')
            return redirect(url_for('vendedores_bp.lista_vendedores'))

        # Crear objeto vendedor, incluyendo el tipo_usuario 'vendedor'
        nuevo_vendedor = vendedores(
            nombre=nombre,
            apellido=apellido,
            telefono=telefono,
            numero_documento=numero_documento,  # Ahora es un entero
            contraseña=contraseña,
            tipo_vendedor=tipo_vendedor,
            tipo_usuario='vendedor'  # Aseguramos que sea vendedor
        )

        try:
            # Insertar en colección usuarios
            mongo.db.usuarios.insert_one(nuevo_vendedor.to_dict())
            flash('Vendedor agregado correctamente y correo enviado.', 'success')
        except Exception as e:
            flash(f'Ocurrió un error al agregar el vendedor o enviar el correo: {e}', 'danger')

        return redirect(url_for('vendedores_bp.lista_vendedores'))

@vendedores_bp.route('/editar/<vendedor_id>', methods=['POST'])
def editar_vendedor(vendedor_id):
    vendedor = mongo.db.usuarios.find_one({'_id': ObjectId(vendedor_id)})

    if not vendedor:
        flash('Vendedor no encontrado.', 'danger')
        return redirect(url_for('vendedores_bp.lista_vendedores'))
    
    
    nombre = request.form.get('nombre')
    apellido = request.form.get('apellido')
    telefono = request.form.get('telefono')
    contraseña = request.form.get('contraseña')
    tipo_vendedor = request.form.get('tipo_vendedor')
    tipo_vendedor_valido = ['bisuteria','relogeria','tecnologia','ventiladores']
    if tipo_vendedor not in tipo_vendedor_valido:
        return "tipo de vendedor inválida", 400
    numero_documento = request.form.get('numero_documento')
        
       

    if not all([nombre, apellido, telefono, numero_documento,tipo_vendedor,contraseña]):
        flash('Todos los campos son obligatorios.', 'warning')
        return redirect(url_for('vendedores_bp.lista_vendedores'))
        
    try:
        numero_documento = int(numero_documento)  # Convertir a int
    except Exception as e:
        flash('El número de documento debe ser numérico.', 'danger')
        return redirect(url_for('vendedores_bp.lista_vendedores'))
    
    try:
        mongo.db.usuarios.update_one(
            {'_id': ObjectId(vendedor_id)},
            {'$set': {
                'nombre': nombre,
                'apellido': apellido,
                'telefono': telefono,
                'numero_documento': numero_documento,
                'tipo_vendedor': tipo_vendedor,
                'contraseña': contraseña
            }}
        )
        flash('vendedor actualizado correctamente.', 'success')
    except Exception as e:
        flash(f'Ocurrió un error al actualizar el vendedor: {e}', 'danger')
    return redirect(url_for('vendedores_bp.lista_vendedores'))




@vendedores_bp.route('/eliminar/<vendedor_id>', methods=['POST'])
def eliminar_vendedor(vendedor_id):
    try:
        # Eliminar el vendedor de la base de datos
        mongo.db.usuarios.delete_one({'_id': ObjectId(vendedor_id)})
        return jsonify({"success": True, "message": "Vendedor eliminado correctamente."}), 200
    except Exception as e:
        return jsonify({"success": False, "message": f'Ocurrió un error al eliminar el vendedor: {e}'}), 500


@vendedores_bp.route('/cambiar_estado/<vendedor_id>', methods=['POST'])
def cambiar_estado(vendedor_id):
    vendedor = mongo.db.usuarios.find_one({'_id': ObjectId(vendedor_id)})

    if not vendedor:
        flash("Vendedor no encontrado", "danger")
        return redirect(url_for('vendedores_bp.lista_vendedores'))

    nuevo_estado = 'inactivo' if vendedor.get('estado') == 'activo' else 'activo'

    mongo.db.usuarios.update_one(
        {'_id': ObjectId(vendedor_id)},
        {'$set': {'estado': nuevo_estado}}
    )

    flash(f"Estado del vendedor cambiado a {nuevo_estado}", "success")
    return redirect(url_for('vendedores_bp.lista_vendedores'))

@vendedores_bp.route('/ver_ventas/<vendedor_id>', methods=['GET'])
def ver_ventas():
    vendedor_id = request.args.get('vendedor_id')

    if not vendedor_id:
        flash("ID de vendedor no proporcionado", "danger")
        return redirect(url_for('vendedores_bp.lista_vendedores'))

    # Buscar las ventas del vendedor
    ventas = list(mongo.db.compras.find({'usuario_id': ObjectId(vendedor_id)}))

    if not ventas:
        flash("No se encontraron ventas para este vendedor", "info")
        return redirect(url_for('vendedores_bp.lista_vendedores'))

    return render_template('vendedores/ver_ventas.html', ventas=ventas)