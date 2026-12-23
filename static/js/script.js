// ============================================================
// Frame & Focus - Public Website JavaScript
// Handles: navbar scroll, mobile menu, live category filtering
//          & search from backend API, photo lightbox modal,
//          and contact form submission.
// ============================================================

document.addEventListener("DOMContentLoaded", function () {
  // 1. Navbar frosted white background on scroll
  const navbar = document.getElementById("navbar");
  window.addEventListener("scroll", function () {
    if (window.scrollY > 50) {
      navbar.classList.add("scrolled");
    } else {
      navbar.classList.remove("scrolled");
    }
  });

  // 2. Mobile menu toggle
  const menuToggle = document.getElementById("menuToggle");
  const navLinks = document.getElementById("navLinks");
  if (menuToggle && navLinks) {
    menuToggle.addEventListener("click", function () {
      navLinks.classList.toggle("open");
    });

    navLinks.querySelectorAll("a").forEach(function (link) {
      link.addEventListener("click", function () {
        navLinks.classList.remove("open");
      });
    });
  }

  // 3. Live Gallery Filtering & Search (calls Python backend -> MySQL database)
  const galleryGrid = document.getElementById("galleryGrid");
  const filterButtons = document.querySelectorAll(".filter-btn");
  const categoryCards = document.querySelectorAll(".category-card");
  const searchInput = document.getElementById("searchInput");

  let activeCategory = "all";
  let searchTimer = null;

  // Safely escape HTML before inserting text
  function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text || "";
    return div.innerHTML;
  }

  async function loadPhotos() {
    if (!galleryGrid) return;

    const query = new URLSearchParams();
    if (activeCategory && activeCategory !== "all") {
      query.set("category", activeCategory);
    }
    if (searchInput && searchInput.value.trim() !== "") {
      query.set("search", searchInput.value.trim());
    }

    try {
      const response = await fetch("/api/photos?" + query.toString());
      const photos = await response.json();
      renderPhotos(photos);
    } catch (err) {
      console.error("Could not load photos:", err);
      galleryGrid.innerHTML =
        '<div class="empty-state">Unable to load photographs right now. Please try again.</div>';
    }
  }

  function buildPhotoCardHtml(photo, showCategoryTag) {
    const imageUrl = "/static/uploads/" + encodeURIComponent(photo.filename);
    const locationText = photo.location ? " • " + escapeHtml(photo.location) : "";
    const tagHtml = showCategoryTag
      ? `<span class="photo-category-tag">${escapeHtml(photo.category_name)}</span>`
      : "";
    return `
      <article class="photo-card"
        data-image="${imageUrl}"
        data-title="${escapeHtml(photo.title)}"
        data-category="${escapeHtml(photo.category_name)}"
        data-photographer="${escapeHtml(photo.photographer)}"
        data-location="${escapeHtml(photo.location)}"
        data-date="${escapeHtml((photo.uploaded_at || "").slice(0, 10))}"
        data-description="${escapeHtml(photo.description)}">
        <div class="photo-thumb-wrap">
          <img src="${imageUrl}" alt="${escapeHtml(photo.title)}" loading="lazy" />
          ${tagHtml}
        </div>
        <div class="photo-info">
          <h3>${escapeHtml(photo.title)}</h3>
          <p class="photo-meta">By ${escapeHtml(photo.photographer)}${locationText}</p>
        </div>
      </article>
    `;
  }

  function renderPhotos(photos) {
    const galleryCount = document.getElementById("galleryCount");
    const isSearching = searchInput && searchInput.value.trim() !== "";
    if (galleryCount) {
      galleryCount.textContent =
        "Showing " + photos.length + " photograph" + (photos.length === 1 ? "" : "s");
    }

    if (!photos.length) {
      galleryGrid.innerHTML =
        '<div class="empty-state"><h3>No photographs here yet</h3><p>Try another category, or upload a new photo from the Admin Dashboard.</p></div>';
      return;
    }

    // When showing "All Photos" without a search term, group cleanly by category
    if (activeCategory === "all" && !isSearching) {
      const groups = [];
      const groupMap = {};

      // Preserve category order shown in the category cards
      document.querySelectorAll(".category-card").forEach(function (card) {
        const catId = card.dataset.category;
        const nameEl = card.querySelector("h3");
        const descEl = card.querySelector("p");
        const group = {
          id: String(catId),
          name: nameEl ? nameEl.textContent.trim() : "",
          description: descEl ? descEl.textContent.trim() : "",
          photos: [],
        };
        groups.push(group);
        groupMap[group.id] = group;
      });

      photos.forEach(function (photo) {
        const key = String(photo.category_id);
        if (!groupMap[key]) {
          groupMap[key] = {
            id: key,
            name: photo.category_name,
            description: "A collection of saved moments.",
            photos: [],
          };
          groups.push(groupMap[key]);
        }
        groupMap[key].photos.push(photo);
      });

      galleryGrid.innerHTML = groups
        .filter(function (g) {
          return g.photos.length > 0;
        })
        .map(function (g) {
          const countLabel = g.photos.length + " photo" + (g.photos.length === 1 ? "" : "s");
          return `
            <div class="gallery-group">
              <div class="gallery-group-header">
                <div>
                  <h3>${escapeHtml(g.name)}</h3>
                  <p>${escapeHtml(g.description)}</p>
                </div>
                <span class="count-badge">${countLabel}</span>
              </div>
              <div class="gallery-grid">
                ${g.photos.map(function (p) { return buildPhotoCardHtml(p, false); }).join("")}
              </div>
            </div>
          `;
        })
        .join("");
    } else {
      // Filtered to a single category or search query -> clean flat balanced grid
      galleryGrid.innerHTML =
        '<div class="gallery-grid">' +
        photos.map(function (p) { return buildPhotoCardHtml(p, isSearching); }).join("") +
        "</div>";
    }

    attachCardClickEvents();
  }

  function setActiveCategoryButton(catId) {
    filterButtons.forEach(function (btn) {
      if (btn.dataset.category === String(catId)) {
        btn.classList.add("active");
      } else {
        btn.classList.remove("active");
      }
    });
  }

  filterButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      activeCategory = btn.dataset.category;
      setActiveCategoryButton(activeCategory);
      loadPhotos();
    });
  });

  // Clicking a category card scrolls smoothly to the gallery and filters it
  categoryCards.forEach(function (card) {
    card.addEventListener("click", function () {
      activeCategory = card.dataset.category;
      setActiveCategoryButton(activeCategory);
      loadPhotos();
      const gallerySection = document.getElementById("gallery");
      if (gallerySection) {
        gallerySection.scrollIntoView({ behavior: "smooth" });
      }
    });
  });

  // Short delay on search input so we don't send a request on every single keypress
  if (searchInput) {
    searchInput.addEventListener("input", function () {
      clearTimeout(searchTimer);
      searchTimer = setTimeout(loadPhotos, 250);
    });
  }

  // 4. Lightbox modal for viewing a full photo
  const lightbox = document.getElementById("lightbox");
  const lightboxClose = document.getElementById("lightboxClose");
  const lightboxImg = document.getElementById("lightboxImg");
  const lightboxCategory = document.getElementById("lightboxCategory");
  const lightboxTitle = document.getElementById("lightboxTitle");
  const lightboxPhotographer = document.getElementById("lightboxPhotographer");
  const lightboxLocation = document.getElementById("lightboxLocation");
  const lightboxDate = document.getElementById("lightboxDate");

  function openLightbox(card) {
    lightboxImg.src = card.dataset.image;
    lightboxImg.alt = card.dataset.title;
    lightboxCategory.textContent = card.dataset.category;
    lightboxTitle.textContent = card.dataset.title;
    lightboxPhotographer.textContent = card.dataset.photographer || "Adya Sharma";
    lightboxLocation.textContent = card.dataset.location || "India";
    lightboxDate.textContent = card.dataset.date || "";
    lightbox.classList.add("open");
    document.body.style.overflow = "hidden";
  }

  function closeLightbox() {
    lightbox.classList.remove("open");
    document.body.style.overflow = "";
  }

  function attachCardClickEvents() {
    document.querySelectorAll(".photo-card").forEach(function (card) {
      card.addEventListener("click", function () {
        openLightbox(card);
      });
    });
  }

  attachCardClickEvents();

  if (lightboxClose) {
    lightboxClose.addEventListener("click", closeLightbox);
  }
  if (lightbox) {
    lightbox.addEventListener("click", function (event) {
      if (event.target === lightbox) {
        closeLightbox();
      }
    });
  }
  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && lightbox && lightbox.classList.contains("open")) {
      closeLightbox();
    }
  });

  // 5. Contact form submission (saves message into MySQL via Python backend)
  const contactForm = document.getElementById("contactForm");
  const formStatus = document.getElementById("formStatus");

  if (contactForm && formStatus) {
    contactForm.addEventListener("submit", async function (event) {
      event.preventDefault();

      const payload = {
        name: document.getElementById("contactName").value.trim(),
        email: document.getElementById("contactEmail").value.trim(),
        subject: document.getElementById("contactSubject").value.trim(),
        message: document.getElementById("contactMessage").value.trim(),
      };

      formStatus.className = "form-status";
      formStatus.textContent = "Sending your message...";
      formStatus.style.display = "block";

      try {
        const response = await fetch("/api/contact", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const result = await response.json();

        if (response.ok && result.success) {
          formStatus.className = "form-status success";
          formStatus.textContent = result.message;
          contactForm.reset();
        } else {
          formStatus.className = "form-status error";
          formStatus.textContent = result.message || "Please fill in all required fields.";
        }
      } catch (err) {
        console.error("Contact form error:", err);
        formStatus.className = "form-status error";
        formStatus.textContent = "Could not send message. Please make sure the server is running.";
      }
    });
  }
});
