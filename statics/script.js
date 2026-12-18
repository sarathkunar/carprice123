// ==========================================
// static/script.js
// Modern AI Car Price Prediction
// ==========================================

console.log("AI Car Price Prediction Loaded");

const inputs = document.querySelectorAll("input, select");

inputs.forEach((input) => {
    input.addEventListener("focus", () => {
        input.style.boxShadow = "0 0 15px rgba(96,165,250,0.6)";
    });

    input.addEventListener("blur", () => {
        input.style.boxShadow = "none";
    });
});

const form = document.querySelector("form");
const button = document.querySelector(".predict-btn");

if (form && button) {
    form.addEventListener("submit", () => {
        button.innerHTML =
            '<i class="fa-solid fa-spinner fa-spin"></i> Predicting...';
        button.disabled = true;
    });
}

window.addEventListener("load", () => {
    document.body.style.opacity = "1";
});

window.addEventListener("scroll", () => {
    const bg = document.querySelector(".background");
    if (bg) {
        bg.style.transform = `translateY(${window.scrollY * 0.2}px)`;
    }
});
