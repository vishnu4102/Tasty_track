// JS for minor UI enhancements
document.addEventListener("DOMContentLoaded", function() {
  const cards = document.querySelectorAll(".action-card");

  // Small hover animation
  cards.forEach(card => {
    card.addEventListener("mouseenter", () => {
      card.style.transition = "transform 0.3s ease";
      card.style.transform = "scale(1.03)";
    });
    card.addEventListener("mouseleave", () => {
      card.style.transform = "scale(1)";
    });
  });
});
