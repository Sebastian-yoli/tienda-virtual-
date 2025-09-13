// app/static/js/inicio.js
document.querySelectorAll('.btn-buy').forEach((btn, index) => {
    btn.addEventListener('click', () => {
        const card = btn.closest('.product-card');
        const fullImagePath = card.querySelector('img').src;
        const image = fullImagePath.substring(fullImagePath.lastIndexOf('/') + 1);

        const name = card.querySelector('.product-name').innerText;
        const price = card.querySelector('.product-price').innerText;
        const Reference = card.querySelector('.product-Reference').innerText;

        document.getElementById('modalImage').src = `/static/img/${image}`;
        document.getElementById('modalName').innerText = name;
        document.getElementById('modalPrice').innerText = price;
        document.getElementById('modalReference').innerText = Reference;

        // Limpia campos
        document.getElementById('modalObservacion').value = '';
        document.getElementById('modalCantidad').value = '1';
        document.getElementById('modalDescuento').value = '';

        document.getElementById('productModal').style.display = 'flex';

        
    });
});

document.querySelector('.close').addEventListener('click', () => {
    document.getElementById('productModal').style.display = 'none';
});

window.addEventListener('click', (e) => {
    if (e.target === document.getElementById('productModal')) {
        document.getElementById('productModal').style.display = 'none';
    }
});





// Agregar producto al carrito desde el modal

document.getElementById('modalBuyBtn').addEventListener('click', () => {
    const modal = document.getElementById('productModal');

    const fullImagePath = document.getElementById('modalImage').src;
    const image = fullImagePath.substring(fullImagePath.lastIndexOf('/') + 1);  // Solo el nombre

    const name = document.getElementById('modalName').innerText;
    const priceText = document.getElementById('modalPrice').innerText;
    const price = parseFloat(priceText.replace(/[^0-9.-]+/g,""));
    const Reference = document.getElementById('modalReference').innerText;

    const cantidad = parseInt(document.getElementById('modalCantidad').value);
    const descuento = parseFloat(document.getElementById('modalDescuento').value) || 0;
    const observacion = document.getElementById('modalObservacion').value;

    if (cantidad <= 0) {
        alert('Ingrese una cantidad válida');
        return;
    }

    const producto = {
        nombre: name,
        precio: price,
        referencia: Reference,
        cantidad: cantidad,
        descuento: descuento,
        observacion: observacion,
        imagen: image
    };

    fetch('/carrito/agregar_modal', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'include',  //  Esto permite que se envíen las cookies de sesión
    body: JSON.stringify(producto)
    })
    .then(res => res.json())
    .then(data => {
        if(data.success){
            mostrarNotificacion('Producto agregado al carrito');
            modal.style.display = 'none';
        } else {
            mostrarNotificacion('Error: ' + (data.message || 'No se pudo agregar'));
        }
    })
    .catch(err => {
        console.error(err);
        alert('Error al enviar datos');
    });
});



//---- modal de notificaciones

function mostrarNotificacion(mensaje) {
  const modal = document.getElementById('notificacionModal');
  const mensajeElemento = document.getElementById('mensajeNotificacion');

  if (!modal || !mensajeElemento) {
    console.warn("No se encontró el elemento de notificación");
    return;
  }

  mensajeElemento.innerText = mensaje;
  modal.classList.add('mostrar');

  setTimeout(() => {
    modal.classList.remove('mostrar');
  }, 3000);
}


function cerrarModal(id) {
    const modal = document.getElementById(id);
    modal.classList.remove('mostrar');
}



