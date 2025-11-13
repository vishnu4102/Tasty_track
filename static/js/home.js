// ===== Smooth Scroll for Navbar/Internal Links =====
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
        const targetID = this.getAttribute('href');
        const target = document.querySelector(targetID);
        if (target) {
            e.preventDefault();
            const offset = 70; // height of fixed navbar
            const position = target.getBoundingClientRect().top + window.scrollY - offset;
            window.scrollTo({ top: position, behavior: 'smooth' });
        }
    });
});

// ===== Reveal Animation =====
function revealOnScroll() {
    const reveals = document.querySelectorAll(".reveal");
    const windowHeight = window.innerHeight;
    const revealPoint = 150;

    reveals.forEach(el => {
        const revealTop = el.getBoundingClientRect().top;
        if (revealTop < windowHeight - revealPoint) {
            el.classList.add("active");
        } else {
            el.classList.remove("active");
        }
    });
}
window.addEventListener("scroll", revealOnScroll);
window.addEventListener("load", revealOnScroll);

// ===== Scroll To Top Button =====
const scrollBtn = document.createElement('button');
scrollBtn.innerHTML = '⬆️';
scrollBtn.id = 'scrollToTopBtn';
Object.assign(scrollBtn.style, {
    position: 'fixed',
    bottom: '25px',
    right: '25px',
    display: 'none',
    padding: '10px 14px',
    fontSize: '18px',
    border: 'none',
    borderRadius: '50%',
    backgroundColor: '#ff512f',
    color: 'white',
    cursor: 'pointer',
    boxShadow: '0 4px 8px rgba(0,0,0,0.2)',
    transition: 'opacity 0.3s ease'
});
document.body.appendChild(scrollBtn);

window.addEventListener('scroll', () => {
    if (window.scrollY > 400) {
        scrollBtn.style.display = 'block';
        scrollBtn.style.opacity = '1';
    } else {
        scrollBtn.style.opacity = '0';
        setTimeout(() => {
            if (window.scrollY <= 400) scrollBtn.style.display = 'none';
        }, 300);
    }
});

scrollBtn.addEventListener('click', () => {
    window.scrollTo({ top: 0, behavior: 'smooth' });
});

// ===== Navbar Scroll Effect =====
document.addEventListener("DOMContentLoaded", function() {
    const navbar = document.querySelector('.navbar');

    window.addEventListener('scroll', function() {
        if (window.scrollY > 50) {
            navbar.classList.add('scrolled');
        } else {
            navbar.classList.remove('scrolled');
        }
    });
});
