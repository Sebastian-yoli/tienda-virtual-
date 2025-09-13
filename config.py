# config.py
class Config:
    SECRET_KEY = 'clave-secreta-segura'
    MONGO_URI = 'mongodb://localhost:27017/irp_tienda'

    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = 'accesoriosirp7@gmail.com'
    MAIL_PASSWORD = 'lfgccjybkhyrytiq'  # Contraseña de aplicación de Google
    MAIL_DEFAULT_SENDER = ('Accesorios IRP', 'accesoriosirp7@gmail.com')
