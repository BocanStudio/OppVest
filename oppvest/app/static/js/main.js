
console.log("main.js loaded successfully!");

document.addEventListener("DOMContentLoaded", () => {

    const p = document.createElement("p");
    p.textContent = "JavaScript is working!";
    p.style.color = "green";
    p.style.textAlign = "center";
    document.body.appendChild(p);
});
