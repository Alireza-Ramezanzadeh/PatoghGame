/* ==========================================================================
   PATOGH GAME — VICE CITY EDITION | MOTION & INTERACTIVE CONTROLLER
   ========================================================================== */

let cityServers = [];
let activeServer = null;

document.addEventListener("DOMContentLoaded", () => {
  // 1. Parse embedded server data for Interactive City Map
  try {
    const raw = document.getElementById("city-servers-data");
    if (raw) {
      cityServers = JSON.parse(raw.textContent);
      if (cityServers.length > 0) {
        activeServer = cityServers[0];
      }
    }
  } catch (e) {
    console.warn("Could not parse city servers JSON", e);
  }

  // 2. Dismiss Cinematic Preloader cleanly (non-blocking guarantee)
  const preloader = document.getElementById("vice-preloader");
  const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const hidePreloader = () => {
    if (preloader && !preloader.classList.contains("is-hidden")) {
      preloader.classList.add("is-hidden");
      initHeroEntrance(prefersReducedMotion);
    }
  };

  setTimeout(hidePreloader, prefersReducedMotion ? 50 : 650);

  // 3. Navbar scroll state
  const nav = document.getElementById("main-nav");
  const onScroll = () => {
    if (!nav) return;
    if (window.scrollY > 40) {
      nav.classList.add("is-scrolled");
    } else {
      nav.classList.remove("is-scrolled");
    }
  };
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  // 4. Initialize Motion Libraries (GSAP + Lenis) if allowed & loaded
  if (!prefersReducedMotion) {
    initSmoothScrollAndGSAP();
    initAtmosphericParticles();
    initMagneticButtons();
  }
});

function initHeroEntrance(reducedMotion) {
  if (reducedMotion || typeof gsap === "undefined") return;
  gsap.from(".hero-stagger", {
    y: 28,
    opacity: 0,
    duration: 0.85,
    stagger: 0.11,
    ease: "power3.out",
    clearProps: "transform,opacity"
  });
}

function initSmoothScrollAndGSAP() {
  if (typeof Lenis !== "undefined" && window.innerWidth >= 1024) {
    const lenis = new Lenis({
      duration: 1.1,
      easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
      smoothWheel: true
    });
    function raf(time) {
      lenis.raf(time);
      requestAnimationFrame(raf);
    }
    requestAnimationFrame(raf);
  }

  if (typeof gsap !== "undefined" && typeof ScrollTrigger !== "undefined") {
    gsap.registerPlugin(ScrollTrigger);

    // Subtle Hero Parallax
    const heroBg = document.getElementById("hero-bg");
    if (heroBg) {
      gsap.to(heroBg, {
        yPercent: 14,
        ease: "none",
        scrollTrigger: {
          trigger: "#home",
          start: "top top",
          end: "bottom top",
          scrub: true
        }
      });
    }

    // Section Reveals
    gsap.utils.toArray(".reveal-section").forEach((sec) => {
      gsap.from(sec, {
        y: 36,
        opacity: 0,
        duration: 0.8,
        ease: "power2.out",
        clearProps: "transform,opacity",
        scrollTrigger: {
          trigger: sec,
          start: "top 84%",
          once: true
        }
      });
    });
  }
}

function initMagneticButtons() {
  if (window.innerWidth < 1024) return;
  document.querySelectorAll(".magnetic-btn").forEach((btn) => {
    btn.addEventListener("mousemove", (e) => {
      const rect = btn.getBoundingClientRect();
      const x = (e.clientX - rect.left - rect.width / 2) * 0.16;
      const y = (e.clientY - rect.top - rect.height / 2) * 0.16;
      btn.style.transform = `translate(${x}px, ${y}px)`;
    });
    btn.addEventListener("mouseleave", () => {
      btn.style.transform = "";
    });
  });
}

function initAtmosphericParticles() {
  const canvas = document.getElementById("vice-particles");
  if (!canvas || window.innerWidth < 768) return;
  const ctx = canvas.getContext("2d");
  if (!ctx) return;

  let w = (canvas.width = canvas.offsetWidth);
  let h = (canvas.height = canvas.offsetHeight);

  const colors = ["rgba(255,62,157,0.45)", "rgba(0,217,255,0.45)", "rgba(255,135,72,0.35)"];
  const particles = Array.from({ length: 28 }, () => ({
    x: Math.random() * w,
    y: Math.random() * h,
    r: Math.random() * 2 + 0.8,
    vx: (Math.random() - 0.5) * 0.35,
    vy: -Math.random() * 0.4 - 0.1,
    color: colors[Math.floor(Math.random() * colors.length)]
  }));

  window.addEventListener("resize", () => {
    w = canvas.width = canvas.offsetWidth;
    h = canvas.height = canvas.offsetHeight;
  });

  function render() {
    ctx.clearRect(0, 0, w, h);
    for (const p of particles) {
      p.x += p.vx;
      p.y += p.vy;
      if (p.y < -10) p.y = h + 10;
      if (p.x < -10) p.x = w + 10;
      if (p.x > w + 10) p.x = -10;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      ctx.fillStyle = p.color;
      ctx.fill();
    }
    requestAnimationFrame(render);
  }
  render();
}

/* ==========================================================================
   INTERACTIVE CITY MAP CONTROLS
   ========================================================================== */
function selectMapLocation(serverId) {
  const srv = cityServers.find((s) => s.id === serverId);
  if (!srv) return;
  activeServer = srv;

  // Update active pin styles
  document.querySelectorAll("[data-map-pin]").forEach((el) => {
    el.classList.toggle("is-active", el.getAttribute("data-map-pin") === serverId);
  });

  // Update tab styles
  document.querySelectorAll("[data-map-tab]").forEach((el) => {
    const isSel = el.getAttribute("data-map-tab") === serverId;
    el.className = `map-tab-btn px-3.5 py-2 rounded-xl text-xs font-bold border transition ${
      isSel
        ? "bg-[#FF3E9D]/20 border-[#FF3E9D] text-white"
        : "bg-[#10152A] border-white/15 text-[#9297A8] hover:text-white"
    }`;
  });

  // Animate panel swap
  const panel = document.getElementById("map-info-panel");
  if (panel) {
    panel.style.opacity = "0.65";
    setTimeout(() => {
      document.getElementById("panel-image").src = srv.image || "/static/images/malibu-club.jpg";
      document.getElementById("panel-image").alt = srv.venue_name;
      document.getElementById("panel-status").innerText = (srv.status || "online").toUpperCase();
      document.getElementById("panel-zone").innerText = srv.city_zone || "";
      document.getElementById("panel-venue").innerText = srv.venue_name || "";
      document.getElementById("panel-icon").innerText = srv.game_icon || "🎮";
      document.getElementById("panel-game").innerText = srv.game || "";
      document.getElementById("panel-name").innerText = srv.name || "";
      document.getElementById("panel-desc").innerText = srv.description || "";
      document.getElementById("panel-players").innerText = `${srv.players} / ${srv.max_players}`;
      document.getElementById("panel-ping").innerText = srv.ping || "20ms";
      const ipDisplay = srv.port && srv.port !== "25565" ? `${srv.ip}:${srv.port}` : srv.ip;
      document.getElementById("panel-ip").innerText = ipDisplay;
      panel.style.opacity = "1";
    }, 120);
  }
}

function copyCurrentPanelIP() {
  if (!activeServer) return;
  const full = activeServer.port && activeServer.port !== "25565" ? `${activeServer.ip}:${activeServer.port}` : activeServer.ip;
  copyToClipboard(full);
}

function joinFromPanel() {
  if (!activeServer) return;
  openJoinGuide(activeServer.venue_name, activeServer.ip);
}

function openJoinGuide(venueName, ip) {
  copyToClipboard(ip, `آدرس ${venueName} (${ip}) کپی شد! راهنمای اتصال در بیلبورد نمایش داده شد.`);
  const billboard = document.getElementById("billboard");
  if (billboard) {
    billboard.scrollIntoView({ behavior: "smooth" });
  }
}

/* ==========================================================================
   MOBILE DRAWER, CLIPBOARD & TOAST
   ========================================================================== */
function toggleMobileMenu() {
  const drawer = document.getElementById("mobile-drawer");
  const btn = document.getElementById("mobile-menu-btn");
  if (!drawer || !btn) return;
  const isHidden = drawer.classList.contains("hidden");
  drawer.classList.toggle("hidden");
  btn.setAttribute("aria-expanded", String(isHidden));
}

function copyToClipboard(text, customMessage) {
  const msg = customMessage || `آی‌پی سرور (${text}) با موفقیت کپی شد!`;
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(text).then(() => showToast(msg)).catch(() => showToast(`آی‌پی: ${text}`));
  } else {
    showToast(`آی‌پی: ${text}`);
  }
}

let toastTimer = null;
function showToast(message, icon = "✅") {
  const toast = document.getElementById("toast");
  const msgEl = document.getElementById("toast-message");
  const iconEl = document.getElementById("toast-icon");
  if (!toast || !msgEl || !iconEl) return;

  msgEl.innerText = message;
  iconEl.innerText = icon;
  toast.classList.remove("hidden");

  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    toast.classList.add("hidden");
  }, 3800);
}

/* ==========================================================================
   UNDERGROUND HEIST CONTRACT REGISTRATION MODAL
   ========================================================================== */
function openRegisterModal(eventId, eventTitle) {
  document.getElementById("modal-event-id").value = eventId;
  document.getElementById("modal-event-title").innerText = eventTitle;
  document.getElementById("modal-error").classList.add("hidden");
  document.getElementById("modal-form-state").classList.remove("hidden");
  document.getElementById("modal-accepted-state").classList.add("hidden");
  document.getElementById("register-form").reset();
  document.getElementById("modal-event-id").value = eventId;
  const btn = document.getElementById("modal-submit-btn");
  btn.disabled = false;
  btn.innerText = "تایید و امضای قرارداد (رایگان) ✍️";
  document.getElementById("register-modal").classList.remove("hidden");
}

function closeRegisterModal(shouldReload = false) {
  document.getElementById("register-modal").classList.add("hidden");
  if (shouldReload) {
    window.location.reload();
  }
}

async function handleRegister(event) {
  event.preventDefault();
  const eventId = document.getElementById("modal-event-id").value;
  const name = document.getElementById("reg-name").value.trim();
  const gamertag = document.getElementById("reg-gamertag").value.trim();
  const discord = document.getElementById("reg-discord").value.trim();
  const phone = document.getElementById("reg-phone").value.trim();
  const btn = document.getElementById("modal-submit-btn");
  const errBox = document.getElementById("modal-error");

  errBox.classList.add("hidden");
  btn.disabled = true;
  btn.innerText = "در حال ثبت قرارداد...";

  try {
    const res = await fetch("/api/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        event_id: eventId,
        player_name: name,
        gamertag: gamertag,
        discord: discord,
        phone: phone
      })
    });

    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.detail || "خطا در ثبت‌نام.");
    }

    document.getElementById("modal-form-state").classList.add("hidden");
    document.getElementById("modal-success-msg").innerText =
      data.message || "قرارداد با موفقیت تایید شد! منتظر شما در دیسکورد هستیم.";
    document.getElementById("modal-accepted-state").classList.remove("hidden");
  } catch (err) {
    errBox.innerText = err.message;
    errBox.classList.remove("hidden");
    btn.disabled = false;
    btn.innerText = "تلاش مجدد تایید قرارداد";
  }
}

/* ==========================================================================
   LIVE CITY TELEMETRY SYNC (/api/status)
   ========================================================================== */
async function refreshServers() {
  const icon = document.getElementById("refresh-icon");
  if (icon) icon.classList.add("animate-spin");

  try {
    const res = await fetch("/api/status");
    const data = await res.json();
    if (data.total_players !== undefined) {
      ["hero-players-count", "nav-players-count"].forEach((id) => {
        const el = document.getElementById(id);
        if (el) el.innerText = data.total_players;
      });
    }
    if (data.active_servers !== undefined) {
      const sEl = document.getElementById("hero-servers-count");
      if (sEl) sEl.innerText = data.active_servers;
    }
    if (data.total_events !== undefined) {
      const eEl = document.getElementById("hero-events-count");
      if (eEl) eEl.innerText = data.total_events;
    }
    if (Array.isArray(data.servers) && data.servers.length > 0) {
      cityServers = data.servers;
      if (activeServer) selectMapLocation(activeServer.id);
    }
    showToast("اطلاعات زنده شهر از سرور دریافت شد.");
  } catch (e) {
    showToast("خطا در برقراری ارتباط با رادار شهر", "⚠️");
  } finally {
    if (icon) icon.classList.remove("animate-spin");
  }
}
