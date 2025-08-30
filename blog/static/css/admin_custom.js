// انیمیشن برای منو
document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("#nav-sidebar li a").forEach(link => {
        link.addEventListener("mouseenter", () => {
            link.style.transition = "all 0.3s";
            link.style.transform = "scale(1.05)";
        });
        link.addEventListener("mouseleave", () => {
            link.style.transform = "scale(1)";
        });
    });
});
