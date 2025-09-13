/*--static/js/vendedores.js---*/

document.addEventListener("DOMContentLoaded", function () {
    const modal = document.getElementById("agregarVendedorModal");
    const openBtn = document.getElementById("openAgregarVendedorModal");
    const closeBtn = modal.querySelector(".close");

    openBtn.addEventListener("click", () => {
        modal.classList.remove("oculto");
    });

    closeBtn.addEventListener("click", () => {
        modal.classList.add("oculto");
    });

    window.addEventListener("click", (e) => {
        if (e.target === modal) {
            modal.classList.add("oculto");
        }
    });
});

// Duración de los mensajes de alerta flash
document.addEventListener('DOMContentLoaded', function() {
  const flashMessages = document.querySelectorAll('.flash-message');
  flashMessages.forEach(function(msg) {
    setTimeout(function() {
      msg.classList.add('hide'); // Hace desaparecer el mensaje
    }, 3000); // 3000 milisegundos = 3 segundos
  });
});





// ----- Funciones para manejar modales y datos de vendedores -----
// Función para abrir el modal
function abrirModal(modalId) {
  const modal = document.getElementById(modalId);
  modal.style.display = 'flex'; // Muestra el modal
}

// Función para cerrar el modal
function cerrarModal(modalId) {
  const modal = document.getElementById(modalId);
  modal.style.display = 'none'; // Oculta el modal
}

function setVendedorData(button) {
  const vendedorId = button.getAttribute('data-vendedor-id');
  const nombre = button.getAttribute('data-nombre');
  const apellido = button.getAttribute('data-apellido');
  const telefono = button.getAttribute('data-telefono');
  const documento = button.getAttribute('data-numero-documento');
  const contraseña = button.getAttribute('data-contraseña');
  const tipoVendedor = button.getAttribute('data-tipo-vendedor');

  // Asignar valores al formulario
  document.getElementById('editarNombre').value = nombre;
  document.getElementById('editarApellido').value = apellido;
  document.getElementById('editarTelefono').value = telefono;
  document.getElementById('editarNumeroDocumento').value = documento;
  document.getElementById('editarContraseña').value = contraseña;
  document.getElementById('editarTipoVendedor').value = tipoVendedor;

  // Asignar la URL al formulario de edición
  document.getElementById('editarForm').action = `/vendedores/editar/${vendedorId}`;

  // Mostrar el modal de edición
  document.getElementById('editarModal').style.display = 'block';
}




// Asigna el ID del vendedor al formulario de eliminación
function setVendedorId(button) {
  const vendedorId = button.dataset.vendedorId;
  const form = document.querySelector("#eliminarForm");
  form.action = `/vendedores/eliminar/${vendedorId}`;

  // Abre el modal de eliminación
  abrirModal('eliminarModal');
}

// Evento para el envío del formulario de eliminación
document.querySelector("#eliminarForm").addEventListener('submit', function(e) {
  e.preventDefault(); // Prevenir el comportamiento predeterminado (cargar una nueva página)
  
  const formAction = this.action;
  const method = this.method || 'POST';

  // Enviar el formulario usando fetch
  fetch(formAction, {
    method: method,
    body: new FormData(this),
  })
  .then(response => response.json())
  .then(data => {
    if (data.success) {
      alert('Vendedor eliminado con éxito');
      location.reload(); // Recargar la página para reflejar los cambios
    } else {
      alert('Hubo un error al eliminar al vendedor');
    }
  })
  .catch(error => {
    console.error('Error:', error);
    alert('Hubo un error al eliminar al vendedor');
  });
});
