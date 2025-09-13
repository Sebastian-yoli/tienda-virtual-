from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app import mongo


auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        try:
            numero_documento = int(request.form['numero_documento'])
        except ValueError:
            flash('Número de documento inválido', 'danger')
            return render_template('login.html')

        contraseña = request.form['contraseña']
        user = mongo.db.usuarios.find_one({'numero_documento': numero_documento})

        if user:
            # Verificar si el usuario es vendedor o bodeguero y su estado es inactivo
            tipo_usuario = user.get('tipo_usuario', '').strip().lower()
            estado = user.get('estado', '').strip().lower()

            if tipo_usuario in ['vendedor', 'bodeguero'] and estado != 'activo':
                flash('Tu cuenta no está activa. Contacta con un administrador.', 'warning')
                return render_template('login.html')

            contraseña_db = user.get('contraseña', '').strip()
            if contraseña_db == contraseña:
                session['usuario_id'] = user['numero_documento']
                session['nombre'] = user['nombre']
                session['tipo_usuario'] = tipo_usuario

                if tipo_usuario == 'administrador':
                    return redirect(url_for('main.inicio'))
                elif tipo_usuario == 'vendedor':
                    session['tipo_vendedor'] = user.get('tipo_vendedor', '').strip().lower()
                    return redirect(url_for('main.inicio_vendedor'))
                elif tipo_usuario == 'bodeguero':
                    session['tipo_bodeguero'] = user.get('tipo_bodeguero', '').strip().lower()
                    return redirect(url_for('main.inicio_bodega'))
                elif tipo_usuario == 'comprador':
                    return redirect(url_for('main.inicio_comprador'))
                else:
                    flash('Tipo de usuario no autorizado aún', 'warning')
                    return redirect(url_for('auth.login'))
            else:
                flash('Contraseña incorrecta', 'danger')
        else:
            flash('Usuario no encontrado', 'danger')

    return render_template('login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()  # Elimina todos los datos de la sesión  3DGUONN2OK
    flash('Sesión cerrada correctamente', 'success')
    return redirect(url_for('auth.login'))


@auth_bp.route('/cambiar_contraseña', methods=['POST'])
def cambiar_contraseña():
    if 'usuario_id' not in session:
        flash("No estás autenticado", "danger")
        return redirect(url_for('auth.login'))

    nueva = request.form.get('nueva_contraseña')
    confirmar = request.form.get('confirmar_contraseña')

    if not nueva or not confirmar or nueva != confirmar:
        flash("Las contraseñas no coinciden o faltan datos", "warning")
        return redirect(request.referrer)

    # Guardar contraseña en texto plano
    mongo.db.usuarios.update_one(
        {'numero_documento': session['usuario_id']},
        {'$set': {'contraseña': nueva}}
    )

    flash("Contraseña actualizada correctamente", "success")
    return redirect(request.referrer)
