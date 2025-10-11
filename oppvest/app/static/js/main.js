document.addEventListener("DOMContentLoaded", () => {
  const btn = document.getElementById("mobile-menu-button");
  const menu = document.getElementById("mobile-menu");
  if (btn && menu) {
    btn.addEventListener("click", () => {
      menu.classList.toggle("hidden");
    });
  }
});

const modal = document.getElementById("soonModal");
const open = () => modal.classList.remove("opacity-0", "pointer-events-none");
const close = () => modal.classList.add("opacity-0", "pointer-events-none");

document.querySelectorAll("[in-progress]").forEach((el) =>
  el.addEventListener("click", (e) => {
    e.preventDefault();
    open();
  }),
);

modal.addEventListener("click", (e) => {
  if (e.target === modal || e.target.hasAttribute("data-close")) close();
});

document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") close();
});
