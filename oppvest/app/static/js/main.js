// mobile menu
document.addEventListener("DOMContentLoaded", () => {
  const btn = document.getElementById("mobile-menu-button");
  const menu = document.getElementById("mobile-menu");
  if (btn && menu) {
    btn.addEventListener("click", () => {
      menu.classList.toggle("hidden");
    });
  }
});

// in-progress window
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

// smooth scroll
document
  .querySelectorAll('a[href^="#"], a[href="' + window.location.pathname + '"]')
  .forEach((anchor) => {
    anchor.addEventListener("click", function (e) {
      const target = this.getAttribute("href");
      if (target === window.location.pathname) {
        e.preventDefault();
        window.scrollTo({ top: 0, behavior: "smooth" });
      } else if (target.startsWith("#")) {
        e.preventDefault();
        const el = document.querySelector(target);
        if (el) el.scrollIntoView({ behavior: "smooth" });
      }
    });
  });

// subscribe
document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("subscribe-form");
  if (!form) return;

  const emailInput = document.getElementById("email");
  const btn = document.getElementById("subscribe-button");
  const okMsg = document.getElementById("subscribe-success");
  const errMsg = document.getElementById("subscribe-error");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    okMsg.classList.add("invisible");
    errMsg.classList.add("invisible");
    errMsg.textContent = "";
    btn.disabled = true;

    try {
      const body = new FormData(form);

      for (const [k, v] of body.entries()) console.log("FormData ->", k, v);

      const res = await fetch("/subscribe", {
        method: "POST",
        body,
      });

      const data = await res.json().catch(() => ({}));

      if (res.ok && data.ok) {
        okMsg.classList.remove("invisible");

        switch (data.info) {
          case "pending_or_updated":
            okMsg.textContent =
              "Check your email inbox to confirm your subscription.";
            break;
          case "resent":
            okMsg.textContent = "Confirmation resent. Check your email inbox.";
            break;
          case "already_pending":
            okMsg.textContent =
              "Confirmation email already sent. Be sure to check Promotions/Spam folders.";
            break;
          case "already_subscribed":
            okMsg.textContent = "You're already subscribed - you're all set!";
            break;
          case "reinvited":
            okMsg.textContent =
              "We sent a new confirmation. Check your email inbox.";
            break;
          default:
            okMsg.textContent =
              "Check your email inbox to confirm your subscription.";
        }
        emailInput.value = "";
        return;
      } else {
        errMsg.textContent =
          data.detail ||
          data.error ||
          "Something went wrong. Please try again.";
        errMsg.classList.remove("invisible");
      }
    } catch (e) {
      errMsg.textContent = "Network error. Please try again.";
      errMsg.classList.remove("invisible");
    } finally {
      btn.disabled = false;
    }
  });
});
