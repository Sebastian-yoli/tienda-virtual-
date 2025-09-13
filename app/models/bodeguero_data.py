#app/models/bodeguero_data.py

import datetime
class bodegueros:
    def __init__(self, nombre, apellido, telefono,numero_documento,contraseña,tipo_bodeguero, estado='activo',tipo_usuario=None,fecha_registro=None):
        self.nombre = nombre
        self.apellido = apellido
        self.telefono = telefono
        self.tipo_usuario = tipo_usuario or 'bodeguero'
        self.tipo_bodeguero  = tipo_bodeguero 
        self.numero_documento = numero_documento
        self.contraseña = contraseña
        self.estado= estado or 'activo'  # Estado por defecto es 'activo'
        self.fecha_registro = fecha_registro or datetime.datetime.now().date()

    def to_dict(self):
        return {
            'nombre': self.nombre,
            'apellido': self.apellido,
            'telefono': self.telefono,
            'numero_documento': self.numero_documento,
            'contraseña': self.contraseña,
            'tipo_usuario': self.tipo_usuario,
            'tipo_bodeguero': self.tipo_bodeguero,
            'fecha_registro': self.fecha_registro.isoformat(),
            'estado': self.estado
        }
