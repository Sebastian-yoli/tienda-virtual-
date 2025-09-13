# app/models/carrito_data.py

from datetime import datetime

class CarritoItem:
    def __init__(self, usuario_id, producto_id, nombre, precio, cantidad=1,
                 nombre_comprador=None, apellido_comprador=None, telefono_comprador=None,
                 direciion_comprador=None, punto_guia=None):
        self.usuario_id = usuario_id
        self.producto_id = producto_id
        self.nombre = nombre
        self.precio = precio
        self.cantidad = cantidad
        self.fecha_agregado = datetime.now()
        self.nombre_comprador = nombre_comprador
        self.apellido_comprador = apellido_comprador
        self.telefono_comprador = telefono_comprador
        self.direciion_comprador = direciion_comprador
        self.punto_guia = punto_guia

    def to_dict(self):
        return {
            "usuario_id": self.usuario_id,
            "producto_id": self.producto_id,
            "nombre": self.nombre,
            "precio": self.precio,
            "cantidad": self.cantidad,
            "fecha_agregado": self.fecha_agregado,
            "nombre_comprador": self.nombre_comprador,
            "apellido_comprador": self.apellido_comprador,
            "telefono_comprador": self.telefono_comprador,
            "direciion_comprador": self.direciion_comprador,
            "punto_guia": self.punto_guia
        }
