document.addEventListener("DOMContentLoaded", function () {
  const compras = window.comprasData || [];

  window.mostrarModalProductos = function (index) {
    const productos = compras[index].productos || [];
    const lista = document.getElementById("lista-productos-completos");
    if (!lista) return;

    lista.innerHTML = "";

    productos.forEach(prod => {
      const li = document.createElement("li");
      li.textContent = `${prod.nombre} - $${prod.precio} ${prod.cantidad ? 'x' + prod.cantidad : ''}`;
      lista.appendChild(li);
    });

    document.getElementById("productosModal").style.display = "block";
  };

  window.cerrarModal = function () {
    document.getElementById("productosModal").style.display = "none";
  };

  // Cerrar modal al hacer clic fuera del contenido
  window.addEventListener("click", function (event) {
    const modal = document.getElementById("productosModal");
    if (event.target === modal) {
      cerrarModal();
    }
  });
});
