// Obtener elementos del modal
  const modal = document.getElementById("confirmModal");
  const showModalBtn = document.getElementById("showConfirmModal");
  const cancelBtn = document.getElementById("cancelButton");
  const confirmBtn = document.getElementById("confirmButton");
  const compraForm = document.getElementById("compraForm");

  // Mostrar el modal cuando el usuario hace clic en "Confirmar Compra"
  showModalBtn.addEventListener("click", function() {
    modal.style.display = "block";
  });

  // Cerrar el modal sin hacer nada cuando el usuario hace clic en "Cancelar"
  cancelBtn.addEventListener("click", function() {
    modal.style.display = "none";
  });

  // Confirmar la compra y enviar el formulario
  confirmBtn.addEventListener("click", function() {
    modal.style.display = "none";
    compraForm.submit(); // Enviar el formulario para confirmar la compra
  });

  // Cerrar el modal si el usuario hace clic fuera de él
  window.onclick = function(event) {
    if (event.target == modal) {
      modal.style.display = "none";
    }
  };