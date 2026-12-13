// mobile menu
document.addEventListener("DOMContentLoaded", () => {
  const btn = document.getElementById("mobile-menu-button");
  const menu = document.getElementById("mobile-menu");
  if (btn && menu) {
    function setMenu(expanded) {
      menu.classList.toggle("hidden", !expanded);
      btn.setAttribute("aria-expanded", String(expanded));
    }
    btn.addEventListener("click", () => setMenu(menu.classList.contains("hidden")));
    menu.querySelectorAll('a[href^="#"]').forEach((link) => {
      link.addEventListener("click", () => {
        setMenu(false);
        const target = document.getElementById(link.hash.slice(1));
        if (target) {
          target.tabIndex = -1;
          target.focus({ preventScroll: true });
        }
      });
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && !menu.classList.contains("hidden") && !modal.open) {
        setMenu(false);
        btn.focus();
      }
    });
  }
});

// in-progress window
const modal = document.getElementById("soonModal");
let modalTrigger;
document.querySelectorAll("[in-progress]").forEach((el) => {
  el.setAttribute("aria-haspopup", "dialog");
  el.addEventListener("click", (event) => {
    event.preventDefault();
    modalTrigger = el;
    modal.showModal();
  });
});
modal.addEventListener("click", (event) => {
  if (event.target.closest("[data-close]")) modal.close();
  if (event.target === modal) {
    const { top, right, bottom, left } = modal.getBoundingClientRect();
    if (event.clientX < left || event.clientX > right || event.clientY < top || event.clientY > bottom) {
      modal.close();
    }
  }
});
modal.addEventListener("close", () => modalTrigger?.focus());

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

    if (btn.disabled) return;
    okMsg.textContent = "";
    errMsg.textContent = "";
    btn.disabled = true;

    try {
      const res = await fetch("/subscribe", {
        method: "POST",
        body: new FormData(form),
        signal: AbortSignal.timeout(20000),
      });

      const data = await res.json().catch(() => ({}));

      if (res.ok && data.ok) {
        okMsg.textContent = "Request received. If confirmation is needed, check your inbox.";
        emailInput.value = "";
      } else {
        errMsg.textContent = "Could not subscribe. Check your email address and try again later.";
      }
    } catch {
      errMsg.textContent = "Could not subscribe. Please try again later.";
    } finally {
      btn.disabled = false;
    }
  });
});

// submit feedback
document.addEventListener("DOMContentLoaded", () => {
  const openBtn = document.getElementById("submit-button");
  const panel = document.getElementById("feedback-panel");
  const form = document.getElementById("submit-form");
  const sendBtn = document.getElementById("feedback-send");
  const ok = document.getElementById("submit-success");
  const err = document.getElementById("submit-error");

  if (!openBtn || !panel || !form) return;

  openBtn.addEventListener("click", () => {
    const expanded = panel.hidden;
    panel.hidden = !expanded;
    openBtn.setAttribute("aria-expanded", String(expanded));
    if (expanded) panel.querySelector("input").focus();
  });

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (sendBtn.disabled) return;
    ok.textContent = "";
    err.textContent = "";
    sendBtn.disabled = true;

    try {
      const res = await fetch("/feedback", {
        method: "POST",
        body: new FormData(form),
        signal: AbortSignal.timeout(10000),
      });
      const data = await res.json().catch(() => ({}));
      if (res.ok && data.ok) {
        ok.textContent = "Your feedback has been submitted, thanks!";
        form.reset();
      } else {
        err.textContent = "Could not send feedback. Check your details and try again later.";
      }
    } catch {
      err.textContent = "Could not send feedback. Please try again later.";
    } finally {
      sendBtn.disabled = false;
    }
  });
});

// api/kpi
document.addEventListener("DOMContentLoaded", () => {
  const $ = (id) => document.getElementById(id);
  const kpiRoot = document.getElementById("kpi");
  if (!kpiRoot) return;

  const el = {
    subs: $("kpi-mc-subscribed"),
    feedback30d: $("kpi-resend-30d"),
    ghCommit: $("kpi-gh-commit"),
    ghRelease: $("kpi-gh-release"),
    doDot: $("kpi-do-dot"),
    doStatus: $("kpi-do-status"),
    doWhen: $("kpi-do-when"),
  };

  const setText = (node, val) => {
    if (!node) return;
    node.textContent = val !== null && val !== undefined ? String(val) : "=";
  };

  const setDot = (dot, ok) => {
    if (!dot) return;

    dot.classList.remove(
      "bg-emerald-500",
      "bg-amber-500",
      "bg-rose-500",
      "bg-slate-300",
    );
    if (ok === true) dot.classList.add("bg-emerald-500");
    else if (ok === false) dot.classList.add("bg-rose-500");
    else dot.classList.add("bg-slate-300");
  };

  const prettyStatus = (s) => {
    if (!s) return "-";
    const t = String(s).toLowerCase();
    const map = {
      active: "Active",
      success: "Success",
      succeeded: "Succeeded",
      running: "Running",
      completed: "Completed",
      error: "Error",
      failed: "Failed",
    };
    return map[t] || t.charAt(0).toUpperCase() + t.slice(1);
  };

  const fmtCommit = (c) => {
    if (!c || !c.date) return "-";
    try {
      const d = new Date(c.date);
      const when = d.toLocaleString(undefined, {
        year: "numeric",
        month: "short",
        day: "2-digit",
        hour: "2-digit",
        minute: "2-digit",
      });
      return `${when}`;
    } catch {
      return "-";
    }
  };

  async function loadKpi() {
    try {
      const r = await fetch(`/api/kpi?_=${Date.now()}`);

      const raw = await r.text();

      let payload;
      try {
        payload = JSON.parse(raw);
      } catch {
        payload = {};
      }

      const d = (payload && (payload.data || payload)) || {};

      setText(el.subs, d.mc_subscribed);

      setText(el.feedback30d, d.resend_total_sent);

      setText(el.ghRelease, d.gh_last_release || "-");

      setText(el.ghCommit, fmtCommit(d.gh_last_commit));

      setText(el.doStatus, prettyStatus(d.do_status));

      setText(
        el.doWhen,
        d.do_when
          ? new Date(d.do_when).toLocaleString(undefined, {
              year: "numeric",
              month: "short",
              day: "numeric",
              hour: "2-digit",
              minute: "2-digit",
            })
          : "-",
      );

      setDot(
        el.doDot,
        d.do_ok === true ? true : d.do_ok === false ? false : null,
      );
    } catch {
      console.error("KPI load failed");
    }
  }
  loadKpi();
});

// development status tooltip actions
document.addEventListener("DOMContentLoaded", () => {
  const tooltipButtons = document.querySelectorAll("[data-tooltip]");

  tooltipButtons.forEach((btn) => {
    const tooltipId = btn.getAttribute("data-tooltip");
    const tooltip = document.getElementById(tooltipId);
    if (!tooltip) return;

    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      tooltip.classList.toggle("hidden");
    });

    document.addEventListener("click", (e) => {
      if (!btn.contains(e.target) && !tooltip.contains(e.target)) {
        tooltip.classList.add("hidden");
      }
    });
  });
});

// dark mode toggle
document.addEventListener("DOMContentLoaded", () => {
  const btn = document.getElementById("theme-toggle");
  if (!btn) return;
  btn.addEventListener("click", () => {
    const root = document.documentElement;
    const isDark = root.classList.toggle("dark");
    localStorage.setItem("theme", isDark ? "dark" : "light");
  });
});

// reveal
document.addEventListener("DOMContentLoaded", () => {
  const els = document.querySelectorAll(".reveal");
  if (!els.length) return;
  const io = new IntersectionObserver(
    (entries) => {
      entries.forEach((e) => {
        if (e.isIntersecting) e.target.classList.add("in-view");
      });
    },
    { threshold: 0.15 },
  );
  els.forEach((el) => io.observe(el));
});
