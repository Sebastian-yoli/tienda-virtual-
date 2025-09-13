# app/models/compra.py

import datetime

class Compra:
    _ultimo_id = 0

    def __init__(self, usuario_id, productos, nombre_comprador, apellido_comprador, telefono_comprador, direccion_comprador, punto_guia=None, fecha=None, compra_id=None):
        self.usuario_id = usuario_id
        self.productos = productos  # lista de productos [{nombre, precio, cantidad, etc.}]
        self.nombre_comprador = nombre_comprador
        self.apellido_comprador = apellido_comprador
        self.telefono_comprador = telefono_comprador
        self.direccion_comprador = direccion_comprador
        self.punto_guia = punto_guia
        self.fecha = fecha or datetime.datetime.now()

        if compra_id is None:
            Compra._ultimo_id += 1
            self.compra_id = f"CMP-{Compra._ultimo_id:04d}"
        else:
            self.compra_id = compra_id

    def to_dict(self):
        data = {
            'compra_id': self.compra_id,
            'usuario_id': self.usuario_id,
            'productos': self.productos,
            'nombre_comprador': self.nombre_comprador,
            'apellido_comprador': self.apellido_comprador,
            'telefono_comprador': self.telefono_comprador,
            'direccion_comprador': self.direccion_comprador,
            'punto_guia': self.punto_guia,
            'fecha': self.fecha.isoformat()
        }
        return data
