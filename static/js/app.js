/* ==========================================================================
   PATOGH GAME — MODULAR FRONTEND CONTROLLER
   ========================================================================== */

let platformServers = [];
let activeConnectIP = "";

document.addEventListener("DOMContentLoaded", () => {
  try {
    const raw = document.getElementById("platform-servers-data");
    if (raw) {
      platformServers = JSON.parse(raw.textContent);
    }
  } catch (e) {
    console.warn("Could not parse servers JSON", e);
  }

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      closeQuickSearch();
      closeConnectModal();
      closeRegisterModal(false);
    }
  });
});

/* Featured Hero Switcher */
function selectHeroFeature(key) {
  if (typeof HERO_FEATURES === "undefined" || !HERO_FEATURES[key]) return;
  const item = HERO_FEATURES[key];

  const img = document.getElementById("hero-stage-img");
  const title = document.getElementById("hero-title");
  const desc = document.getElementById("hero-desc");
  const meta = document.getElementById("hero-meta-badge");
  const primary = document.getElementById("hero-primary-cta");
  const arrow = document.getElementById("hero-secondary-arrow");

  if (img && img.getAttribute("src") !== item.image) {
    img.style.opacity = "0.25";
    setTimeout(() => {
      img.src = item.image;
      img.alt = item.title;
      img.style.opacity = "1";
    }, 160);
  }

  if (title) title.innerText = item.title;
  if (desc) desc.innerText = item.desc;
  if (meta) meta.innerText = item.meta;
  if (primary) {
    primary.innerText = item.ctaText;
    primary.setAttribute("href", item.ctaHref);
  }
  if (arrow) {
    arrow.setAttribute("href", item.arrowHref);
  }

  document.querySelectorAll("[data-hero-switch]").forEach((btn) => {
    btn.classList.toggle("is-active", btn.getAttribute("data-hero-switch") === key);
  });
}

/* Homepage, Directory & Events Game Filters */
function filterHomeServers(slug) {
  updateFilterButtons("[data-srv-filter]", slug, "bg-[#3264F5] text-white font-medium", "text-[#A0A0A5] hover:text-white");
  document.querySelectorAll("#home-servers-grid [data-server-game]").forEach((card) => {
    const show = slug === "all" || card.getAttribute("data-server-game") === slug;
    card.classList.toggle("hidden", !show);
  });
}

function filterDirectory(slug) {
  updateFilterButtons("[data-dir-filter]", slug, "bg-[#3264F5] text-white font-semibold", "bg-[#1E1E20] border border-[#2A2A2D] text-[#A0A0A5] hover:text-white font-medium");
  document.querySelectorAll("#directory-grid [data-dir-item]").forEach((card) => {
    const show = slug === "all" || card.getAttribute("data-dir-item") === slug;
    card.classList.toggle("hidden", !show);
  });
}

function filterEvents(slug) {
  updateFilterButtons("[data-ev-filter]", slug, "bg-[#3264F5] text-white font-semibold", "bg-[#1E1E20] border border-[#2A2A2D] text-[#A0A0A5] hover:text-white font-medium");
  document.querySelectorAll("[data-event-game]").forEach((card) => {
    const show = slug === "all" || card.getAttribute("data-event-game") === slug;
    card.classList.toggle("hidden", !show);
  });
}

function updateFilterButtons(selector, activeVal, activeCls, inactiveCls) {
  const activeTokens = activeCls.split(" ");
  const inactiveTokens = inactiveCls.split(" ");
  document.querySelectorAll(selector).forEach((btn) => {
    const isSel = btn.getAttribute(selector.replace(/[\[\]]/g, "")) === activeVal;
    btn.classList.remove(...activeTokens, ...inactiveTokens);
    btn.classList.add(...(isSel ? activeTokens : inactiveTokens));
  });
}

/* Quick Search Modal */
function openQuickSearch() {
  const modal = document.getElementById("search-modal");
  const input = document.getElementById("global-search-input");
  if (!modal) return;
  modal.classList.remove("hidden");
  filterGlobalSearch("");
  if (input) {
    input.value = "";
    setTimeout(() => input.focus(), 40);
  }
}

function closeQuickSearch() {
  const modal = document.getElementById("search-modal");
  if (modal) modal.classList.add("hidden");
}

function filterGlobalSearch(query) {
  const container = document.getElementById("global-search-results");
  if (!container) return;
  const q = (query || "").trim().toLowerCase();
  const matches = platformServers.filter((s) =>
    !q ||
    (s.name || "").toLowerCase().includes(q) ||
    (s.game || "").toLowerCase().includes(q) ||
    (s.ip || "").toLowerCase().includes(q)
  );

  if (matches.length === 0) {
    container.innerHTML = `<div class="p-4 text-center text-xs text-[#717178]">نتیجه‌ای یافت نشد.</div>`;
    return;
  }

  container.innerHTML = matches
    .map((s) => {
      const addr = s.port && s.port !== "25565" ? `${s.ip}:${s.port}` : s.ip;
      return `
        <button type="button"
                onclick="closeQuickSearch(); openConnectModal('${escapeAttr(s.name)}', '${escapeAttr(addr)}', '${escapeAttr(s.ping)} • ${escapeAttr(s.version)}')"
                class="w-full p-3 rounded-xl bg-[#252527] hover:bg-[#303136] border border-[#2A2A2D] flex items-center justify-between gap-3 text-right transition cursor-pointer">
          <div class="flex items-center gap-3 min-w-0">
            <img src="${s.thumb || s.image}" alt="" class="w-9 h-9 rounded-lg object-cover shrink-0">
            <div class="min-w-0">
              <div class="text-xs font-semibold text-[#EEEEF0] truncate">${s.name}</div>
              <div class="text-[11px] text-[#A0A0A5] ltr-code truncate">${addr}</div>
            </div>
          </div>
          <span class="pg-pill ltr-num">${s.ping}</span>
        </button>`;
    })
    .join("");
}

function escapeAttr(val) {
  return String(val || "").replace(/'/g, "\\'");
}

/* Quick Connect Guide Modal */
function openConnectModal(name, ip, meta) {
  activeConnectIP = ip;
  const modal = document.getElementById("connect-modal");
  if (!modal) return;
  document.getElementById("conn-server-name").innerText = name;
  document.getElementById("conn-server-ip").innerText = ip;
  document.getElementById("conn-server-meta").innerText = meta || "";
  modal.classList.remove("hidden");
}

function closeConnectModal() {
  const modal = document.getElementById("connect-modal");
  if (modal) modal.classList.add("hidden");
}

function copyConnectModalIP() {
  if (activeConnectIP) copyToClipboard(activeConnectIP);
}

/* Mobile Menu & Broadcast Strip */
function toggleMobileMenu() {
  const drawer = document.getElementById("mobile-drawer");
  const btn = document.getElementById("mobile-menu-btn");
  if (!drawer || !btn) return;
  const hidden = drawer.classList.contains("hidden");
  drawer.classList.toggle("hidden");
  btn.setAttribute("aria-expanded", String(hidden));
}

function toggleBroadcastBar() {
  const bar = document.getElementById("broadcast-strip");
  if (bar) bar.classList.toggle("hidden");
}

/* Clipboard & Toast */
function copyToClipboard(text, customMessage) {
  const msg = customMessage || `آدرس سرور (${text}) کپی شد.`;
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(text).then(() => showToast(msg)).catch(() => showToast(`آدرس: ${text}`));
  } else {
    showToast(`آدرس: ${text}`);
  }
}

let toastTimer = null;
function showToast(message, icon = "✓") {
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
  }, 3400);
}

/* Event Registration Modal (/api/register) */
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
  btn.innerText = "تایید و ثبت‌نام در رویداد";
  document.getElementById("register-modal").classList.remove("hidden");
}

function closeRegisterModal(shouldReload = false) {
  const modal = document.getElementById("register-modal");
  if (modal) modal.classList.add("hidden");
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
  btn.innerText = "در حال ثبت اطلاعات...";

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
      data.message || "ثبت‌نام با موفقیت انجام شد.";
    document.getElementById("modal-accepted-state").classList.remove("hidden");
  } catch (err) {
    errBox.innerText = err.message;
    errBox.classList.remove("hidden");
    btn.disabled = false;
    btn.innerText = "تلاش مجدد";
  }
}

/* Live Telemetry Sync (/api/status) */
async function refreshServers() {
  try {
    const res = await fetch("/api/status");
    const data = await res.json();
    if (data.total_players !== undefined) {
      const el = document.getElementById("nav-players-count");
      if (el) el.innerText = data.total_players;
    }
    if (Array.isArray(data.servers)) {
      platformServers = data.servers;
    }
    showToast("وضعیت زنده سرورها به‌روزرسانی شد.");
  } catch (e) {
    showToast("خطا در دریافت وضعیت زنده سرورها", "!");
  }
}

/* Proposed Custom Server Configurator Preview (/servers) */
function updateBuilderPreview() {
  const gameSel = document.getElementById("preview-game-select");
  const tierSel = document.getElementById("preview-tier-select");
  const gameOut = document.getElementById("preview-game-out");
  const tierOut = document.getElementById("preview-tier-out");
  if (gameSel && gameOut) gameOut.innerText = gameSel.value;
  if (tierSel && tierOut) tierOut.innerText = tierSel.value;
}
