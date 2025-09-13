from flask import Blueprint, render_template, redirect, url_for, session,flash,request
from app import mongo  # Asegúrate de importar tu instancia de MongoDB


main = Blueprint('main', __name__)

@main.route('/')
def home():
    return render_template('login.html')  

@main.route('/inicio')
def inicio():
    tipo_usuario = session.get('tipo_usuario')
    
    if 'usuario_id' not in session:
        return redirect(url_for('auth.login'))  # Redirige al login si no hay sesión activa
    if tipo_usuario == 'administrador':
        # Obtener productos desde la base de datos
        categoria=request.args.get('categoria')
        filtro={'estado_producto': 'disponible'}
        
        if categoria:
            filtro['categoria'] = categoria
    
        prodcutos = list(mongo.db.productos.find(filtro))
    
        categorias = mongo.db.productos.distinct('categoria',{'estado_producto': 'disponible'})

        return render_template('inicio.html', productos=prodcutos, categorias=categorias,categoria_actual=categoria)
    else:
        session.clear() 
        return redirect(url_for('auth.login'))

@main.route('/inicio_vendedor')
def inicio_vendedor():
    if 'usuario_id' not in session:
        return redirect(url_for('auth.login'))  # Redirige al login si no hay sesión activa
    tipo_usuario=session.get('tipo_usuario')
    tipo_vendedor = session.get('tipo_vendedor')
    if tipo_usuario == 'vendedor':
        # Obtener productos desde la base de datos
        productos = list(mongo.db.productos.find({'categoria': tipo_vendedor,'estado_producto': 'disponible'}))


        return render_template('vendedores_complete/inicio_vendedor.html', productos=productos)
    else:
        session.clear() 
        return redirect(url_for('auth.login'))

@main.route('/inicio_comprador')
def inicio_comprador():
    if 'usuario_id' not in session:
        return redirect(url_for('auth.login'))  # Redirige al login si no hay sesión activa
    tipo_usuario=session.get('tipo_usuario')
    if tipo_usuario == 'comprador':
        # Obtener productos desde la base de datos
        productos = list(mongo.db.productos.find({'estado_producto': 'disponible'}))
        return render_template('inicio_comprador.html', productos=productos)
    else:
        session.clear() 
        return redirect(url_for('auth.login'))



@main.route('/inicio_bodega')
def inicio_bodega():
    if 'usuario_id' not in session or session.get('tipo_usuario') != 'bodeguero':
        session.clear()
        return redirect(url_for('auth.login'))

    numero_documento = session['usuario_id']
    
    # Buscar al bodeguero
    bodeguero = mongo.db.usuarios.find_one({'numero_documento': numero_documento, 'tipo_usuario': 'bodeguero'})

    if not bodeguero:
        session.clear()
        flash('No se encontró información del bodeguero.', 'danger')
        return redirect(url_for('auth.login'))

    tipo_bodeguero = bodeguero.get('tipo_bodeguero')

    # Buscar pedidos para ese tipo de bodeguero
    pedidos = list(mongo.db.pedidos_bodega.find({
        'tipo_vendedor': tipo_bodeguero,
        'estado': 'pendiente'  # opcional
    }))
    
    # Convertir los ObjectId a string para que Jinja pueda usarlos
    for pedido in pedidos:
        pedido['_id'] = str(pedido['_id'])
    

    return render_template('inicio_bodega.html', pedidos=pedidos, bodeguero=bodeguero)