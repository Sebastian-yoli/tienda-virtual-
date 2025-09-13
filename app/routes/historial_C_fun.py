# app/routes/compra_fun.py

from flask import Blueprint, render_template, session, redirect, url_for, flash, request
from app import mongo
from bson.objectid import ObjectId
from datetime import datetime

compras_bp = Blueprint('compras_bp', __name__, url_prefix='/historial_compras')


# historial de administrador
@compras_bp.route('/', methods=['GET'])
def historial():
    usuario_id = session.get('usuario_id')
    tipo_usuario = session.get('tipo_usuario')

    if not usuario_id:
        flash("Debes iniciar sesión para ver el historial de compras.")
        return redirect(url_for('auth.login'))

    # Fechas del filtro
    fecha_inicio_str = request.args.get('fecha_inicio')
    fecha_fin_str = request.args.get('fecha_fin')

    fecha_inicio = datetime.strptime(fecha_inicio_str, '%Y-%m-%d') if fecha_inicio_str else None
    fecha_fin = datetime.strptime(fecha_fin_str, '%Y-%m-%d') if fecha_fin_str else None

    # Filtros por nombre
    vendedor_nombre_filtro = request.args.get('vendedor')
    comprador_nombre_filtro = request.args.get('comprador')

    # Filtro base
    query = {}
    if tipo_usuario != "administrador":
        query["usuario_id"] = usuario_id

    if fecha_inicio:
        query.setdefault("fecha", {})["$gte"] = fecha_inicio
    if fecha_fin:
        query.setdefault("fecha", {})["$lte"] = fecha_fin

    # Obtener compras
    compras = list(mongo.db.compras.find(query))

    # Obtener IDs únicos de vendedores en las compras
    ids_vendedores_en_compras = {compra['usuario_id'] for compra in compras}

    # Obtener los usuarios correspondientes a esos IDs
    usuarios_relacionados = list(mongo.db.usuarios.find({
        "numero_documento": {"$in": list(ids_vendedores_en_compras)}
    }))

    # Crear diccionario número_documento -> nombre completo
    usuarios_dict = {
        u['numero_documento']: f"{u['nombre']} {u['apellido']}"
        for u in usuarios_relacionados if 'numero_documento' in u
    }

    # Asignar nombre del vendedor a cada compra
    for compra in compras:
        vendedor_id = compra.get('usuario_id')
        compra['vendedor_nombre'] = usuarios_dict.get(vendedor_id, "Vendedor desconocido")

    # Lista única de nombres de vendedores (basado en compras)
    vendedores_unicos = sorted(set(usuarios_dict.values()))

    # Obtener lista única de compradores
    compradores_unicos = sorted({
        f"{c.get('nombre_comprador', '')} {c.get('apellido_comprador', '')}"
        for c in compras if c.get('nombre_comprador')
    })

    # Filtro por nombre del vendedor
    if vendedor_nombre_filtro:
        compras = [
            c for c in compras
            if vendedor_nombre_filtro.lower() in c.get('vendedor_nombre', '').lower()
        ]

    # Filtro por nombre del comprador
    if comprador_nombre_filtro:
        compras = [
            c for c in compras
            if comprador_nombre_filtro.lower() in (
                f"{c.get('nombre_comprador', '')} {c.get('apellido_comprador', '')}".lower()
            )
        ]

    if tipo_usuario == "administrador":
        return render_template(
            'historial_compra/compra.html',
            compras=compras,
            usuarios=vendedores_unicos,
            compradores=compradores_unicos
        )
    elif tipo_usuario == "vendedor":
        return render_template('historial_compra/compras_vendedor.html', compras=compras, usuario_id=usuario_id)
    else:
        return render_template('#')
