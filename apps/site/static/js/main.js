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

// submit feedback
document.addEventListener("DOMContentLoaded", () => {
  const openBtn = document.getElementById("submit-button");
  const panel = document.getElementById("feedback-panel");
  const form = document.getElementById("submit-form");
  const sendBtn = document.getElementById("feedback-send");
  const ok = document.getElementById("submit-success");
  const err = document.getElementById("submit-error");

  if (!openBtn || !panel || !form) return;

  function getNavHeightPx() {
    const nav = document.getElementById("site-header");
    if (nav) return nav.getBoundingClientRect().height;
    return 0;
  }
  function scrollPanelIntoViewWithOffset() {
    const NAV_HEIGHT = getNavHeightPx();

    const card = panel.closest(".rounded-2xl.border") || panel;
    const CUSHION = 12;

    const y =
      card.getBoundingClientRect().top + window.scrollY - NAV_HEIGHT - CUSHION;
    window.scrollTo({ top: y, behavior: "smooth" });

    const firstInput = panel.querySelector("input, textarea");
    if (firstInput) firstInput.focus();
  }

  // expand/collapse
  openBtn.addEventListener("click", () => {
    const isExpanded = panel.classList.contains("grid-rows-[1fr]");

    panel.classList.toggle("grid-rows-[0fr]", isExpanded);
    panel.classList.toggle("grid-rows-[1fr]", !isExpanded);

    if (!isExpanded) {
      let done = false;
      let fallbackTimer;

      const onEnd = (e) => {
        if (done) return;

        if (e && e.target !== panel) return;

        done = true;
        panel.removeEventListener("transitionend", onEnd);
        if (fallbackTimer) clearTimeout(fallbackTimer);
        scrollPanelIntoViewWithOffset();
      };

      panel.addEventListener("transitionend", onEnd);
      fallbackTimer = setTimeout(onEnd, 300);
    }
  });

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    ok.classList.add("invisible");
    err.classList.add("invisible");
    err.textContent = "";
    sendBtn.disabled = true;

    try {
      const body = new FormData(form);
      const res = await fetch("/feedback", { method: "POST", body });
      const ct = res.headers.get("content-type") || "";
      const data = ct.includes("application/json")
        ? await res.json()
        : { ok: false, error: "non_json" };
      console.log("Feedback response: ", data);

      if (res.ok && data.ok) {
        ok.classList.remove("invisible");
        form.reset();
      } else {
        err.textContent =
          data.detail ||
          data.error ||
          "Could not send feedback. Please try again.";
        err.classList.remove("invisible");
      }
    } catch (e) {
      console.error(e);
      err.textContent = "Network error. Please try again.";
      err.classList.remove("invisible");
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
      console.error("KPI load failed:", e);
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
