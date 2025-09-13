from flask import Flask
from flask_pymongo import PyMongo
from flask_mail import Mail
from config import Config

mongo = PyMongo()
mail=Mail()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    mongo.init_app(app)
    mail.init_app(app)

    # Registrar rutas
    from app.routes.auth import auth_bp
    from app.routes.main import main  
    from app.routes.producto_fun import productos_bp
    from app.routes.vendedores_fun import vendedores_bp
    from app.routes.bodeguero_fun import bodegueros_bp
    from app.routes.carrito_fun import carrito_bp
    from app.routes.historial_C_fun import compras_bp

    
    
    app.register_blueprint(compras_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(main)      
    app.register_blueprint(productos_bp)
    app.register_blueprint(bodegueros_bp)
    app.register_blueprint(vendedores_bp)
    app.register_blueprint(carrito_bp)
    
    


    return app
