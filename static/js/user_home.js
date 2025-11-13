document.addEventListener("DOMContentLoaded", function () {
  const toggle = document.getElementById("mobile-menu");
  const navLinks = document.querySelector(".nav-links");

  // Mobile menu toggle
  toggle.addEventListener("click", function () {
    navLinks.classList.toggle("active");
  });

  // Smooth scroll for "My Orders"
  const scrollLinks = document.querySelectorAll(".scroll-link");
  scrollLinks.forEach(link => {
    link.addEventListener("click", function (e) {
      e.preventDefault();
      const targetId = this.getAttribute("href");
      const targetElement = document.querySelector(targetId);
      if (targetElement) {
        targetElement.scrollIntoView({ behavior: "smooth" });
      }
      navLinks.classList.remove("active"); // Close mobile menu
    });
  });
});
