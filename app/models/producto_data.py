# app/models/producto.py

import datetime

class productos:
    _ultimo_serial = 0

    def __init__(self, nombre, descripcion, precio, referencia ,categoria,sub_categoria=None,serial=None, fecha_registro=None, imagen=None):
        self.nombre = nombre
        self.descripcion = descripcion
        self.precio = precio
        self.imagen = imagen  # NUEVO: atributo imagen

        if serial is None:
            productos._ultimo_serial += 1
            self.serial = f"{productos._ultimo_serial:02d}"
        else:
            self.serial = serial
            
        self.referencia=referencia
        self.categoria = categoria
        self.sub_categoria = sub_categoria
        self.fecha_registro = fecha_registro or datetime.datetime.now().date()

    def to_dict(self):
        data = {
            'nombre': self.nombre,
            'descripcion': self.descripcion,
            'precio': self.precio,
            'serial': self.serial,
            'referencia': self.referencia,
            'categoria': self.categoria,
            'fecha_registro': self.fecha_registro.isoformat(),
            'estado_producto': 'disponible',  # Asignamos un estado por defecto
            'imagen': self.imagen
        }
        if self.sub_categoria is not None:
            data['sub_categoria'] = self.sub_categoria
        return data


        
