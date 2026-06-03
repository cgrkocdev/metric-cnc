/**
 * Metric CNC — site etkileşimleri
 */
(function () {
  "use strict";

  const header = document.getElementById("header");
  const nav = document.getElementById("nav");
  const menuToggle = document.getElementById("menuToggle");
  const yearEl = document.getElementById("year");
  const contactForm = document.getElementById("contactForm");
  const formStatus = document.getElementById("formStatus");
  const lightbox = document.getElementById("lightbox");
  const lightboxImg = document.getElementById("lightboxImg");
  const gallery = document.getElementById("gallery");

  if (yearEl) yearEl.textContent = String(new Date().getFullYear());

  /* Lazy video — dosya yoksa 404 üretme */
  function loadVideo(video) {
    var src = video.dataset.src;
    if (!src || video.querySelector("source") || video.dataset.loaded === "1") return;

    fetch(src, { method: "HEAD" })
      .then(function (res) {
        if (!res.ok) {
          video.classList.add("video-missing");
          return;
        }
        var source = document.createElement("source");
        source.src = src;
        source.type = "video/mp4";
        video.appendChild(source);
        video.dataset.loaded = "1";
        video.load();
        if (video.classList.contains("hero-video")) {
          video.play().catch(function () {});
        }
      })
      .catch(function () {
        video.classList.add("video-missing");
      });
  }

  document.querySelectorAll("video[data-src]").forEach(function (video) {
    if (video.classList.contains("hero-video")) {
      loadVideo(video);
      return;
    }
    var observer = new IntersectionObserver(
      function (entries, obs) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            loadVideo(video);
            obs.disconnect();
          }
        });
      },
      { rootMargin: "120px" }
    );
    observer.observe(video);
  });

  /* Header scroll */
  function onScroll() {
    if (!header) return;
    header.classList.toggle("is-scrolled", window.scrollY > 40);
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* Mobil menü */
  if (menuToggle && nav) {
    menuToggle.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      menuToggle.setAttribute("aria-expanded", String(open));
      document.body.style.overflow = open ? "hidden" : "";
    });
    nav.querySelectorAll("a").forEach(function (link) {
      link.addEventListener("click", function () {
        nav.classList.remove("is-open");
        menuToggle.setAttribute("aria-expanded", "false");
        document.body.style.overflow = "";
      });
    });
  }

  /* Scroll reveal */
  var revealEls = document.querySelectorAll(".reveal");
  if (revealEls.length && "IntersectionObserver" in window) {
    var revealObs = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            revealObs.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: "0px 0px -40px 0px" }
    );
    revealEls.forEach(function (el) {
      revealObs.observe(el);
    });
  } else {
    revealEls.forEach(function (el) {
      el.classList.add("is-visible");
    });
  }

  /* Galeri lightbox */
  var galleryImages = [];
  var currentIndex = 0;

  if (gallery) {
    galleryImages = Array.from(gallery.querySelectorAll(".gallery-item img")).map(function (img) {
      return { src: img.src, alt: img.alt };
    });

    gallery.addEventListener("click", function (e) {
      var btn = e.target.closest(".gallery-item");
      if (!btn) return;
      currentIndex = Number(btn.dataset.index) || 0;
      openLightbox();
    });
  }

  function openLightbox() {
    if (!lightbox || !lightboxImg || !galleryImages.length) return;
    var item = galleryImages[currentIndex];
    lightboxImg.src = item.src;
    lightboxImg.alt = item.alt;
    lightbox.hidden = false;
    document.body.style.overflow = "hidden";
  }

  function closeLightbox() {
    if (!lightbox) return;
    lightbox.hidden = true;
    lightboxImg.removeAttribute("src");
    document.body.style.overflow = "";
  }

  function showNext(delta) {
    currentIndex = (currentIndex + delta + galleryImages.length) % galleryImages.length;
    var item = galleryImages[currentIndex];
    lightboxImg.src = item.src;
    lightboxImg.alt = item.alt;
  }

  document.getElementById("lightboxClose")?.addEventListener("click", closeLightbox);
  document.getElementById("lightboxPrev")?.addEventListener("click", function () {
    showNext(-1);
  });
  document.getElementById("lightboxNext")?.addEventListener("click", function () {
    showNext(1);
  });

  lightbox?.addEventListener("click", function (e) {
    if (e.target === lightbox) closeLightbox();
  });

  document.addEventListener("keydown", function (e) {
    if (lightbox?.hidden) return;
    if (e.key === "Escape") closeLightbox();
    if (e.key === "ArrowLeft") showNext(-1);
    if (e.key === "ArrowRight") showNext(1);
  });

  /* Form doğrulama (FormSubmit yedek) */
  if (contactForm && formStatus) {
    contactForm.addEventListener("submit", function (e) {
      var honey = contactForm.querySelector('[name="_honey"]');
      if (honey && honey.value) {
        e.preventDefault();
        return;
      }
      if (!contactForm.checkValidity()) {
        e.preventDefault();
        formStatus.textContent = "Lütfen tüm zorunlu alanları doldurun.";
        formStatus.className = "form-status is-error";
        return;
      }
      formStatus.textContent = "Gönderiliyor…";
      formStatus.className = "form-status";
    });
  }

  document.querySelectorAll("video").forEach(function (video) {
    video.addEventListener("error", function () {
      video.classList.add("video-missing");
    });
  });
})();
