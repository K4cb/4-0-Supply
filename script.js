/* Starfield background */
(function initStarfield() {
  const canvas = document.getElementById("starfield");
  if (!canvas) return;

  const ctx = canvas.getContext("2d");
  let stars = [];
  let w = 0;
  let h = 0;

  function resize() {
    w = canvas.width = window.innerWidth;
    h = canvas.height = window.innerHeight;
    stars = Array.from({ length: Math.floor((w * h) / 9000) }, () => ({
      x: Math.random() * w,
      y: Math.random() * h,
      z: Math.random() * 1.5 + 0.2,
      r: Math.random() * 1.4 + 0.3,
    }));
  }

  function draw() {
    ctx.fillStyle = "#000";
    ctx.fillRect(0, 0, w, h);
    for (const star of stars) {
      star.y += star.z * 0.15;
      if (star.y > h) {
        star.y = 0;
        star.x = Math.random() * w;
      }
      ctx.beginPath();
      ctx.arc(star.x, star.y, star.r, 0, Math.PI * 2);
      ctx.fillStyle = `rgba(0, 255, 204, ${0.3 + star.z * 0.4})`;
      ctx.fill();
    }
    requestAnimationFrame(draw);
  }

  window.addEventListener("resize", resize);
  resize();
  draw();
})();

const CATEGORY_LABELS = {
  flower: "Flower",
  disposable: "Disposables",
  wax: "Wax",
  gummies: "Gummies",
  mushrooms: "Mushrooms",
  prerolls: "Prerolls",
  other: "Other",
};

/* Product filtering */
(function initFilters() {
  const search = document.getElementById("product-search");
  const tabs = document.querySelectorAll(".category-tab");
  const cards = document.querySelectorAll(".product-card");
  const countEl = document.getElementById("product-count");
  const emptyState = document.getElementById("empty-state");
  let activeCategory = "all";

  function applyFilters() {
    const query = (search?.value || "").trim().toLowerCase();
    let visible = 0;

    cards.forEach((card) => {
      const category = card.dataset.category || "";
      const title = (card.dataset.title || "").toLowerCase();
      const description = (card.dataset.description || "").toLowerCase();
      const matchesCategory = activeCategory === "all" || category === activeCategory;
      const matchesSearch = !query || title.includes(query) || description.includes(query);
      const show = matchesCategory && matchesSearch;
      card.style.display = show ? "" : "none";
      if (show) visible += 1;
    });

    if (countEl) {
      const label = activeCategory === "all" ? "products" : CATEGORY_LABELS[activeCategory] || activeCategory;
      countEl.textContent = `${visible} ${label.toLowerCase()} shown`;
    }
    if (emptyState) emptyState.hidden = visible > 0;
  }

  tabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      tabs.forEach((t) => t.classList.remove("active"));
      tab.classList.add("active");
      activeCategory = tab.dataset.category || "all";
      applyFilters();
    });
  });

  search?.addEventListener("input", applyFilters);
  applyFilters();
})();

/* Card hover video + modal */
(function initProducts() {
  const modal = document.getElementById("product-modal");
  const modalImage = document.getElementById("modal-image");
  const modalVideo = document.getElementById("modal-video");
  const modalCategory = document.getElementById("modal-category");
  const modalTitle = document.getElementById("modal-title");
  const modalDescription = document.getElementById("modal-description");
  const modalPrice = document.getElementById("modal-price");
  const closeBtn = document.querySelector(".modal-close");
  const cards = document.querySelectorAll(".product-card");

  function stopAllVideos() {
    document.querySelectorAll(".product-video").forEach((video) => {
      video.pause();
      video.currentTime = 0;
    });
    cards.forEach((card) => card.classList.remove("video-playing"));
  }

  function playCardVideo(card, video, media) {
    if (video && media) {
      card.classList.add("video-playing");
      video.play().catch(() => {});
    }
  }

  function stopCardVideo(card, video) {
    if (video) {
      video.pause();
      video.currentTime = 0;
      card.classList.remove("video-playing");
    }
  }

  function setModalVideo(media) {
    modalVideo.innerHTML = "";
    if (!media) {
      modalVideo.hidden = true;
      return;
    }
    const ext = media.split(".").pop()?.toLowerCase();
    const mime = ext === "mov" ? "video/quicktime" : "video/mp4";
    const source = document.createElement("source");
    source.src = media;
    source.type = mime;
    modalVideo.appendChild(source);
    modalVideo.hidden = false;
    modalVideo.load();
  }

  cards.forEach((card) => {
    const video = card.querySelector(".product-video");
    const media = card.dataset.media;

    if (video && media && !video.querySelector("source")) {
      const ext = media.split(".").pop()?.toLowerCase();
      const mime = ext === "mov" ? "video/quicktime" : "video/mp4";
      const source = document.createElement("source");
      source.src = media;
      source.type = mime;
      video.appendChild(source);
    }

    card.addEventListener("mouseenter", () => playCardVideo(card, video, media));
    card.addEventListener("mouseleave", () => stopCardVideo(card, video));
    card.addEventListener("touchstart", () => playCardVideo(card, video, media), { passive: true });

    card.addEventListener("click", () => {
      const category = card.dataset.category || "";
      modalCategory.textContent = CATEGORY_LABELS[category] || category;
      modalTitle.textContent = card.dataset.title || "";
      modalDescription.innerHTML = card.dataset.description || "";
      modalPrice.innerHTML = card.dataset.price || "";

      if (modalImage) {
        modalImage.src = card.dataset.image || "";
        modalImage.alt = card.dataset.title || "Product";
        modalImage.hidden = !!media;
      }

      if (media) {
        setModalVideo(media);
        modal.classList.add("active");
        document.body.style.overflow = "hidden";
        modalVideo?.play().catch(() => {});
      } else {
        if (modalVideo) {
          modalVideo.hidden = true;
          modalVideo.pause();
          modalVideo.innerHTML = "";
        }
        modal.classList.add("active");
        document.body.style.overflow = "hidden";
      }
    });
  });

  function closeModal() {
    modal.classList.remove("active");
    document.body.style.overflow = "";
    if (modalVideo) {
      modalVideo.pause();
      modalVideo.innerHTML = "";
      modalVideo.hidden = true;
    }
    stopAllVideos();
  }

  closeBtn?.addEventListener("click", closeModal);
  modal?.addEventListener("click", (e) => {
    if (e.target === modal) closeModal();
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeModal();
  });
})();
