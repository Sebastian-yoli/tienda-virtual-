from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from bson.objectid import ObjectId
from app.models.compradores_data import compradores
from app import mongo, mail
from werkzeug.security import generate_password_hash
from flask_mail import Message

compradores_bp = Blueprint('compradores_bp', __name__, url_prefix='/compradores')

@compradores_bp.route('/')
def lista_compradores():
    compradores_lista = list(mongo.db.usuarios.find({'tipo_usuario': 'comprador'}))
    return render_template('compradores/lista_compradores.html', compradores=compradores_lista)

@compradores_bp.route('/agregar', methods=['POST'])
def agregar_compradores():
    nombre = request.form.get('nombre')
    apellido = request.form.get('apellido')
    telefono = request.form.get('telefono')
    contraseña = request.form.get('contraseña')
    numero_documento = request.form.get('numero_documento')

    if not all([nombre, apellido, telefono, numero_documento, contraseña]):
        flash('Todos los campos son obligatorios.', 'warning')
        return redirect(url_for('compradores_bp.lista_compradores'))

    try:
        numero_documento = int(numero_documento)
    except ValueError:
        flash('El número de documento debe ser un número válido.', 'danger')
        return redirect(url_for('compradores_bp.lista_compradores'))

    if mongo.db.usuarios.find_one({'numero_documento': numero_documento}):
        flash('Ya existe un usuario con ese número de documento.', 'danger')
        return redirect(url_for('compradores_bp.lista_compradores'))

    nuevo_comprador = compradores(
        nombre=nombre,
        apellido=apellido,
        telefono=telefono,
        numero_documento=numero_documento,
        contraseña=contraseña,
        tipo_usuario='comprador'
    )

    try:
        mongo.db.usuarios.insert_one(nuevo_comprador.to_dict())
        flash('Comprador agregado correctamente.', 'success')
    except Exception as e:
        flash(f'Ocurrió un error al agregar el comprador: {e}', 'danger')

    return redirect(url_for('compradores_bp.lista_compradores'))

@compradores_bp.route('/editar/<comprador_id>', methods=['POST'])
def editar_compradores(comprador_id):
    comprador = mongo.db.usuarios.find_one({'_id': ObjectId(comprador_id)})

    if not comprador:
        flash('Comprador no encontrado.', 'danger')
        return redirect(url_for('compradores_bp.lista_compradores'))

    nombre = request.form.get('nombre')
    apellido = request.form.get('apellido')
    telefono = request.form.get('telefono')
    contraseña = request.form.get('contraseña')
    numero_documento = request.form.get('numero_documento')

    if not all([nombre, apellido, telefono, numero_documento, contraseña]):
        flash('Todos los campos son obligatorios.', 'warning')
        return redirect(url_for('compradores_bp.lista_compradores'))

    try:
        numero_documento = int(numero_documento)
    except ValueError:
        flash('El número de documento debe ser numérico.', 'danger')
        return redirect(url_for('compradores_bp.lista_compradores'))

    try:
        mongo.db.usuarios.update_one(
            {'_id': ObjectId(comprador_id)},
            {'$set': {
                'nombre': nombre,
                'apellido': apellido,
                'telefono': telefono,
                'numero_documento': numero_documento,
                'contraseña': contraseña
            }}
        )
        flash('Comprador actualizado correctamente.', 'success')
    except Exception as e:
        flash(f'Ocurrió un error al actualizar el comprador: {e}', 'danger')

    return redirect(url_for('compradores_bp.lista_compradores'))

@compradores_bp.route('/eliminar/<comprador_id>', methods=['POST'])
def eliminar_comprador(comprador_id):
    try:
        mongo.db.usuarios.delete_one({'_id': ObjectId(comprador_id)})
        return jsonify({"success": True, "message": "Comprador eliminado correctamente."}), 200
    except Exception as e:
        return jsonify({"success": False, "message": f'Ocurrió un error al eliminar el comprador: {e}'}), 500

@compradores_bp.route('/cambiar_estado/<comprador_id>', methods=['POST'])
def cambiar_estado(comprador_id):
    comprador = mongo.db.usuarios.find_one({'_id': ObjectId(comprador_id)})

    if not comprador:
        flash("Comprador no encontrado", "danger")
        return redirect(url_for('compradores_bp.lista_compradores'))

    nuevo_estado = 'inactivo' if comprador.get('estado') == 'activo' else 'activo'

    mongo.db.usuarios.update_one(
        {'_id': ObjectId(comprador_id)},
        {'$set': {'estado': nuevo_estado}}
    )

    flash(f"Estado del comprador cambiado a {nuevo_estado}", "success")
    return redirect(url_for('compradores_bp.lista_compradores'))



