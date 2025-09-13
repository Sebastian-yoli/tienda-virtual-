// Abrir modal
function abrirModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) {
    modal.classList.remove("oculto");
    modal.style.display = "flex";
  }
}

// Cerrar modal
function cerrarModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) {
    modal.classList.add("oculto");
    modal.style.display = "none";
  }
}

// Cerrar modal al hacer clic fuera del contenido
window.addEventListener("click", function (event) {
  const modales = ["agregarModal", "editarModal", "eliminarModal"];
  modales.forEach((id) => {
    const modal = document.getElementById(id);
    if (event.target === modal) {
      cerrarModal(id);
    }
  });
});

// Establecer datos del producto en el modal de edición
function setProductoData(btn) {
  const id = btn.getAttribute("data-producto-id");
  const nombre = btn.getAttribute("data-nombre");
  const descripcion = btn.getAttribute("data-descripcion");
  const referencia = btn.getAttribute("data-referencia");
  const precio = btn.getAttribute("data-precio");
  const categoria = btn.getAttribute("data-categoria");
  const subcategoria = btn.getAttribute("data-subcategoria");
  const estado = btn.getAttribute("data-estado");

  document.getElementById("editarNombre").value = nombre;
  document.getElementById("editarDescripcion").value = descripcion;
  document.getElementById("editarReferencia").value = referencia;
  document.getElementById("editarPrecio").value = precio;
  document.getElementById("editarCategoria").value = categoria;
  document.getElementById("editarSubCategoria").value = subcategoria;
  

  const form = document.getElementById("editarForm");
  form.action = `/productos/editar/${id}`;

  abrirModal("editarModal");
}

// Establecer ID del producto para eliminar
function setProductoId(btn) {
  const id = btn.getAttribute("data-producto-id");
  const form = document.getElementById("eliminarForm");
  form.action = `/productos/eliminar/${id}`;
  abrirModal("eliminarModal");
}
