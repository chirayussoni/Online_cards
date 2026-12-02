// Helper to get Django CSRF Token
function getCsrfToken() {
  const meta = document.querySelector('meta[name="csrf-token"]');
  if (meta && meta.content) return meta.content;
  const cookie = document.cookie.split('; ').find(row => row.startsWith('csrftoken='));
  return cookie ? decodeURIComponent(cookie.split('=')[1]) : '';
}

// Escape user-supplied text before it goes into innerHTML
function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

// Escape text but keep bare <span>…</span> tags, used for headline highlighting
function escapeHtmlAllowSpan(value) {
  return escapeHtml(value)
    .replace(/&lt;span&gt;/g, "<span>")
    .replace(/&lt;\/span&gt;/g, "</span>");
}

/* ==========================================================================
       ★ EDIT YOUR CUSTOM DETAILS HERE ★
       All your personalized text, photos, songs, and dates can be adjusted below!
       ========================================================================== */
    const LOVE_LETTER_CONFIG = window.DJANGO_LOVE_LETTER_CONFIG || {
      // 1. Recipient & Sender Names
      recipientName: "My Dearest [Name]",
      senderName: "Forever Yours, [Your Name]",
      
      // 2. Anniversary or First Date (Format: YYYY-MM-DDTHH:MM:SS)
      // Used to calculate "Days Together" live counter
      anniversaryDate: "2023-02-14T00:00:00",
      
      // 3. Hero Header & Tagline
      siteTitle: "A Love Letter for You ♥",
      heroHeadline: "For My Dearest, <span>Forever & Always</span>",
      heroTagline: '"Every single moment spent by your side is my favorite memory, and every tomorrow with you is my sweetest dream."',

      // 4. Written Love Note (The Letter Inside the Envelope)
      letter: {
        title: "To the Love of My Life",
        date: "October 2026",
        salutation: "My Dearest Darling,",
        bodyParagraphs: [
          "From the very first moment our worlds intertwined, you introduced a quiet, luminous magic into my everyday life. Before you, days passed in simple rhythms; with you, every sunrise carries the promise of laughter, and every quiet evening feels like coming home.",
          "I adore the way your eyes crinkle when you genuinely laugh, the effortless comfort of our shared silences, and the way your hand fits so naturally into mine. You inspire me to be kinder, to dream larger, and to cherish the gentle, fleeting wonders of this world.",
          "No matter where the winding currents of life guide us, please know this certainty: my heart has found its anchor in you. Thank you for your warmth, your boundless patience, and for loving me just as I am."
        ],
        closing: "With all my love and devotion,",
        signature: "[Your Name]"
      },

      // 5. Keepsake Photo Gallery
      // Replace with your own image URLs or local paths (e.g., "photos/memory1.jpg").
      // If a file is missing or not provided, an elegant romantic placeholder card appears automatically!
      photos: [
        {
          url: "photos/memory1.jpg", 
          caption: "Our first trip by the water",
          date: "Spring 2023"
        },
        {
          url: "photos/memory2.jpg",
          caption: "That sunset we promised never to forget",
          date: "Summer 2023"
        },
        {
          url: "photos/memory3.jpg",
          caption: "The evening we laughed until tears came",
          date: "Autumn 2024"
        },
        {
          url: "photos/memory4.jpg",
          caption: "Cozy hot chocolate on a rainy Sunday",
          date: "Winter 2024"
        },
        {
          url: "photos/memory5.jpg",
          caption: "Dancing in the kitchen when nobody was watching",
          date: "Spring 2025"
        },
        {
          url: "photos/memory6.jpg",
          caption: "Every adventure is sweeter with you",
          date: "Always"
        }
      ],

      // 6. Music / Audio Settings
      music: {
        title: "Our Favorite Melody",
        artist: "Acoustic Serenade",
        // Optional default audio URL or file path (e.g., "music/our_song.mp3")
        // If left empty or missing, users can upload their own file or enjoy the built-in romantic melody!
        url: ""
      },

      // 7. Video Settings
      video: {
        title: "A Glimpse of Us",
        // Optional default video URL or file path (e.g., "video/our_story.mp4")
        url: ""
      },

      // 8. Reasons Why I Love You (Interactive flip cards)
      reasonsWhyILoveYou: [
        {
          icon: "✨",
          title: "Your Contagious Laugh",
          description: "The way your entire face lights up whenever something truly tickles your funny bone."
        },
        {
          icon: "☕",
          title: "Our Quiet Mornings",
          description: "Sharing morning coffee in comfortable silence, knowing we understand each other without words."
        },
        {
          icon: "🤝",
          title: "Your Unfailing Kindness",
          description: "How deeply and gently you care for everyone around you, always making people feel seen."
        },
        {
          icon: "🌟",
          title: "Your Big Dreams",
          description: "Your fierce determination and the passion you pour into everything you set your heart on."
        },
        {
          icon: "🌧️",
          title: "Comfort in the Storms",
          description: "The calm sanctuary you provide whenever the outside world gets overwhelming."
        },
        {
          icon: "♾️",
          title: "Simply Being You",
          description: "Because out of eight billion souls on this earth, it was your heart mine fell hopelessly in love with."
        }
      ],

      // 9. Love Heart Button Milestones
      heartMilestones: {
        1: "You sent your first love spark! ♥",
        5: "5 loves! Feeling warmer already.",
        10: "10 loves! You make my heart flutter.",
        25: "25 loves! Sending you a million warm hugs.",
        50: "50 loves! That's a whole constellation of fondness.",
        100: "100 loves! You are my infinite favorite person!"
      }
    };
    /* ==========================================================================
       END OF CONFIGURATION OBJECT
       ========================================================================== */


    /* ==========================================================================
       CORE APPLICATION LOGIC
       ========================================================================== */
    document.addEventListener("DOMContentLoaded", () => {
      applyConfigToDOM();
      initAmbientParticles();
      initScrollReveal();
      initEnvelopeInteraction();
      initLoveTimer();
      initPhotoGallery();
      initAudioPlayer();
      initVideoPlayer();
      initReasonsCards();
      initHeartBurstInteraction();
    });

    // Toast Notification helper
    let toastTimeout = null;
    function showToast(text, icon = "✨") {
      const toast = document.getElementById("toastNotice");
      const toastText = document.getElementById("toastText");
      const toastIcon = document.getElementById("toastIcon");
      if (!toast) return;

      toastText.textContent = text;
      toastIcon.textContent = icon;
      toast.classList.add("show");

      if (toastTimeout) clearTimeout(toastTimeout);
      toastTimeout = setTimeout(() => {
        toast.classList.remove("show");
      }, 3500);
    }

    // 1. Populate Config into DOM
    function applyConfigToDOM() {
      document.title = LOVE_LETTER_CONFIG.siteTitle || "A Love Letter for You ♥";
      
      const recipientEl = document.getElementById("heroRecipientTitle");
      if (recipientEl && LOVE_LETTER_CONFIG.heroHeadline) {
        recipientEl.innerHTML = escapeHtmlAllowSpan(LOVE_LETTER_CONFIG.heroHeadline);
      }

      const taglineEl = document.getElementById("heroTagline");
      if (taglineEl && LOVE_LETTER_CONFIG.heroTagline) {
        taglineEl.textContent = LOVE_LETTER_CONFIG.heroTagline;
      }

      // Letter elements
      const letterTitle = document.getElementById("letterTitle");
      if (letterTitle) letterTitle.textContent = LOVE_LETTER_CONFIG.letter.title;

      const letterDate = document.getElementById("letterDate");
      if (letterDate) letterDate.textContent = LOVE_LETTER_CONFIG.letter.date;

      const letterSalutation = document.getElementById("letterSalutation");
      if (letterSalutation) letterSalutation.textContent = LOVE_LETTER_CONFIG.letter.salutation;

      const letterClosing = document.getElementById("letterClosing");
      if (letterClosing) letterClosing.textContent = LOVE_LETTER_CONFIG.letter.closing;

      const letterSignature = document.getElementById("letterSignature");
      if (letterSignature) letterSignature.textContent = LOVE_LETTER_CONFIG.letter.signature;

      const footerSig = document.getElementById("footerSignature");
      if (footerSig) footerSig.textContent = LOVE_LETTER_CONFIG.letter.signature;

      // Populate letter body
      const letterBodyContent = document.getElementById("letterBodyContent");
      if (letterBodyContent && LOVE_LETTER_CONFIG.letter.bodyParagraphs) {
        letterBodyContent.innerHTML = LOVE_LETTER_CONFIG.letter.bodyParagraphs
          .map(para => `<p>${escapeHtml(para)}</p>`)
          .join("");
      }

      // Music info
      const pillSongTitle = document.getElementById("pillSongTitle");
      const mainSongTitle = document.getElementById("mainPlayerSongTitle");
      const mainSongArtist = document.getElementById("mainPlayerSongArtist");

      const songTitle = LOVE_LETTER_CONFIG.music?.title || "Our Song";
      if (pillSongTitle) pillSongTitle.textContent = songTitle;
      if (mainSongTitle) mainSongTitle.textContent = songTitle;
      if (mainSongArtist) mainSongArtist.textContent = LOVE_LETTER_CONFIG.music?.artist || "";
    }


    /* ==========================================================================
       2. AMBIENT BACKGROUND PARTICLES (Canvas Floating Hearts & Petals)
       ========================================================================== */
    function initAmbientParticles() {
      const canvas = document.getElementById("ambientCanvas");
      if (!canvas) return;

      const ctx = canvas.getContext("2d");
      let width, height;
      let particles = [];

      // Check prefers-reduced-motion
      const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      if (prefersReducedMotion) return;

      function resize() {
        width = canvas.width = window.innerWidth;
        height = canvas.height = window.innerHeight;
      }
      window.addEventListener("resize", resize);
      resize();

      class Particle {
        constructor() {
          this.reset();
        }

        reset() {
          this.x = Math.random() * width;
          this.y = height + Math.random() * 80;
          this.size = Math.random() * 12 + 8;
          this.speedY = Math.random() * 0.7 + 0.35;
          this.speedX = Math.sin(Math.random() * Math.PI) * 0.5;
          this.opacity = Math.random() * 0.45 + 0.15;
          this.rotation = Math.random() * Math.PI * 2;
          this.rotSpeed = (Math.random() - 0.5) * 0.02;
          this.type = Math.random() > 0.4 ? "heart" : "petal";
          this.hue = Math.random() > 0.5 ? 345 : 355; // rosy pinks
        }

        update() {
          this.y -= this.speedY;
          this.x += Math.sin(this.y * 0.008) * 0.7 + this.speedX;
          this.rotation += this.rotSpeed;

          if (this.y < -40 || this.x < -30 || this.x > width + 30) {
            this.reset();
          }
        }

        draw() {
          ctx.save();
          ctx.translate(this.x, this.y);
          ctx.rotate(this.rotation);
          ctx.globalAlpha = this.opacity;

          if (this.type === "heart") {
            ctx.fillStyle = `hsl(${this.hue}, 85%, 72%)`;
            ctx.beginPath();
            const topCurveHeight = this.size * 0.3;
            ctx.moveTo(0, topCurveHeight);
            // top left curve
            ctx.bezierCurveTo(-this.size / 2, -topCurveHeight, -this.size, topCurveHeight / 3, 0, this.size);
            // top right curve
            ctx.bezierCurveTo(this.size, topCurveHeight / 3, this.size / 2, -topCurveHeight, 0, topCurveHeight);
            ctx.closePath();
            ctx.fill();
          } else {
            // Petal
            ctx.fillStyle = `hsl(${this.hue - 10}, 80%, 78%)`;
            ctx.beginPath();
            ctx.ellipse(0, 0, this.size * 0.5, this.size * 0.85, Math.PI / 4, 0, 2 * Math.PI);
            ctx.fill();
          }

          ctx.restore();
        }
      }

      // Create particle pool
      const count = Math.min(28, Math.floor(window.innerWidth / 35));
      for (let i = 0; i < count; i++) {
        const p = new Particle();
        p.y = Math.random() * height; // initial distribution
        particles.push(p);
      }

      function animate() {
        ctx.clearRect(0, 0, width, height);
        for (let i = 0; i < particles.length; i++) {
          particles[i].update();
          particles[i].draw();
        }
        requestAnimationFrame(animate);
      }
      requestAnimationFrame(animate);
    }


    /* ==========================================================================
       3. SCROLL REVEAL (IntersectionObserver)
       ========================================================================== */
    function initScrollReveal() {
      const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      const revealElements = document.querySelectorAll(".reveal-section");

      if (prefersReducedMotion || !("IntersectionObserver" in window)) {
        revealElements.forEach(el => el.classList.add("is-visible"));
        return;
      }

      const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        });
      }, {
        threshold: 0.12,
        rootMargin: "0px 0px -40px 0px"
      });

      revealElements.forEach(el => observer.observe(el));
    }


    /* ==========================================================================
       4. TAP TO REVEAL ENVELOPE INTERACTION
       ========================================================================== */
    function initEnvelopeInteraction() {
      const envelopeWrapper = document.getElementById("envelopeWrapper");
      const envelopeContainer = document.getElementById("envelopeContainer");
      const waxSeal = document.getElementById("waxSeal");
      const letterCardContainer = document.getElementById("letterCardContainer");
      const btnFoldLetter = document.getElementById("btnFoldLetter");
      const openLetterHeroBtn = document.getElementById("openLetterHeroBtn");

      let isOpened = false;

      function openEnvelope() {
        if (isOpened) return;
        isOpened = true;

        envelopeWrapper.classList.add("opened");

        // After flap opens, expand letter card smoothly
        setTimeout(() => {
          letterCardContainer.classList.add("active");
          letterCardContainer.scrollIntoView({ behavior: "smooth", block: "start" });
        }, 550);

        showToast("The envelope has opened for you ♥", "💌");
      }

      function foldEnvelope() {
        isOpened = false;
        letterCardContainer.classList.remove("active");
        setTimeout(() => {
          envelopeWrapper.classList.remove("opened");
        }, 200);
        envelopeWrapper.scrollIntoView({ behavior: "smooth", block: "center" });
        showToast("Letter safely kept in the envelope", "✉️");
      }

      if (envelopeContainer) envelopeContainer.addEventListener("click", openEnvelope);
      if (waxSeal) waxSeal.addEventListener("click", (e) => {
        e.stopPropagation();
        openEnvelope();
      });

      if (btnFoldLetter) btnFoldLetter.addEventListener("click", foldEnvelope);

      if (openLetterHeroBtn) {
        openLetterHeroBtn.addEventListener("click", (e) => {
          e.preventDefault();
          const targetSection = document.getElementById("letterSection");
          targetSection.scrollIntoView({ behavior: "smooth" });
          setTimeout(openEnvelope, 600);
        });
      }
    }


    /* ==========================================================================
       5. DAYS TOGETHER / LOVE COUNTER
       ========================================================================== */
    // Parse "YYYY-MM-DD" (optionally with "THH:MM:SS") as a local date, or null
    function parseLocalDate(value) {
      const m = /^(\d{4})-(\d{2})-(\d{2})(?:T(\d{2}):(\d{2})(?::(\d{2}))?)?/.exec(value || "");
      if (!m) return null;
      return new Date(+m[1], +m[2] - 1, +m[3], +(m[4] || 0), +(m[5] || 0), +(m[6] || 0));
    }

    function initLoveTimer() {
      const section = document.getElementById("counterSection");
      const titleEl = document.getElementById("counterTitle");
      const subtitleEl = document.getElementById("counterSubtitle");
      const daysEl = document.getElementById("daysCount");
      const hoursEl = document.getElementById("hoursCount");
      const minutesEl = document.getElementById("minutesCount");
      const secondsEl = document.getElementById("secondsCount");
      const pill1Icon = document.getElementById("milestoneSunrisesIcon");
      const pill1El = document.getElementById("milestoneSunrises");
      const pill2Icon = document.getElementById("milestoneHeartbeatsIcon");
      const pill2El = document.getElementById("milestoneHeartbeats");
      const pill3El = document.getElementById("milestoneThird");

      const setText = (el, text) => { if (el) el.textContent = text; };
      const letterType = LOVE_LETTER_CONFIG.letterType || "LOVE";
      const date = parseLocalDate(LOVE_LETTER_CONFIG.anniversaryDate);

      // No date (or an apology letter): the counter has nothing to count
      if (!date || letterType === "SORRY") {
        if (section) section.style.display = "none";
        return;
      }

      const formatDay = d => d.toLocaleDateString(undefined, { day: "numeric", month: "long" });
      const formatFullDate = d => d.toLocaleDateString(undefined, { day: "numeric", month: "long", year: "numeric" });

      // Show a duration on the four tiles; returns whole days
      function showDuration(ms) {
        const totalSeconds = Math.max(0, Math.floor(ms / 1000));
        const days = Math.floor(totalSeconds / 86400);
        const hours = Math.floor((totalSeconds % 86400) / 3600);
        const minutes = Math.floor((totalSeconds % 3600) / 60);
        const seconds = totalSeconds % 60;
        setText(daysEl, days.toLocaleString());
        setText(hoursEl, hours.toString().padStart(2, "0"));
        setText(minutesEl, minutes.toString().padStart(2, "0"));
        setText(secondsEl, seconds.toString().padStart(2, "0"));
        return days;
      }

      function updateBirthday() {
        const now = new Date();
        const isToday = now.getMonth() === date.getMonth() && now.getDate() === date.getDate();
        let next = new Date(now.getFullYear(), date.getMonth(), date.getDate());
        if (!isToday && next <= now) {
          next = new Date(now.getFullYear() + 1, date.getMonth(), date.getDate());
        }
        // Only show an age when a plausible birth year was entered
        const age = date.getFullYear() >= 1900 && date < now ? next.getFullYear() - date.getFullYear() : null;

        setText(pill1Icon, "🎂");
        setText(pill2Icon, "🎈");
        setText(pill3El, "And many happy returns to come");

        if (isToday) {
          showDuration(0);
          setText(titleEl, "Happy Birthday!");
          setText(subtitleEl, "Today is your day, and I hope it feels as wonderful as you are.");
          setText(pill1El, age ? `Happy ${age}th birthday!` : "Happy birthday!");
          setText(pill2El, "Today is all about you");
          return;
        }

        const days = showDuration(next - now);
        setText(titleEl, "Counting Down to Your Birthday");
        setText(subtitleEl, "Every second until we get to celebrate you.");
        setText(pill1El, age ? `Turning ${age} on ${formatDay(next)}` : `Your big day: ${formatDay(next)}`);
        setText(pill2El, days === 0 ? "Less than a day to go!" : `${(days + 1).toLocaleString()} sleeps to go`);
      }

      function updateSinceOrUntil() {
        const now = new Date();
        const diffMs = now - date;

        if (diffMs < 0) {
          // Date is in the future: count down to it
          const days = showDuration(-diffMs);
          setText(titleEl, letterType === "OTHER" ? "Counting Down to Our Special Day" : "Counting Down to Our Day");
          setText(subtitleEl, `Every second until ${formatFullDate(date)}.`);
          setText(pill1El, `${(days + 1).toLocaleString()} days to go`);
          setText(pill2El, `Marked for ${formatFullDate(date)}`);
          return;
        }

        const days = showDuration(diffMs);
        if (letterType === "OTHER") {
          setText(titleEl, "Since Our Special Day");
          setText(subtitleEl, `Every second since ${formatFullDate(date)}.`);
          setText(pill1El, `${days.toLocaleString()} days and counting`);
          setText(pill2El, `Since ${formatFullDate(date)}`);
          setText(pill3El, "And many more to come");
          return;
        }

        setText(pill1El, `${days.toLocaleString()} sunrises waking up in love`);
        const approxBeats = Math.floor(days * 24 * 60 * 70); // ~70 bpm
        setText(pill2El, `Approx. ${approxBeats.toLocaleString()} heartbeats shared`);
      }

      const update = letterType === "BIRTHDAY" ? updateBirthday : updateSinceOrUntil;
      update();
      setInterval(update, 1000);
    }


    /* ==========================================================================
       6. PHOTO GALLERY & LIGHTBOX WITH GRACEFUL FALLBACKS
       ========================================================================== */
    function initPhotoGallery() {
      const galleryGrid = document.getElementById("photoGalleryGrid");
      const lightboxModal = document.getElementById("lightboxModal");
      const lightboxImg = document.getElementById("lightboxImg");
      const lightboxCaption = document.getElementById("lightboxCaption");
      const lightboxCloseBtn = document.getElementById("lightboxCloseBtn");

      if (!galleryGrid) return;
      galleryGrid.innerHTML = "";

      LOVE_LETTER_CONFIG.photos.forEach((photo, idx) => {
        const card = document.createElement("div");
        card.className = "polaroid-card";

        const imgWrapper = document.createElement("div");
        imgWrapper.className = "polaroid-img-wrapper";

        const img = document.createElement("img");
        img.className = "polaroid-img";
        img.src = photo.url;
        img.alt = photo.caption || `Keepsake #${idx + 1}`;
        img.loading = "lazy";

        // Graceful fallback if image does not exist or fails to load
        img.onerror = () => {
          img.style.display = "none";
          const fallback = document.createElement("div");
          fallback.className = "polaroid-fallback";
          fallback.innerHTML = `
            <div class="polaroid-fallback-icon">📷</div>
            <div class="polaroid-fallback-text">${escapeHtml(photo.caption || "A Sweet Memory")}</div>
            <div class="polaroid-fallback-hint">Add photo to: <code>${escapeHtml(photo.url)}</code></div>
          `;
          imgWrapper.appendChild(fallback);
        };

        imgWrapper.appendChild(img);

        const captionDiv = document.createElement("div");
        captionDiv.className = "polaroid-caption";
        captionDiv.innerHTML = `
          <div class="polaroid-caption-text">${escapeHtml(photo.caption || "Special Moment")}</div>
          ${photo.date ? `<div class="polaroid-caption-date">${escapeHtml(photo.date)}</div>` : ""}
        `;

        card.appendChild(imgWrapper);
        card.appendChild(captionDiv);

        // Lightbox trigger
        card.addEventListener("click", () => {
          if (img.style.display !== "none" && img.src && !img.src.includes("error")) {
            lightboxImg.src = photo.url;
            lightboxCaption.textContent = photo.caption || "";
            lightboxModal.classList.add("active");
          } else {
            showToast(`Memory: "${photo.caption}". Add your image file at "${photo.url}"!`, "📷");
          }
        });

        galleryGrid.appendChild(card);
      });

      // Lightbox close
      function closeLightbox() {
        lightboxModal.classList.remove("active");
      }
      if (lightboxCloseBtn) lightboxCloseBtn.addEventListener("click", closeLightbox);
      if (lightboxModal) {
        lightboxModal.addEventListener("click", (e) => {
          if (e.target === lightboxModal) closeLightbox();
        });
      }
      window.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && lightboxModal.classList.contains("active")) {
          closeLightbox();
        }
      });
    }


    /* ==========================================================================
       7. AUDIO PLAYER & LOCAL FILE UPLOADER
       ========================================================================== */
  function initAudioPlayer() {
    const audio = document.getElementById("coreAudioPlayer");
    if (!audio) return;

    const mainPlayPauseBtn = document.getElementById("mainPlayPauseBtn");
    const mainPlayIcon = document.getElementById("mainPlayIcon");
    const pillToggle = document.getElementById("musicPillToggle");
    const pillPlayIcon = document.getElementById("pillPlayIcon");
    const pillStatus = document.getElementById("pillSongStatus");
    const pillSoundwave = document.getElementById("pillSoundwave");
    const mainSoundwave = document.getElementById("mainPlayerSoundwave");
    const audioSeekBar = document.getElementById("audioSeekBar");
    const currentTimeDisplay = document.getElementById("currentTimeDisplay");
    const durationTimeDisplay = document.getElementById("durationTimeDisplay");
    const volumeSlider = document.getElementById("volumeSlider");
    const heroPlaySongBtn = document.getElementById("heroPlaySongBtn");

    let isPlaying = false;
    let synthAudioActive = false;
    let synthCtx = null;
    let synthInterval = null;

    // Load audio URL supplied by Django
    if (LOVE_LETTER_CONFIG.music?.url) {
        audio.src = LOVE_LETTER_CONFIG.music.url;
    }

    function formatTime(seconds) {
        if (!Number.isFinite(seconds)) return "0:00";

        const mins = Math.floor(seconds / 60);
        const secs = Math.floor(seconds % 60);

        return `${mins}:${secs < 10 ? "0" : ""}${secs}`;
    }

    // Built-in romantic melody when no audio file is uploaded
    function startRomanticChords() {
        try {
            const AudioContext = window.AudioContext || window.webkitAudioContext;
            if (!AudioContext) return;

            if (!synthCtx) synthCtx = new AudioContext();

            if (synthCtx.state === "suspended") {
                synthCtx.resume();
            }

            synthAudioActive = true;

            const chords = [
                [349.23, 440.00, 523.25],
                [261.63, 329.63, 392.00],
                [293.66, 349.23, 440.00],
                [233.08, 293.66, 349.23]
            ];

            let chordIndex = 0;

            function playChord(notes) {
                if (!synthAudioActive) return;

                notes.forEach((freq, idx) => {
                    const osc = synthCtx.createOscillator();
                    const gain = synthCtx.createGain();

                    osc.type = "sine";
                    osc.frequency.setValueAtTime(freq, synthCtx.currentTime);

                    const now = synthCtx.currentTime + idx * 0.08;

                    gain.gain.setValueAtTime(0, now);
                    gain.gain.linearRampToValueAtTime(0.08, now + 0.15);
                    gain.gain.exponentialRampToValueAtTime(0.0001, now + 2.8);

                    osc.connect(gain);
                    gain.connect(synthCtx.destination);

                    osc.start(now);
                    osc.stop(now + 2.9);
                });
            }

            playChord(chords[chordIndex]);

            synthInterval = setInterval(() => {
                if (!synthAudioActive) return;

                chordIndex = (chordIndex + 1) % chords.length;
                playChord(chords[chordIndex]);
            }, 3000);

        } catch (err) {
            console.warn("Web Audio playback error:", err);
        }
    }

    function stopRomanticChords() {
        synthAudioActive = false;

        if (synthInterval) {
            clearInterval(synthInterval);
        }
    }

    function updatePlayingUI(playing) {
        isPlaying = playing;

        if (mainPlayIcon) {
            mainPlayIcon.textContent = playing ? "❚❚" : "▶";
        }

        if (pillPlayIcon) {
            pillPlayIcon.textContent = playing ? "❚❚" : "▶";
        }

        if (pillStatus) {
            pillStatus.textContent = playing ? "Now Playing ♥" : "Paused";
        }

        if (pillSoundwave) {
            pillSoundwave.classList.toggle("playing", playing);
        }

        if (mainSoundwave) {
            mainSoundwave.classList.toggle("playing", playing);
        }
    }

    async function togglePlay() {
        if (!isPlaying) {

            if (audio.src && audio.src !== window.location.href) {
                try {
                    await audio.play();

                    updatePlayingUI(true);
                    showToast("Playing our song ♪", "🎵");

                } catch (err) {
                    console.warn("Audio playback failed:", err);

                    startRomanticChords();
                    updatePlayingUI(true);

                    showToast("Playing a gentle melody", "🎶");
                }

            } else {
                startRomanticChords();
                updatePlayingUI(true);

                showToast("Playing our acoustic melody!", "🎶");
            }

        } else {
            audio.pause();
            stopRomanticChords();
            updatePlayingUI(false);

            showToast("Music paused", "⏸️");
        }
    }

    [mainPlayPauseBtn, pillToggle, heroPlaySongBtn].forEach(button => {
        if (button) {
            button.addEventListener("click", togglePlay);
        }
    });

    // Audio progress
    audio.addEventListener("timeupdate", () => {
        if (Number.isFinite(audio.duration) && audio.duration > 0) {

            if (audioSeekBar) {
                audioSeekBar.value =
                    (audio.currentTime / audio.duration) * 100;
            }

            if (currentTimeDisplay) {
                currentTimeDisplay.textContent =
                    formatTime(audio.currentTime);
            }

            if (durationTimeDisplay) {
                durationTimeDisplay.textContent =
                    formatTime(audio.duration);
            }
        }
    });

    audio.addEventListener("loadedmetadata", () => {
        if (durationTimeDisplay) {
            durationTimeDisplay.textContent =
                formatTime(audio.duration);
        }
    });

    audio.addEventListener("ended", () => {
        updatePlayingUI(false);
    });

    // Seek bar
    if (audioSeekBar) {
        audioSeekBar.addEventListener("input", () => {
            if (Number.isFinite(audio.duration)) {
                audio.currentTime =
                    (Number(audioSeekBar.value) / 100) * audio.duration;
            }
        });
    }

    // Volume control
    if (volumeSlider) {
        volumeSlider.addEventListener("input", event => {
            audio.volume = Number.parseFloat(event.target.value);
        });
    }

    // IMPORTANT:
    // No file upload functionality here.
    // Uploads will be handled from the authenticated sender dashboard.
}


    /* ==========================================================================
       8. VIDEO PLAYER & LOCAL FILE UPLOADER
       ========================================================================== */
   function initVideoPlayer() {
    const video = document.getElementById("coreVideoPlayer");
    const videoFallback = document.getElementById("videoFallbackCard");
    const videoCard = document.getElementById("videoCard");
    const videoCardTitle = document.getElementById("videoCardTitle");

    if (!video) return;

    if (videoCardTitle && LOVE_LETTER_CONFIG.video?.title) {
        videoCardTitle.textContent = LOVE_LETTER_CONFIG.video.title;
    }

    const videoUrl = LOVE_LETTER_CONFIG.video?.url;

    if (videoUrl) {
        video.src = videoUrl;
        video.style.display = "block";

        if (videoFallback) {
            videoFallback.style.display = "none";
        }

    } else if (videoCard) {
        // Shared letter without a video: hide the card and let the audio card fill the row
        videoCard.style.display = "none";
        const grid = videoCard.parentElement;
        if (grid) {
            grid.style.gridTemplateColumns = "1fr";
            grid.style.maxWidth = "560px";
            grid.style.marginInline = "auto";
        }

    } else {
        video.style.display = "none";

        if (videoFallback) {
            videoFallback.style.display = "flex";
        }
    }
}


    /* ==========================================================================
       9. REASONS WHY I LOVE YOU (Flip Cards)
       ========================================================================== */
    function initReasonsCards() {
      const container = document.getElementById("reasonsGrid");
      if (!container) return;
      container.innerHTML = "";

      LOVE_LETTER_CONFIG.reasonsWhyILoveYou.forEach(reason => {
        const flipCard = document.createElement("div");
        flipCard.className = "flip-card";

        flipCard.innerHTML = `
          <div class="flip-card-inner">
            <div class="flip-card-front">
              <div class="flip-card-icon">${escapeHtml(reason.icon)}</div>
              <h4 class="flip-card-title">${escapeHtml(reason.title)}</h4>
              <span class="flip-card-prompt">Tap to Reveal ♥</span>
            </div>
            <div class="flip-card-back">
              <p>"${escapeHtml(reason.description)}"</p>
            </div>
          </div>
        `;

        flipCard.addEventListener("click", () => {
          flipCard.classList.toggle("flipped");
        });

        container.appendChild(flipCard);
      });
    }


    /* ==========================================================================
       10. INTERACTIVE HEART COUNTER & PARTICLE BURST
       ========================================================================== */
  function initHeartBurstInteraction() {
    const burstBtn = document.getElementById("burstHeartBtn");
    const counterNum = document.getElementById("heartClickCount");
    const milestoneMsg = document.getElementById("heartMilestoneMsg");

    if (!burstBtn) return;

    let count = LOVE_LETTER_CONFIG.currentHeartCount ?? 0;

    if (counterNum) {
        counterNum.textContent = count;
    }

    const heartEmojis = [
        "💖", "💕", "💓", "💗", "💘",
        "💝", "✨", "🌸", "🌹"
    ];

    burstBtn.addEventListener("click", () => {

        count++;

        if (counterNum) {
            counterNum.textContent = count;
        }

        // Send heart click to this particular letter's endpoint
        const heartUrl = LOVE_LETTER_CONFIG.heartUrl;

        if (heartUrl) {
            fetch(heartUrl, {
                method: "POST",
                headers: {
                    "X-CSRFToken": getCsrfToken()
                }
            })
            .then(response => {
                if (!response.ok) {
                    throw new Error("Heart request failed");
                }

                return response.json();
            })
            .then(data => {
                if (data && data.count !== undefined) {
                    count = data.count;

                    if (counterNum) {
                        counterNum.textContent = count;
                    }
                }

                if (data?.milestone && milestoneMsg) {
                    milestoneMsg.textContent = data.milestone;
                }
            })
            .catch(err => {
                console.warn("Could not save heart click:", err);
            });
        }

        // Button animation
        burstBtn.style.transform = "scale(0.88)";

        setTimeout(() => {
            burstBtn.style.transform = "scale(1.2)";

            setTimeout(() => {
                burstBtn.style.transform = "";
            }, 180);

        }, 100);

        // Milestone messages
        const milestone = LOVE_LETTER_CONFIG.heartMilestones?.[count];

        if (milestone) {
            if (milestoneMsg) {
                milestoneMsg.textContent = milestone;
            }

            showToast(milestone, "💖");

        } else if (count % 10 === 0 && milestoneMsg) {
            milestoneMsg.textContent =
                `You've sent ${count} hearts! My heart is overflowing.`;
        }

        // Create heart particle animation
        const rect = burstBtn.getBoundingClientRect();

        const originX = rect.left + rect.width / 2;
        const originY = rect.top + rect.height / 2;

        for (let i = 0; i < 20; i++) {
            createBurstParticle(originX, originY);
        }
    });

    function createBurstParticle(x, y) {
        const particle = document.createElement("div");

        particle.className = "burst-particle";

        particle.textContent =
            heartEmojis[Math.floor(Math.random() * heartEmojis.length)];

        const size = Math.random() * 16 + 18;

        particle.style.fontSize = `${size}px`;
        particle.style.left = `${x}px`;
        particle.style.top = `${y}px`;

        document.body.appendChild(particle);

        const angle = Math.random() * Math.PI * 2;
        const velocity = Math.random() * 120 + 80;

        const targetX = Math.cos(angle) * velocity;
        const targetY = Math.sin(angle) * velocity - 90;

        const rotation = (Math.random() - 0.5) * 180;
        const duration = Math.random() * 600 + 700;

        const startTime = performance.now();

        function step(now) {
            const progress = Math.min(
                (now - startTime) / duration,
                1
            );

            const easeProgress = 1 - Math.pow(1 - progress, 3);

            const currentX = x + targetX * easeProgress;
            const currentY = y + targetY * easeProgress;

            particle.style.transform =
                `translate(${currentX - x}px, ${currentY - y}px)
                 rotate(${rotation * progress}deg)
                 scale(${1 + progress * 0.4})`;

            particle.style.opacity = 1 - progress;

            if (progress < 1) {
                requestAnimationFrame(step);
            } else {
                particle.remove();
            }
        }

        requestAnimationFrame(step);
    }
}