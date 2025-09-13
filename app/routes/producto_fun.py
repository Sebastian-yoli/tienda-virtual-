# app/routes/producto_fun.py

from flask import Blueprint, render_template, request, redirect, url_for,flash,make_response
from bson.objectid import ObjectId
from app.models.producto_data import productos
from app import mongo  # Importamos la instancia de mongo de __init__.py
import os,zipfile,tempfile,shutil
from werkzeug.utils import secure_filename
import pandas as pd
import pdfkit


UPLOAD_FOLDER = os.path.join('app', 'static', 'img')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)  # Crea carpeta si no existe

productos_bp = Blueprint('productos_bp', __name__, url_prefix='/productos')

@productos_bp.route('/')
def lista_productos():
    productos_lista = list(mongo.db.productos.find())
    return render_template('productos/producto_list.html', productos=productos_lista)

@productos_bp.route('/nuevo', methods=['GET', 'POST'])
def nuevo_producto():
    if request.method == 'POST':
        nombre = request.form['nombre']
        descripcion = request.form['descripcion']
        precio = float(request.form['precio'])
        referencia = request.form['referencia']
        categoria = request.form['categoria']
        categorias_validas = ['tecnologia', 'bisuteria', 'relogeria', 'ventiladores']
        if categoria not in categorias_validas:
            return "Categoría inválida", 400

        sub_categoria = request.form.get('sub_categoria',None)  # Puede ser None si no se selecciona

        # Manejar imagen
        imagen_file = request.files.get('imagen')
        imagen_nombre = None
        if imagen_file and imagen_file.filename != '':
            imagen_nombre = secure_filename(imagen_file.filename)
            imagen_path = os.path.join(UPLOAD_FOLDER, imagen_nombre)
            imagen_file.save(imagen_path)

        # Serial automático
        ultimo_producto = mongo.db.productos.find_one(sort=[("serial", -1)])
        if ultimo_producto and 'serial' in ultimo_producto:
            try:
                ultimo_serial_int = int(ultimo_producto['serial'])
            except ValueError:
                ultimo_serial_int = 0
            nuevo_serial = f"{ultimo_serial_int + 1:02d}"
        else:
            nuevo_serial = "01"

        nuevo = productos(nombre, descripcion, precio, referencia,categoria,sub_categoria,serial=nuevo_serial, imagen=imagen_nombre)
        mongo.db.productos.insert_one(nuevo.to_dict())
        return redirect(url_for('productos_bp.lista_productos'))

    return render_template('productos/producto_new.html')


@productos_bp.route('/cambiar_estado/<id>', methods=['POST'])
def cambiar_estado(id):
    producto = mongo.db.productos.find_one({'_id': ObjectId(id)})
    if not producto:
        flash("Producto no encontrado", "danger")
        return redirect(url_for('productos_bp.lista_productos'))

    nuevo_estado = 'agotado' if producto.get('estado_producto') == 'disponible' else 'disponible'

    mongo.db.productos.update_one(
        {'_id': ObjectId(id)},
        {'$set': {'estado_producto': nuevo_estado}}
    )

    return redirect(url_for('productos_bp.lista_productos'))



@productos_bp.route('/editar/<id>', methods=['GET', 'POST'])
def editar_producto(id):
    producto = mongo.db.productos.find_one({'_id': ObjectId(id)})

    if request.method == 'POST':
        nombre = request.form['nombre']
        descripcion = request.form['descripcion']
        precio = float(request.form['precio'])
        referencia = request.form['referencia']
        categoria = request.form['categoria']
        categorias_validas = ['tecnologia', 'bisuteria', 'relogeria', 'ventiladores']
        if categoria not in categorias_validas:
            return "Categoría inválida", 400

        sub_categoria = request.form.get('sub_categoria',None)  # Puede ser None si no se selecciona

        # Procesar imagen nueva si se sube
        imagen_file = request.files.get('imagen')
        imagen_nombre = producto.get('imagen')  # mantener imagen anterior por defecto

        if imagen_file and imagen_file.filename != '':
            # 1. Construir ruta completa de la imagen anterior
            imagen_vieja_path = os.path.join(UPLOAD_FOLDER, producto.get('imagen')) if producto.get('imagen') else None
            
            # 2. Guardar la imagen nueva
            imagen_nombre = secure_filename(imagen_file.filename)
            imagen_path = os.path.join(UPLOAD_FOLDER, imagen_nombre)
            imagen_file.save(imagen_path)

            # 3. Borrar la imagen anterior si existe y no es igual a la nueva (por si nombre es igual)
            if imagen_vieja_path and os.path.exists(imagen_vieja_path) and imagen_vieja_path != imagen_path:
                try:
                    os.remove(imagen_vieja_path)
                except Exception as e:
                    print(f"No se pudo borrar la imagen anterior: {e}")

        # Actualizar datos en la base de datos
        mongo.db.productos.update_one({'_id': ObjectId(id)}, {
            '$set': {
                'nombre': nombre,
                'descripcion': descripcion,
                'precio': precio,
                'imagen': imagen_nombre,
                'referencia': referencia,
                'categoria': categoria,
                'sub_categoria': sub_categoria
            }
        })
        return redirect(url_for('productos_bp.lista_productos'))

    return render_template('productos/producto_edit.html', producto=producto)


@productos_bp.route('/eliminar/<id>', methods=['POST'])
def eliminar_producto(id):
    producto = mongo.db.productos.find_one({'_id': ObjectId(id)})
    
    if producto:
        imagen_path = os.path.join(UPLOAD_FOLDER, producto.get('imagen')) if producto.get('imagen') else None
        
        if imagen_path and os.path.exists(imagen_path):
            try:
                os.remove(imagen_path)
            except Exception as e:
                print(f"No se pudo eliminar la imagen: {e}")
    
        mongo.db.productos.delete_one({'_id': ObjectId(id)})
    
    return redirect(url_for('productos_bp.lista_productos'))





@productos_bp.route('/carga_masiva', methods=['GET', 'POST'])
def carga_masiva():
    if request.method == 'POST':
        archivo_zip = request.files.get('archivo_zip')
        if not archivo_zip or not archivo_zip.filename.endswith('.zip'):
            flash("Debes subir un archivo ZIP que contenga el Excel y las imágenes.", "danger")
            return redirect(url_for('productos_bp.lista_productos'))

        try:
            with tempfile.TemporaryDirectory() as temp_dir:
                zip_path = os.path.join(temp_dir, secure_filename(archivo_zip.filename))
                archivo_zip.save(zip_path)

                # Extraer ZIP
                with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                    zip_ref.extractall(temp_dir)

                # Buscar archivo Excel en el ZIP
                excel_file = None
                for root, dirs, files in os.walk(temp_dir):
                    for file in files:
                        if file.endswith('.xlsx'):
                            excel_file = os.path.join(root, file)
                            break

                if not excel_file:
                    flash("No se encontró un archivo Excel (.xlsx) dentro del ZIP.", "danger")
                    return redirect(url_for('productos_bp.lista_productos'))

                df = pd.read_excel(excel_file)
                productos_a_insertar = []

                # Serial automático
                ultimo_producto = mongo.db.productos.find_one(sort=[("serial", -1)])
                serial_base = int(ultimo_producto['serial']) if ultimo_producto and 'serial' in ultimo_producto else 0

                for index, row in df.iterrows():
                    serial_base += 1
                    imagen_nombre = row.get('imagen', None)
                    imagen_guardada = None

                    if imagen_nombre:
                        imagen_nombre = secure_filename(str(imagen_nombre).strip())
                        imagen_ruta_origen = None
                        for root, _, files in os.walk(temp_dir):
                            for file in files:
                                if secure_filename(file) == imagen_nombre:
                                    imagen_ruta_origen = os.path.join(root, file)
                                    break
                            if imagen_ruta_origen:
                                break

                        if imagen_ruta_origen and os.path.exists(imagen_ruta_origen):
                            imagen_guardada = imagen_nombre
                            destino = os.path.join(UPLOAD_FOLDER, imagen_guardada)
                            shutil.copyfile(imagen_ruta_origen, destino)

                    nuevo_producto = productos(
                        nombre=row['nombre'],
                        descripcion=row['descripcion'],
                        precio=float(row['precio']),
                        referencia=row['referencia'],
                        categoria=row['categoria'],
                        sub_categoria=row.get('sub_categoria', None),
                        serial=f"{serial_base:02d}",
                        imagen=imagen_guardada
                    )
                    productos_a_insertar.append(nuevo_producto.to_dict())

                if productos_a_insertar:
                    mongo.db.productos.insert_many(productos_a_insertar)
                    flash(f"{len(productos_a_insertar)} productos cargados correctamente.", "success")
                else:
                    flash("No se encontró ningún producto válido para cargar.", "warning")

        except Exception as e:
            flash(f"Error al cargar productos: {str(e)}", "danger")

        return redirect(url_for('productos_bp.lista_productos'))

    return render_template('productos/carga_masiva.html')

@productos_bp.route('/reporte_pdf')
def generar_pdf():
    productos_lista = list(mongo.db.productos.find())

    from flask import request, url_for
    for p in productos_lista:
        if p.get('imagen'):
            ruta = url_for('static', filename='img/' + p['imagen'], _external=True)
            print(f"Ruta imagen: {ruta}")
            p['ruta_imagen'] = ruta
        else:
            p['ruta_imagen'] = None

    rendered = render_template('productos/reporte_pdf.html', productos=productos_lista)

    # Ruta local de wkhtmltopdf
    config = pdfkit.configuration(wkhtmltopdf=r'C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe')

    pdf = pdfkit.from_string(rendered, False, configuration=config)

    response = make_response(pdf)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=productos.pdf'
    return response


