//codigo para manejar el despliegue del perfil del usuario
  document.addEventListener("DOMContentLoaded", function () {
    const toggle = document.querySelector(".dropdown-toggle");
    const dropdown = document.querySelector(".dropdown");

    toggle.addEventListener("click", function () {
      dropdown.classList.toggle("show");
    });

    // Cerrar el dropdown si se hace clic fuera
    window.addEventListener("click", function (e) {
      if (!dropdown.contains(e.target)) {
        dropdown.classList.remove("show");
      }
    });
  });



//  codigo para manejar  el menú de navegación en móvil
  // Manejar el menú de navegación móvil
function toggleMenu() {
    const navLinks = document.getElementById('navLinks');
    const isActive = navLinks.classList.contains('active');
    
    navLinks.classList.toggle('active');
    
    // Cambiar estado accesible si se desea (opcional)
    const hamburger = document.querySelector('.hamburger');
    if (hamburger) {
        hamburger.setAttribute('aria-expanded', !isActive);
    }
}

// Cerrar el menú al hacer clic en un enlace (solo en móvil)
document.querySelectorAll('.nav-item').forEach(link => {
    link.addEventListener('click', () => {
        if (window.innerWidth <= 768) {
            const navLinks = document.getElementById('navLinks');
            if (navLinks.classList.contains('active')) {
                navLinks.classList.remove('active');
            }
        }
    });
});

// Cerrar el menú si se hace clic fuera (en móvil)
document.addEventListener('click', function (event) {
    const navLinks = document.getElementById('navLinks');
    const hamburger = document.querySelector('.hamburger');

    if (
        navLinks.classList.contains('active') &&
        !navLinks.contains(event.target) &&
        !hamburger.contains(event.target)
    ) {
        navLinks.classList.remove('active');
    }
});





/*   Modal de cambio de contraseña*/

function abrirModalContrasena() {
  document.getElementById("modalContrasena").style.display = "block";
}

function cerrarModalContrasena() {
  document.getElementById("modalContrasena").style.display = "none";
}

// Cierra el modal si se hace clic fuera del contenido
window.onclick = function(event) {
  const modal = document.getElementById("modalContrasena");
  if (event.target === modal) {
    modal.style.display = "none";
  }
}



        