# app/routes/carrito_fun.py

from flask import Blueprint, session, redirect, url_for, request, render_template, flash,jsonify, make_response
from bson.objectid import ObjectId
from app.models.carrito_data import CarritoItem
from datetime import datetime
from app import mongo
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import io


carrito_bp = Blueprint('carrito_bp', __name__, url_prefix='/carrito')


@carrito_bp.route('/')
def ver_carrito():
    usuario_id = session.get('usuario_id')
    tipo_usuario = session.get('tipo_usuario')
    carrito = list(mongo.db.carrito.find({"usuario_id": usuario_id}))

    total = 0
    for item in carrito:
        precio = item.get('precio', 0)
        cantidad = item.get('cantidad', 1)
        descuento = item.get('descuento', 0)

        try:
            precio = float(precio)
            cantidad = int(cantidad)
            descuento = float(descuento or 0)
        except ValueError:
            continue  # saltar productos con datos inválidos

        subtotal = ((precio * cantidad) - descuento)
        total += subtotal
        
    if tipo_usuario == "vendedor":
        return render_template('carrito/carrito_vendedor.html', carrito=carrito, total=round(total, 2))
    elif tipo_usuario == "administrador":
        return render_template('carrito/carrito.html', carrito=carrito, total=round(total, 2))
    else:
        return('#')



@carrito_bp.route('/confirmar_compra', methods=['POST'])
def confirmar_compra():
    usuario_id = session.get('usuario_id')
    tipo_usuario = session.get('tipo_usuario')
    carrito = list(mongo.db.carrito.find({"usuario_id": usuario_id}))

    nombre_comprador = request.form.get('nombre_comprador')
    apellido_comprador = request.form.get('apellido_comprador')
    telefono_comprador = request.form.get('telefono_comprador')
    direccion_comprador = request.form.get('direccion_comprador')
    punto_guia = request.form.get('punto_guia')

    if carrito:
        compra = {
            "usuario_id": usuario_id,
            "productos": carrito,
            "fecha": datetime.now(),
            "nombre_comprador": nombre_comprador,
            "apellido_comprador": apellido_comprador,
            "telefono_comprador": telefono_comprador,
            "direccion_comprador": direccion_comprador,
            "punto_guia": punto_guia
        }

        inserted = mongo.db.compras.insert_one(compra)

        # Si es vendedor, crea pedido para bodega
        if tipo_usuario == "vendedor":
            # ✅ Buscar al vendedor en la colección 'usuarios'
            vendedor = mongo.db.usuarios.find_one({
                "numero_documento": usuario_id,
                "tipo_usuario": "vendedor"
            })

            if not vendedor:
                flash("Error: No se encontró al vendedor en la base de datos", "danger")
                return redirect(url_for('carrito_bp.ver_carrito'))

            pedido_bodega = {
                "usuario_id": usuario_id,
                "nombre_vendedor": vendedor.get("nombre"),
                "apellido_vendedor": vendedor.get("apellido"),
                "correo_vendedor": vendedor.get("correo"),
                "tipo_vendedor": vendedor.get("tipo_vendedor"),
                "productos": carrito,
                "fecha": datetime.now(),
                "estado": "pendiente",
                "nombre_comprador": nombre_comprador,
                "apellido_comprador": apellido_comprador,
                "telefono_comprador": telefono_comprador,
                "direccion_comprador": direccion_comprador,
                "punto_guia": punto_guia
            }

            mongo.db.pedidos_bodega.insert_one(pedido_bodega)

        mongo.db.carrito.delete_many({"usuario_id": usuario_id})
        flash("Compra realizada con éxito")

        if tipo_usuario == "administrador":
            return redirect(url_for('carrito_bp.ver_recibo', compra_id=str(inserted.inserted_id)))
        else:
            return redirect(url_for('carrito_bp.ver_carrito'))

    else:
        flash("Carrito vacío")
        return redirect(url_for('carrito_bp.ver_carrito'))




@carrito_bp.route('/eliminar/<id>', methods=['POST'])
def eliminar_item(id):
    mongo.db.carrito.delete_one({"_id": ObjectId(id)})
    flash("Producto eliminado del carrito")
    return redirect(url_for('carrito_bp.ver_carrito'))


@carrito_bp.route('/agregar_modal', methods=['POST'])
def agregar_desde_modal():
    usuario_id = session.get('usuario_id')
    if not usuario_id:
        return jsonify({'success': False, 'message': 'No hay usuario en sesión'}), 401

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'Datos inválidos'}), 400

    nombre = data.get('nombre')
    precio = data.get('precio')
    cantidad = data.get('cantidad')
    descuento = data.get('descuento')
    observacion = data.get('observacion')
    imagen = data.get('imagen')

    if not nombre or not precio or not cantidad:
        return jsonify({'success': False, 'message': 'Faltan datos'}), 400

    item = {
        "usuario_id": usuario_id,
        "nombre": nombre,
        "precio": precio,
        "cantidad": cantidad,
        "descuento": descuento,
        "observacion": observacion,
        "imagen": imagen,
        "fecha_agregado": datetime.now()
    }

    mongo.db.carrito.insert_one(item)
    return jsonify({'success': True})




#----- funciones del recibo -----

@carrito_bp.route('/recibo/<compra_id>')
def ver_recibo(compra_id):
    compra = mongo.db.compras.find_one({"_id": ObjectId(compra_id)})
    if not compra:
        flash("Compra no encontrada")
        return redirect(url_for('carrito_bp.ver_carrito'))

    vendedor = mongo.db.usuarios.find_one({'numero_documento': compra['usuario_id']})
    nombre_vendedor = vendedor.get('nombre', '') if vendedor else ''
    apellido_vendedor = vendedor.get('apellido', '') if vendedor else ''

    # Calcular el total en Python
    total = 0
    for item in compra.get("productos", []):
        try:
            cantidad = int(item.get("cantidad", 1))
            precio = float(item.get("precio", 0))
            descuento = float(item.get("descuento", 0) or 0)
            importe = cantidad * precio - descuento
            total += importe
        except (ValueError, TypeError):
            continue

    return render_template('carrito/recibo.html', compra=compra,
                           nombre_vendedor=nombre_vendedor,
                           apellido_vendedor=apellido_vendedor,
                           total=total)


@carrito_bp.route('/recibo_pdf/<compra_id>')
def recibo_pdf(compra_id):
    compra = mongo.db.compras.find_one({"_id": ObjectId(compra_id)})
    if not compra:
        flash("Compra no encontrada")
        return redirect(url_for('carrito_bp.ver_carrito'))

    # Buscar el vendedor usando el usuario_id
    vendedor = mongo.db.usuarios.find_one({'numero_documento': compra['usuario_id']})
    nombre_vendedor = vendedor.get('nombre', '') if vendedor else ''
    apellido_vendedor = vendedor.get('apellido', '') if vendedor else ''

    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    def dibujar_encabezado(y_pos):
        p.setFont("Helvetica-Bold", 14)
        p.drawCentredString(width / 2, y_pos, "NOTA DE REMISIÓN")
        p.setFont("Helvetica", 10)
        y = y_pos - 30
        p.drawString(40, y, f"Sr. (es): {compra.get('nombre_comprador', '')} {compra.get('apellido_comprador', '')}")
        p.drawString(350, y, f"Día: {compra['fecha'].day}")
        y -= 15
        p.drawString(350, y, f"Mes: {compra['fecha'].month}")
        y -= 15
        p.drawString(350, y, f"Año: {compra['fecha'].year}")
        y -= 15
        p.drawString(40, y, f"Dirección: {compra.get('direccion_comprador', '')}")
        y -= 15
        p.drawString(300, y, f"Vendedor: {nombre_vendedor} {apellido_vendedor}")
        y -= 30
        p.setFont("Helvetica-Bold", 10)
        p.drawString(40, y, "CANTIDAD")
        p.drawString(110, y, "ARTÍCULO")
        p.drawString(170, y, "DESCUENTO")
        p.drawString(320, y, "PRECIO")
        p.drawString(400, y, "IMPORTE")
        y -= 15
        p.line(40, y, 550, y)
        return y - 15

    y = dibujar_encabezado(height - 50)

    total = 0
    p.setFont("Helvetica", 10)

    for item in compra.get("productos", []):
        try:
            cantidad = int(item.get("cantidad", 1))
            nombre = item.get("nombre", "")
            precio = float(item.get("precio", 0))
            descuento = float(item.get("descuento", 0) or 0)
            importe = cantidad * precio - descuento
            total += importe

            p.drawString(40, y, str(cantidad))
            p.drawString(110, y, nombre)
            p.drawString(170, y, f"${descuento:.2f}")
            p.drawString(320, y, f"${precio:.2f}")
            p.drawString(400, y, f"${importe:.2f}")
            y -= 15

            if y < 100:
                p.showPage()
                y = dibujar_encabezado(height - 50)
                p.setFont("Helvetica", 10)

        except (ValueError, TypeError):
            continue

    p.line(40, y, 550, y)
    y -= 15
    p.setFont("Helvetica-Bold", 10)
    p.drawString(320, y, "TOTAL:")
    p.drawString(400, y, f"${total:.2f}")

    p.showPage()
    p.save()

    response = make_response(buffer.getvalue())
    buffer.close()
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'attachment; filename=recibo.pdf'
    return response



