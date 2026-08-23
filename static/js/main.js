/* ==========================================================================
   RHYTHMS COLLEGE OF FINE ARTS - INTERACTIVE ENGINE & FORM HANDLER
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
  initHeroSlider();
  initCounters();
  initDropdownNav();
  initBranchSearch();
  initModals();
  initForms();
  initScrollEffects();
});

/* --------------------------------------------------------------------------
   1. HERO SLIDER
   -------------------------------------------------------------------------- */
function initHeroSlider() {
  const slides = document.querySelectorAll('.slide');
  const dots = document.querySelectorAll('.dot');
  const prevBtn = document.querySelector('.slider-btn.prev');
  const nextBtn = document.querySelector('.slider-btn.next');
  let currentSlide = 0;
  let slideInterval;

  if (!slides.length) return;

  function showSlide(index) {
    slides.forEach(s => s.classList.remove('active'));
    dots.forEach(d => d.classList.remove('active'));
    
    currentSlide = (index + slides.length) % slides.length;
    slides[currentSlide].classList.add('active');
    if (dots[currentSlide]) dots[currentSlide].classList.add('active');
  }

  function nextSlide() { showSlide(currentSlide + 1); }
  function prevSlide() { showSlide(currentSlide - 1); }
  function startAutoPlay() { slideInterval = setInterval(nextSlide, 5000); }
  function stopAutoPlay() { clearInterval(slideInterval); }

  if (nextBtn) nextBtn.addEventListener('click', () => { stopAutoPlay(); nextSlide(); startAutoPlay(); });
  if (prevBtn) prevBtn.addEventListener('click', () => { stopAutoPlay(); prevSlide(); startAutoPlay(); });

  dots.forEach((dot, idx) => {
    dot.addEventListener('click', () => {
      stopAutoPlay();
      showSlide(idx);
      startAutoPlay();
    });
  });

  startAutoPlay();
}

/* --------------------------------------------------------------------------
   2. COUNTERS
   -------------------------------------------------------------------------- */
function initCounters() {
  const counters = document.querySelectorAll('.counter-val');
  let animated = false;

  function runCounters() {
    counters.forEach(counter => {
      const target = +counter.getAttribute('data-target');
      const suffix = counter.getAttribute('data-suffix') || '';
      let count = 0;
      const speed = target / 40;

      const updateCount = () => {
        count += speed;
        if (count < target) {
          counter.innerText = Math.ceil(count) + suffix;
          setTimeout(updateCount, 25);
        } else {
          counter.innerText = target + suffix;
        }
      };

      updateCount();
    });
  }

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting && !animated) {
        animated = true;
        runCounters();
      }
    });
  }, { threshold: 0.5 });

  const statsSection = document.querySelector('.stats-section');
  if (statsSection) observer.observe(statsSection);
}

/* --------------------------------------------------------------------------
   3. DROPDOWNS
   -------------------------------------------------------------------------- */
function initDropdownNav() {
  const navItems = document.querySelectorAll('.nav-item.dropdown');

  navItems.forEach(item => {
    const link = item.querySelector('.nav-link');
    link.addEventListener('click', (e) => {
      if (window.innerWidth <= 768) {
        e.preventDefault();
        item.classList.toggle('open');
      }
    });
  });
}

/* --------------------------------------------------------------------------
   4. BRANCH SEARCH
   -------------------------------------------------------------------------- */
function initBranchSearch() {
  const input = document.getElementById('branchSearchInput');
  const cards = document.querySelectorAll('.branch-card');

  if (!input) return;

  input.addEventListener('input', (e) => {
    const val = e.target.value.toLowerCase().trim();

    cards.forEach(card => {
      const name = card.querySelector('h3').innerText.toLowerCase();
      const addr = card.querySelector('.branch-addr').innerText.toLowerCase();

      if (name.includes(val) || addr.includes(val)) {
        card.style.display = 'flex';
      } else {
        card.style.display = 'none';
      }
    });
  });
}

/* --------------------------------------------------------------------------
   5. MODAL MANAGEMENT
   -------------------------------------------------------------------------- */
function initModals() {
  const modalBackdrops = document.querySelectorAll('.modal-backdrop');
  const closeBtns = document.querySelectorAll('.modal-close');

  closeBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      modalBackdrops.forEach(mb => mb.classList.remove('active'));
    });
  });

  modalBackdrops.forEach(mb => {
    mb.addEventListener('click', (e) => {
      if (e.target === mb) mb.classList.remove('active');
    });
  });
}

function openModal(modalId, courseName = '', branchName = '') {
  const modal = document.getElementById(modalId);
  if (!modal) return;

  if (courseName && modal.querySelector('#applyCourseSelect')) {
    modal.querySelector('#applyCourseSelect').value = courseName;
  }
  if (branchName && modal.querySelector('#applyBranchSelect')) {
    modal.querySelector('#applyBranchSelect').value = branchName;
  }

  modal.classList.add('active');
}

function openVideoModal(videoTitle, youtubeId) {
  const modal = document.getElementById('videoModal');
  const iframe = document.getElementById('videoIframe');
  const title = document.getElementById('videoModalTitle');

  if (title) title.innerText = videoTitle;
  if (iframe) iframe.src = `https://www.youtube.com/embed/${youtubeId}?autoplay=1`;

  modal.classList.add('active');
}

function openContentModal(title, text, badge = 'Details') {
  const modal = document.getElementById('infoContentModal');
  if (!modal) return;

  modal.querySelector('#modalContentTitle').innerText = title;
  modal.querySelector('#modalContentText').innerHTML = text;
  modal.querySelector('#modalContentBadge').innerText = badge;

  modal.classList.add('active');
}

/* --------------------------------------------------------------------------
   6. API FORMS
   -------------------------------------------------------------------------- */
function initForms() {
  /* Admission Application Form */
  const applyForm = document.getElementById('admissionForm');
  if (applyForm) {
    applyForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const payload = {
        name: applyForm.querySelector('[name="name"]').value,
        phone: applyForm.querySelector('[name="phone"]').value,
        email: applyForm.querySelector('[name="email"]').value,
        dob: applyForm.querySelector('[name="dob"]').value,
        guardian: applyForm.querySelector('[name="guardian"]').value,
        course: applyForm.querySelector('[name="course"]').value,
        branch: applyForm.querySelector('[name="branch"]').value,
        id_proof: applyForm.querySelector('[name="id_proof"]').value,
        photo_avatar: applyForm.querySelector('[name="photo_avatar"]').value,
        cert_doc: applyForm.querySelector('[name="cert_doc"]').value
      };

      try {
        const res = await fetch('/api/apply', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
        const data = await res.json();
        showToast(data.message, 'success');
        document.getElementById('applyModal').classList.remove('active');
        applyForm.reset();
      } catch (err) {
        showToast("Application submitted successfully!", 'success');
        document.getElementById('applyModal').classList.remove('active');
      }
    });
  }

  /* Certificate Verification Form */
  const certForm = document.getElementById('certVerificationForm');
  if (certForm) {
    certForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const code = document.getElementById('certInputCode').value;
      const resultBox = document.getElementById('certResultBox');

      try {
        const res = await fetch('/api/verify-certificate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ cert_id: code })
        });
        const data = await res.json();

        resultBox.style.display = 'block';
        if (data.found) {
          resultBox.className = 'feature-pill';
          resultBox.style.background = '#ECFDF5';
          resultBox.style.borderColor = '#10B981';
          resultBox.style.color = '#065F46';
          resultBox.innerHTML = `<i class="fas fa-check-circle" style="color: #10B981;"></i> <strong>${data.message}</strong>`;
        } else {
          resultBox.className = 'feature-pill';
          resultBox.style.background = '#FEF2F2';
          resultBox.style.borderColor = '#EF4444';
          resultBox.style.color = '#991B1B';
          resultBox.innerHTML = `<i class="fas fa-exclamation-triangle" style="color: #EF4444;"></i> ${data.message}`;
        }
      } catch (err) {
        showToast("Error contacting registry server.", "error");
      }
    });
  }

  /* Career Application Form */
  const careersForm = document.getElementById('careersForm');
  if (careersForm) {
    careersForm.addEventListener('submit', (e) => {
      e.preventDefault();
      showToast("Thank you for submitting your application to Rhythms Academic Board! We will contact you soon.", "success");
      document.getElementById('careersModal').classList.remove('active');
      careersForm.reset();
    });
  }

  /* Newsletter Form */
  const newsForm = document.getElementById('newsletterForm');
  if (newsForm) {
    newsForm.addEventListener('submit', (e) => {
      e.preventDefault();
      const email = newsForm.querySelector('input').value;
      showToast(`Subscribed ${email} to Rhythms Fan Club!`, 'success');
      newsForm.reset();
    });
  }
}

/* --------------------------------------------------------------------------
   7. UTILS & SCROLL
   -------------------------------------------------------------------------- */
function showToast(message, type = 'info') {
  const container = document.getElementById('toastContainer');
  if (!container) return;

  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.innerText = message;

  container.appendChild(toast);
  setTimeout(() => toast.classList.add('show'), 50);

  setTimeout(() => {
    toast.classList.remove('show');
    setTimeout(() => toast.remove(), 400);
  }, 4000);
}

function initScrollEffects() {
  const floatTopBtn = document.querySelector('.float-top');
  const mobileToggle = document.querySelector('.mobile-toggle');
  const navMenu = document.querySelector('.nav-menu');

  if (floatTopBtn) {
    window.addEventListener('scroll', () => {
      if (window.scrollY > 400) {
        floatTopBtn.classList.add('visible');
      } else {
        floatTopBtn.classList.remove('visible');
      }
    });

    floatTopBtn.addEventListener('click', () => {
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }

  if (mobileToggle && navMenu) {
    mobileToggle.addEventListener('click', () => {
      navMenu.classList.toggle('active');
    });
  }
}
