#app/models/vendedores_data.py

import datetime
class vendedores:
    def __init__(self, nombre, apellido, telefono,numero_documento,contraseña,tipo_vendedor ,estado='activo',tipo_usuario=None,fecha_registro=None):
        self.nombre = nombre
        self.apellido = apellido
        self.telefono = telefono
        self.tipo_usuario = tipo_usuario or 'vendedor'
        self.tipo_vendedor = tipo_vendedor
        self.numero_documento = numero_documento
        self.contraseña = contraseña
        self.fecha_registro = fecha_registro or datetime.datetime.now().date()
        self.estado= estado or 'activo'  # Estado por defecto es 'activo'

    def to_dict(self):
        return {
            'nombre': self.nombre,
            'apellido': self.apellido,
            'telefono': self.telefono,
            'numero_documento': self.numero_documento,
            'contraseña': self.contraseña,
            'tipo_usuario': self.tipo_usuario,
            'tipo_vendedor': self.tipo_vendedor,
            'fecha_registro': self.fecha_registro.isoformat(),
            'estado': self.estado
        }
