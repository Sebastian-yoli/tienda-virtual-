/*--static/js/bodegueros.js---*/

document.addEventListener("DOMContentLoaded", function () {
    const modal = document.getElementById("agregarbodegueroModal");
    const openBtn = document.getElementById("openAgregarbodegueroModal");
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





// ----- Funciones para manejar modales y datos de bodegueros -----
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

// Asigna los datos al modal de edición
function setbodegueroData(button) {
  // Obtener los valores de los atributos data-* del botón
  const bodegueroId = button.dataset.bodegueroId;
  const nombre = button.dataset.nombre;
  const apellido = button.dataset.apellido;
  const telefono = button.dataset.telefono;
  const contraseña = button.dataset.contraseña;
  const numeroDocumento = button.dataset.numeroDocumento;

  // Asigna los valores a los campos del formulario de edición
  document.querySelector("#editarForm").action = "/bodeguero/editar/" + bodegueroId;
  document.getElementById("editarNombre").value = nombre;
  document.getElementById("editarApellido").value = apellido;
  document.getElementById("editarTelefono").value = telefono;
  document.getElementById('editarContraseña').value = contraseña;
  document.getElementById("editarNumeroDocumento").value = numeroDocumento;

  // Abre el modal de edición
  abrirModal('editarModal');
}


// Asigna el ID del bodeguero al formulario de eliminación
function setbodegueroId(button) {
  const bodegueroId = button.dataset.bodegueroId;
  const form = document.querySelector("#eliminarForm");
  form.action = `/bodeguero/eliminar/${bodegueroId}`;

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
      alert('bodeguero eliminado con éxito');
      location.reload(); // Recargar la página para reflejar los cambios
    } else {
      alert('Hubo un error al eliminar al bodeguero');
    }
  })
  .catch(error => {
    console.error('Error:', error);
    alert('Hubo un error al eliminar al bodeguero');
  });
});
