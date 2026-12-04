/* ==========================================================================
   Receiver journey: the step-by-step letter experience.
   Ported from the Lovable build (JourneyView.tsx) to plain JavaScript.

   Reads its data from the json_script tag #journey-config (see
   build_journey_config in letter/views.py). All letter text is inserted with
   text nodes, never as HTML.
   ========================================================================== */
(function () {
  "use strict";

  const config = JSON.parse(document.getElementById("journey-config").textContent);
  const main = document.getElementById("journey");

  const HEART_EMOJIS = ["💖", "💗", "💕", "💓", "💘", "❤️", "🌸"];
  const name = config.recipientName || "my love";
  const letterType = config.letterType || "LOVE";

  /* ------------------------------------------------------------------------
     Helpers
     ------------------------------------------------------------------------ */
  function reducedMotion() {
    return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  }

  // Build an element. Strings become text nodes, so user text is never parsed as HTML.
  function h(tag, props, ...children) {
    const el = document.createElement(tag);
    for (const [key, value] of Object.entries(props || {})) {
      if (value === null || value === undefined || value === false) continue;
      if (key === "class") el.className = value;
      else if (key === "style") {
        for (const [prop, v] of Object.entries(value)) {
          if (prop.startsWith("--")) el.style.setProperty(prop, v);
          else el.style[prop] = v;
        }
      }
      else if (key.startsWith("on")) el.addEventListener(key.slice(2).toLowerCase(), value);
      else el.setAttribute(key, value === true ? "" : value);
    }
    for (const child of children.flat()) {
      if (child === null || child === undefined || child === false) continue;
      el.append(child instanceof Node ? child : String(child));
    }
    return el;
  }

  function getCsrfToken() {
    const cookie = document.cookie.split("; ").find(row => row.startsWith("csrftoken="));
    return cookie ? decodeURIComponent(cookie.split("=")[1]) : "";
  }

  // Timers and intervals of the current step, cleared when the step changes
  let stepCleanups = [];
  function later(fn, ms) {
    const id = setTimeout(fn, ms);
    stepCleanups.push(() => clearTimeout(id));
  }
  function every(fn, ms) {
    const id = setInterval(fn, ms);
    stepCleanups.push(() => clearInterval(id));
  }

  /* ------------------------------------------------------------------------
     Ambient background and heart bursts
     ------------------------------------------------------------------------ */
  function startAmbientCanvas() {
    const canvas = document.getElementById("ambientCanvas");
    if (!canvas || reducedMotion()) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    let w = 0;
    let h2 = 0;
    const resize = () => { w = canvas.width = window.innerWidth; h2 = canvas.height = window.innerHeight; };
    resize();
    window.addEventListener("resize", resize);

    const make = initial => ({
      x: Math.random() * w,
      y: initial ? Math.random() * h2 : h2 + Math.random() * 80,
      size: Math.random() * 12 + 8,
      vy: Math.random() * 0.7 + 0.35,
      vx: Math.sin(Math.random() * Math.PI) * 0.5,
      o: Math.random() * 0.45 + 0.15,
      r: Math.random() * Math.PI * 2,
      vr: (Math.random() - 0.5) * 0.02,
      heart: Math.random() > 0.4,
      hue: Math.random() > 0.5 ? 345 : 355,
    });
    const particles = Array.from({ length: Math.min(28, Math.floor(w / 35)) }, () => make(true));

    const tick = () => {
      ctx.clearRect(0, 0, w, h2);
      for (let i = 0; i < particles.length; i++) {
        let p = particles[i];
        p.y -= p.vy;
        p.x += Math.sin(p.y * 0.008) * 0.7 + p.vx;
        p.r += p.vr;
        if (p.y < -40 || p.x < -30 || p.x > w + 30) { p = make(false); particles[i] = p; }
        ctx.save();
        ctx.translate(p.x, p.y);
        ctx.rotate(p.r);
        ctx.globalAlpha = p.o;
        if (p.heart) {
          ctx.fillStyle = `hsl(${p.hue}, 85%, 72%)`;
          const t = p.size * 0.3;
          ctx.beginPath();
          ctx.moveTo(0, t);
          ctx.bezierCurveTo(-p.size / 2, -t, -p.size, t / 3, 0, p.size);
          ctx.bezierCurveTo(p.size, t / 3, p.size / 2, -t, 0, t);
          ctx.closePath();
          ctx.fill();
        } else {
          ctx.fillStyle = `hsl(${p.hue - 10}, 80%, 78%)`;
          ctx.beginPath();
          ctx.ellipse(0, 0, p.size * 0.5, p.size * 0.85, Math.PI / 4, 0, 2 * Math.PI);
          ctx.fill();
        }
        ctx.restore();
      }
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }

  function burst(x, y) {
    const el = h("div", { class: "burst-particle" }, HEART_EMOJIS[Math.floor(Math.random() * HEART_EMOJIS.length)]);
    el.style.fontSize = `${Math.random() * 16 + 18}px`;
    el.style.left = `${x}px`;
    el.style.top = `${y}px`;
    document.body.appendChild(el);
    const angle = Math.random() * Math.PI * 2;
    const v = Math.random() * 120 + 80;
    const tx = Math.cos(angle) * v;
    const ty = Math.sin(angle) * v - 90;
    const rot = (Math.random() - 0.5) * 180;
    const duration = Math.random() * 600 + 700;
    const start = performance.now();
    const step = now => {
      const p = Math.min((now - start) / duration, 1);
      const e = 1 - Math.pow(1 - p, 3);
      el.style.transform = `translate(${tx * e}px, ${ty * e}px) rotate(${rot * p}deg) scale(${1 + p * 0.4})`;
      el.style.opacity = String(1 - p);
      if (p < 1) requestAnimationFrame(step);
      else el.remove();
    };
    requestAnimationFrame(step);
  }

  function burstAt(el, n) {
    if (!el || reducedMotion()) return;
    const r = el.getBoundingClientRect();
    for (let i = 0; i < n; i++) burst(r.left + r.width / 2, r.top + r.height / 2);
  }

  // Type `text` into `target`, then call onDone
  function typewriter(target, text, speed, onDone) {
    if (reducedMotion()) {
      target.textContent = text;
      onDone();
      return;
    }
    let n = 0;
    const id = setInterval(() => {
      n += 1;
      target.textContent = text.slice(0, n);
      if (n >= text.length) {
        clearInterval(id);
        onDone();
      }
    }, speed);
    stepCleanups.push(() => clearInterval(id));
  }

  /* ------------------------------------------------------------------------
     Music
     ------------------------------------------------------------------------ */
  let audio = null;
  let musicPill = null;

  function setUpMusic() {
    if (!config.music || !config.music.url) return;
    audio = h("audio", { src: config.music.url, loop: true, preload: "auto" });
    const button = h("button", { type: "button", "aria-label": "Play music" }, "▶");
    const status = h("div", { class: "a" }, "Paused");
    musicPill = h("div", { class: "jr-music", hidden: true },
      button,
      h("div", { style: { minWidth: "0" } }, h("div", { class: "t" }, config.music.title || "Our Song"), status)
    );
    const sync = () => {
      const playing = !audio.paused;
      button.textContent = playing ? "❚❚" : "▶";
      button.setAttribute("aria-label", playing ? "Pause music" : "Play music");
      status.textContent = playing ? (config.music.artist || "Now playing") : "Paused";
    };
    audio.addEventListener("play", sync);
    audio.addEventListener("pause", sync);
    button.addEventListener("click", () => {
      if (audio.paused) audio.play().catch(() => {});
      else audio.pause();
    });
    document.body.append(audio, musicPill);
  }

  /* ------------------------------------------------------------------------
     Steps
     ------------------------------------------------------------------------ */
  const LOVE_QUESTION = {
    LOVE: { question: "Do you love me?", yes: "YES! 💖", teases: ["Are you really sure?", "Nice try!", "You know the answer!", "That button isn't going to help you!", "Just press YES 💖"] },
    ANNIVERSARY: { question: "Do you love me?", yes: "YES! 💖", teases: ["Are you really sure?", "Nice try!", "You know the answer!", "That button isn't going to help you!", "Just press YES 💖"] },
    SORRY: { question: "Do you forgive me?", yes: "YES 🤍", teases: ["Please?", "I really am sorry...", "Give me one more chance!", "That button isn't going to help you!", "Just press YES 🤍"] },
  };

  const steps = [
    "welcome",
    ...(LOVE_QUESTION[letterType] ? ["love"] : []),
    "letter",
    ...(config.reasons.length ? ["reasons"] : []),
    "hearts",
    ...(config.timeline.length ? ["story"] : []),
    ...(config.questions.some(q => q.options.length) ? ["questions"] : []),
    ...((config.memories || []).length ? ["memories"] : []),
    "final",
  ];
  let current = "welcome";

  function show(step) {
    unzoom();
    stepCleanups.forEach(fn => fn());
    stepCleanups = [];
    current = step;
    if (musicPill) musicPill.hidden = step === "welcome";
    main.replaceChildren(RENDERERS[step]());
    window.scrollTo({ top: 0, behavior: reducedMotion() ? "auto" : "smooth" });
  }

  function next() {
    show(steps[Math.min(steps.indexOf(current) + 1, steps.length - 1)]);
  }

  function renderWelcome() {
    const heading = config.welcomeHeading || `Hello, ${name}`;
    const typed = h("span", { "aria-hidden": "true" });
    const cursor = h("span", { class: "jr-cursor", "aria-hidden": "true" });
    const rest = h("div", { class: "jr-fade", hidden: true },
      h("p", { class: "jr-sub" }, config.welcomeIntro || "I made something special, just for you. Turn your sound on and let's go on a little journey together."),
      h("div", { class: "jr-note" }, `From ${config.senderName || "someone who loves you"}, with all my heart`),
      h("div", { class: "jr-actions" }, h("button", {
        class: "jr-btn",
        type: "button",
        onClick: () => {
          if (audio && audio.paused) audio.play().catch(() => {});
          next();
        },
      }, "Let's Go 💕"))
    );
    typewriter(typed, heading, 85, () => { cursor.remove(); rest.hidden = false; });

    return h("section", { class: "jr-step step-welcome" },
      h("div", { class: "jr-card" },
        h("span", { class: "jr-float", style: { top: "1.5rem", left: "1.5rem" } }, "💕"),
        h("span", { class: "jr-float", style: { top: "3rem", right: "2rem", animationDelay: "0.8s" } }, "💗"),
        h("span", { class: "jr-float", style: { bottom: "5rem", left: "2.2rem", animationDelay: "1.4s" } }, "💖"),
        h("span", { class: "jr-float", style: { bottom: "3rem", right: "1.6rem", animationDelay: "0.4s" } }, "🌸"),
        h("span", { class: "jr-badge" }, "✨ Special"),
        h("div", {}, h("span", { class: "jr-big-heart", "aria-hidden": "true" }, "💝")),
        h("h1", { class: "jr-title", "aria-label": heading }, typed, cursor),
        rest,
        h("p", { class: "jr-footer" }, "Made with love, only for you ♥")
      )
    );
  }

  function renderLoveQuestion() {
    const copy = LOVE_QUESTION[letterType];
    let tries = 0;
    let pos = null;
    const tease = h("p", { class: "jr-tease", "aria-live": "polite" });
    const yes = h("button", { class: "jr-btn jr-yes", type: "button", onClick: next }, copy.yes);
    const no = h("button", {
      class: "jr-btn ghost jr-no",
      type: "button",
      style: { left: "min(calc(50% + 6rem), calc(100% - 5.5rem))", top: "calc(50% - 1.4rem)" },
    }, "No");
    const arena = h("div", { class: "jr-love-arena", style: { minHeight: "14rem" } }, yes, no);

    const flee = () => {
      const ar = arena.getBoundingClientRect();
      const yr = yes.getBoundingClientRect();
      const w = Math.max(0, arena.clientWidth - no.offsetWidth);
      const hgt = Math.max(0, arena.clientHeight - no.offsetHeight);
      let left = 0;
      let top = 0;
      for (let i = 0; i < 25; i++) {
        left = Math.random() * w;
        top = Math.random() * hgt;
        const pad = 12;
        const overlaps = left + ar.left < yr.right + pad && left + ar.left + no.offsetWidth > yr.left - pad
          && top + ar.top < yr.bottom + pad && top + ar.top + no.offsetHeight > yr.top - pad;
        const moved = !pos || Math.abs(left - pos.left) + Math.abs(top - pos.top) > 60;
        if (!overlaps && moved) break;
      }
      pos = { left, top };
      no.style.left = `${left}px`;
      no.style.top = `${top}px`;
      tries += 1;
      yes.style.transform = `scale(${Math.min(1 + tries * 0.15, 2.2)})`;
      tease.textContent = tries >= 2 ? copy.teases[Math.min(tries - 2, copy.teases.length - 1)] : "";
    };
    no.addEventListener("mouseenter", flee);
    no.addEventListener("pointerdown", e => { e.preventDefault(); flee(); });
    no.addEventListener("click", e => e.preventDefault());
    no.addEventListener("focus", flee);

    return h("section", { class: "jr-step step-love-question" },
      h("div", { class: "jr-card" },
        h("span", { class: "jr-big-heart", "aria-hidden": "true" }, letterType === "SORRY" ? "🥺" : "💗"),
        h("h2", { class: "jr-title" }, copy.question),
        h("p", { class: "jr-sub" }, `${name}, I need to know...`),
        arena,
        tease
      )
    );
  }

  function renderLetter() {
    const section = h("section", { class: "jr-step step-love-letter" });
    const paras = config.letter.bodyParagraphs;
    let opened = false;

    const showPaper = () => {
      const actions = h("div", { class: "jr-actions" });
      const closing = h("div", { class: "jr-fade" },
        config.letter.closing && h("p", { class: "cl" }, config.letter.closing),
        config.letter.signature && h("span", { class: "sig" }, config.letter.signature)
      );
      const body = h("div");
      const paper = h("article", { class: "jr-paper" },
        h("div", { class: "jr-center jr-icon-sm", "aria-hidden": "true" }, "💕"),
        h("h3", { class: "hd" }, config.letter.title || "To the Love of My Life"),
        config.letter.date && h("span", { class: "dt" }, config.letter.date),
        config.letter.salutation && h("span", { class: "sal" }, config.letter.salutation),
        body
      );

      let finished = false;
      const finish = () => {
        if (finished) return;
        finished = true;
        stepCleanups.forEach(fn => fn());
        stepCleanups = [];
        body.replaceChildren(...paras.map(p => h("p", {}, p)));
        paper.append(closing);
        actions.replaceChildren(h("button", { class: "jr-btn", type: "button", onClick: next }, "Continue 💌"));
      };
      actions.append(h("button", { class: "jr-skip", type: "button", onClick: finish }, "Show the whole letter"));

      // Type the letter out two characters at a time, pausing between paragraphs
      let pi = 0;
      const typeParagraph = () => {
        if (pi >= paras.length) { finish(); return; }
        const text = paras[pi];
        const p = h("p");
        const typed = document.createTextNode("");
        p.append(typed, h("span", { class: "jr-cursor" }));
        body.append(p);
        let ci = 0;
        const tick = () => {
          ci = Math.min(ci + 2, text.length);
          typed.data = text.slice(0, ci);
          if (ci < text.length) later(tick, 22);
          else later(() => { p.replaceChildren(text); pi += 1; typeParagraph(); }, 450);
        };
        tick();
      };

      section.replaceChildren(paper, actions);
      if (reducedMotion()) finish();
      else typeParagraph();
    };

    const wrapper = h("div", { class: "envelope-wrapper", style: { marginTop: "2rem" } });
    const open = () => {
      if (opened) return;
      opened = true;
      wrapper.classList.add("opened");
      later(showPaper, reducedMotion() ? 0 : 1100);
    };
    wrapper.append(h("div", {
      class: "envelope-container",
      role: "button",
      tabindex: "0",
      "aria-label": "Open the letter",
      onClick: open,
      onKeydown: e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(); } },
    },
      h("div", { class: "envelope-back" }),
      h("div", { class: "letter-preview" },
        h("span", { class: "letter-preview-prompt" }, config.letter.salutation || "My Dearest,"),
        h("span", { class: "letter-preview-sub" }, "Tap to unfold")
      ),
      h("div", { class: "envelope-pocket-left" }),
      h("div", { class: "envelope-pocket-right" }),
      h("div", { class: "envelope-pocket-bottom" }),
      h("div", { class: "envelope-flap" }),
      h("div", { class: "wax-seal" }, h("span", {}, "♥"))
    ));

    section.append(h("div", { class: "jr-center" },
      h("h2", { class: "jr-title" }, "A letter for you"),
      h("p", { class: "jr-sub" }, "Tap the wax seal to open it."),
      wrapper
    ));
    return section;
  }

  function renderReasons() {
    const reasons = config.reasons;
    const need = Math.min(5, reasons.length);
    const revealed = [];
    const progress = h("span", { class: "jr-progress-pill", "aria-live": "polite" }, `0 / ${reasons.length} revealed`);
    const chips = h("div", { class: "jr-chips" });
    const doneNote = h("p", { class: "jr-tease", hidden: true }, "That's just the beginning of the list 💕");
    const cont = h("button", { class: "jr-btn", type: "button", disabled: true, onClick: next }, "Continue");

    const cards = reasons.map((r, i) => {
      const card = h("button", { class: "jr-flip", type: "button", "aria-label": `Reveal reason ${i + 1}` },
        h("div", { class: "jr-flip-inner" },
          h("div", { class: "jr-face" }, h("span", { class: "jr-outline" }, "♡"), h("span", { class: "jr-hint" }, "Tap me")),
          h("div", { class: "jr-face back" }, h("span", { class: "emo" }, r.icon), h("h4", {}, r.title), h("p", {}, r.description))
        )
      );
      card.addEventListener("click", () => {
        if (revealed.includes(i)) return;
        revealed.push(i);
        card.classList.add("on");
        card.setAttribute("aria-label", r.title);
        progress.textContent = `${revealed.length} / ${reasons.length} revealed`;
        chips.append(h("span", { class: "jr-chip" }, `${r.icon} ${r.title}`));
        if (revealed.length >= need) {
          cont.disabled = false;
          doneNote.hidden = false;
        }
      });
      return card;
    });

    return h("section", { class: "jr-step wide step-reasons" },
      h("div", { class: "jr-center" },
        h("h2", { class: "jr-title" }, "Why I Love You"),
        h("p", { class: "jr-sub" }, `Tap to reveal! (At least ${need} to continue)`),
        progress
      ),
      h("div", { class: "jr-reasons", style: { "--cols": String(Math.min(4, Math.max(1, reasons.length))) } }, cards),
      chips,
      h("div", { class: "jr-actions stack" }, doneNote, cont)
    );
  }

  function renderHearts() {
    const target = Math.min(100, Math.max(1, Math.round(Number(config.heartTarget) || 12)));
    let count = 0;
    const fill = h("div", { style: { width: "0%" } });
    const bar = h("div", { class: "jr-bar", role: "progressbar", "aria-valuemin": "0", "aria-valuemax": String(target), "aria-valuenow": "0" }, fill);
    const counter = h("p", { class: "jr-count" }, `0 / ${target}`);
    const tease = h("p", { class: "jr-tease", "aria-live": "polite" }, "Tap the heart to fill it with love!");
    const cont = h("button", { class: "jr-btn", type: "button", disabled: true, onClick: next }, "Continue");
    const heart = h("button", { class: "jr-heart-btn", type: "button", "aria-label": "Tap the heart" }, "❤️");

    heart.addEventListener("click", () => {
      if (count >= target) return;
      count += 1;
      heart.classList.remove("pop");
      void heart.offsetWidth; // restart the pop animation
      heart.classList.add("pop");
      burstAt(heart, count >= target ? 45 : 14);
      fill.style.width = `${(count / target) * 100}%`;
      bar.setAttribute("aria-valuenow", String(count));
      counter.textContent = `${count} / ${target}`;

      if (config.heartUrl) {
        fetch(config.heartUrl, { method: "POST", headers: { "X-CSRFToken": getCsrfToken() } }).catch(() => {});
      }
      if (count >= target) {
        heart.textContent = "💖";
        tease.textContent = "You've filled my heart with love!";
        cont.disabled = false;
      }
    });

    return h("section", { class: "jr-step step-heart-challenge" },
      h("div", { class: "jr-card" },
        h("h2", { class: "jr-title" }, "Send Me Some Love!"),
        h("p", { class: "jr-sub" }, `${name}, fill my heart up — ${target} taps should do it.`),
        h("div", { class: "jr-mt-md" }, heart),
        bar,
        counter,
        tease,
        h("div", { class: "jr-actions" }, cont)
      )
    );
  }

  function renderStory() {
    const events = config.timeline;
    const last = events.length - 1;
    let i = 0;
    const fill = h("div", { class: "fill" });
    const dots = events.map((t, k) => h("button", {
      class: "jr-dot",
      type: "button",
      "aria-label": `${t.dateLabel} ${t.title}`.trim(),
      onClick: () => go(k),
    }));
    const cardSlot = h("div");
    const actions = h("div", { class: "jr-actions" });

    function go(k) {
      i = k;
      const ev = events[i];
      fill.style.width = last ? `${(i / last) * 100}%` : "100%";
      dots.forEach((d, n) => d.classList.toggle("on", n <= i));
      cardSlot.replaceChildren(h("div", { class: "jr-card jr-event" },
        h("div", { class: "jr-icon-lg", "aria-hidden": "true" }, ev.icon),
        ev.dateLabel && h("p", { class: "when jr-mt-sm" }, ev.dateLabel),
        h("h3", { class: "jr-title", style: { fontSize: "2rem" } }, ev.title),
        ev.description && h("p", { class: "jr-sub" }, ev.description)
      ));
      actions.replaceChildren(
        h("button", { class: "jr-btn ghost", type: "button", disabled: i === 0, onClick: () => go(i - 1) }, "← Previous"),
        i < last
          ? h("button", { class: "jr-btn", type: "button", onClick: () => go(i + 1) }, "Next →")
          : h("button", { class: "jr-btn", type: "button", onClick: next }, "Continue")
      );
    }
    go(0);

    return h("section", { class: "jr-step step-timeline" },
      h("div", { class: "jr-center" },
        h("h2", { class: "jr-title" }, "Our Story"),
        h("p", { class: "jr-sub" }, "Our journey through time")
      ),
      h("div", { class: "jr-line" }, fill, dots),
      cardSlot,
      actions
    );
  }

  function renderQuestions() {
    const questions = config.questions.filter(q => q.options.length);
    const dots = questions.map(() => h("span"));
    const slot = h("div");

    function ask(i) {
      const q = questions[i];
      const graded = q.isQuiz && q.correctIndex !== null && q.correctIndex !== undefined;
      dots.forEach((d, k) => d.classList.toggle("on", k <= i));
      const feedback = h("p", { class: "jr-tease", "aria-live": "polite" });
      const actions = h("div", { class: "jr-actions", hidden: true },
        h("button", {
          class: "jr-btn",
          type: "button",
          onClick: () => (i + 1 >= questions.length ? next() : ask(i + 1)),
        }, i + 1 >= questions.length ? "One last thing…" : "Next question")
      );
      const buttons = q.options.map((option, k) => h("button", {
        class: "jr-opt",
        type: "button",
        onClick: () => {
          buttons.forEach(b => { b.disabled = true; });
          if (graded) {
            buttons[q.correctIndex].classList.add("right");
            if (k !== q.correctIndex) buttons[k].classList.add("wrong");
            feedback.textContent = k === q.correctIndex
              ? (q.correctFeedback || "Yes! You know me so well 💕")
              : (q.wrongFeedback || "Not quite — but I love you anyway!");
          } else {
            buttons[k].classList.add("sel");
            feedback.textContent = q.correctFeedback || "Aww, I love that 💕";
          }
          actions.hidden = false;
        },
      }, option));

      slot.replaceChildren(h("div", { class: "jr-card jr-event" },
        h("p", { class: "jr-qlabel" }, `Question ${i + 1} of ${questions.length}`),
        h("h3", { class: "jr-title", style: { fontSize: "1.8rem" } }, q.question),
        h("div", { class: "jr-opts" }, buttons),
        feedback,
        actions
      ));
    }
    ask(0);

    return h("section", { class: "jr-step step-questions" },
      h("div", { class: "jr-qdots", "aria-hidden": "true" }, dots),
      slot
    );
  }

  /* ------------------------------------------------------------------------
     Memories: a card that floats away into a polaroid collage
     ------------------------------------------------------------------------ */
  // The tile currently zoomed in, with its backdrop
  let zoomed = null;
  let musicWasPlaying = false;

  // Zoom a tile back into its place in the collage
  function unzoom() {
    if (!zoomed) return;
    const { tile, backdrop } = zoomed;
    zoomed = null;
    tile.style.transform = "";
    tile.classList.remove("is-zoomed");
    backdrop.classList.remove("on");
    const video = tile.querySelector("video");
    if (video) video.muted = true;
    if (musicWasPlaying && audio) audio.play().catch(() => {});
    musicWasPlaying = false;
    document.body.style.overflow = "";
    // Stay on top until the zoom-out animation has finished
    setTimeout(() => { if (zoomed?.tile !== tile) tile.classList.remove("is-lifted"); }, 450);
  }

  // Grow a tile, in place, to fill most of the screen; videos get their sound
  function zoomIn(tile, backdrop) {
    if (zoomed) { unzoom(); return; }
    const parent = tile.offsetParent.getBoundingClientRect();
    const w = tile.offsetWidth;
    const hgt = tile.offsetHeight;
    const left = parent.left + tile.offsetLeft;
    const top = parent.top + tile.offsetTop;
    const scale = Math.min((window.innerWidth * 0.92) / w, (window.innerHeight * 0.86) / hgt);
    const dx = window.innerWidth / 2 - (left + w / 2);
    const dy = window.innerHeight / 2 - (top + hgt / 2);

    zoomed = { tile, backdrop };
    tile.classList.add("is-lifted", "is-zoomed");
    tile.style.transform = `translate(${dx}px, ${dy}px) scale(${scale})`;
    backdrop.classList.add("on");
    document.body.style.overflow = "hidden";

    const video = tile.querySelector("video");
    if (video) {
      musicWasPlaying = Boolean(audio && !audio.paused);
      if (musicWasPlaying) audio.pause();
      video.muted = false;
      video.play().catch(() => { video.muted = true; video.play().catch(() => {}); });
    }
  }

  document.addEventListener("keydown", e => { if (e.key === "Escape") unzoom(); });

  // Wait until a photo or video knows its size; resolves with width / height
  function aspectOf(media) {
    return new Promise(resolve => {
      const done = () => {
        const w = media.naturalWidth || media.videoWidth;
        const hh = media.naturalHeight || media.videoHeight;
        resolve(w && hh ? w / hh : 4 / 3);
      };
      if ((media.naturalWidth || media.videoWidth)) { done(); return; }
      media.addEventListener(media.tagName === "VIDEO" ? "loadedmetadata" : "load", done, { once: true });
      media.addEventListener("error", () => resolve(4 / 3), { once: true });
      setTimeout(() => resolve(4 / 3), 4000);
    });
  }

  // Split items (by their weighted aspect ratios) into `count` rows of similar total width
  function splitRows(ratios, count) {
    const total = ratios.reduce((a, b) => a + b, 0);
    const rows = Array.from({ length: count }, () => []);
    let before = 0;
    ratios.forEach((ratio, i) => {
      const row = Math.min(count - 1, Math.floor(((before + ratio / 2) / total) * count));
      rows[row].push(i);
      before += ratio;
    });
    return rows.filter(row => row.length);
  }

  /* Fill the screen: try every row count and keep the arrangement whose height best
     matches the space left on screen, without letting tiles get too small or too big.
     Each tile has a random size weight, so tiles in a row are never all the same size. */
  function layoutCollage(collage, tiles, metas) {
    if (!collage.clientWidth) return;
    const phone = collage.clientWidth < 640;
    // Leave room for the tilt so edge tiles don't touch the screen edge
    const width = collage.clientWidth - (phone ? 8 : 40);
    const gap = phone ? 12 : 22;
    const pad = phone ? 12 : 16;      // polaroid border + caption allowance (horizontal)
    const capH = phone ? 34 : 42;     // caption + bottom border (vertical)
    const targetH = Math.max(phone ? 420 : 360, window.innerHeight - (phone ? 240 : 270));
    const minItemH = phone ? 120 : 130;
    const maxRowH = Math.max(minItemH * 1.5, targetH * (phone ? 0.75 : 0.85));
    const ratios = metas.map(m => m.aspect * m.weight);

    let best = null;
    for (let count = 1; count <= tiles.length; count++) {
      const rows = splitRows(ratios, count).map(row => {
        const sum = row.reduce((a, i) => a + ratios[i], 0);
        let base = (width - gap * (row.length - 1) - pad * row.length) / sum;
        const tallest = base * Math.max(...row.map(i => metas[i].weight));
        if (tallest > maxRowH) base *= maxRowH / tallest;   // shrink very tall rows
        const smallest = base * Math.min(...row.map(i => metas[i].weight));
        return { row, base, height: base * Math.max(...row.map(i => metas[i].weight)) + capH, smallest };
      });
      const total = rows.reduce((a, r) => a + r.height, 0) + gap * (rows.length - 1);
      const tooSmall = Math.max(0, ...rows.map(r => minItemH - r.smallest));
      const score = Math.abs(total - targetH) + tooSmall * 120;
      if (!best || score < best.score) best = { rows, score };
    }

    collage.style.gap = `${gap}px`;
    collage.replaceChildren(...best.rows.map(({ row, base }) => {
      const rowEl = h("div", { class: "jr-row", style: { gap: `${gap}px` } });
      row.forEach(i => {
        const frameW = base * metas[i].aspect * metas[i].weight;
        tiles[i].style.width = `${Math.round(frameW + pad)}px`;
        rowEl.append(tiles[i]);
      });
      return rowEl;
    }));
  }

  function renderCollage(section) {
    const items = config.memories;

    // Collage videos play on their own, muted and looping, while any part is on screen
    const observer = "IntersectionObserver" in window
      ? new IntersectionObserver(entries => entries.forEach(entry => {
          if (entry.isIntersecting) entry.target.play().catch(() => {});
          else if (!entry.target.closest(".is-zoomed")) entry.target.pause();
        }), { threshold: 0, rootMargin: "150px 0px" })
      : null;
    stepCleanups.push(() => observer && observer.disconnect());

    const backdrop = h("div", { class: "jr-zoom-backdrop", onClick: unzoom });
    const medias = [];

    const tiles = items.map((item, i) => {
      const caption = [item.caption, item.date].filter(Boolean).join(" · ");
      let media;
      if (item.type === "video") {
        media = h("video", { src: item.url, muted: true, loop: true, playsinline: true, autoplay: true, preload: "auto" });
        media.muted = true; // the attribute alone doesn't mute in every browser
        if (observer) observer.observe(media);
        else media.play().catch(() => {});
      } else {
        media = h("img", { src: item.url, alt: item.caption || "A memory" });
      }
      medias.push(media);

      // Random tilt and offset so the collage looks placed by hand
      const tile = h("button", {
        class: "jr-polaroid",
        type: "button",
        "aria-label": `${item.type === "video" ? "Video" : "Photo"}${item.caption ? `: ${item.caption}` : ""}. Tap to zoom.`,
        style: {
          "--tilt": `${(Math.random() * 8 - 4).toFixed(1)}deg`,
          "--shift": `${Math.round(Math.random() * 20 - 10)}px`,
          animationDelay: reducedMotion() ? "0s" : `${Math.min(i, 14) * 80}ms`,
        },
      },
        h("span", { class: "frame" }, media),
        caption ? h("span", { class: "cap" }, caption) : h("span", { class: "cap cap-empty", "aria-hidden": "true" })
      );
      tile.addEventListener("click", e => {
        e.stopPropagation();
        if (zoomed?.tile === tile) return;
        zoomIn(tile, backdrop);
      });
      return tile;
    });

    // A tap anywhere outside the zoomed tile zooms it back out
    const onOutsideClick = () => unzoom();
    document.addEventListener("click", onOutsideClick);
    stepCleanups.push(() => document.removeEventListener("click", onOutsideClick));

    const collage = h("div", { class: "jr-collage" }, h("p", { class: "jr-sub jr-collage-loading" }, "Gathering our memories…"));

    section.classList.add("wide");
    section.replaceChildren(
      h("div", { class: "jr-center" },
        h("h2", { class: "jr-title" }, config.memoriesTitle || "Our Memories"),
        h("p", { class: "jr-sub" }, "Tap any of them to see it up close.")
      ),
      collage,
      backdrop,
      h("div", { class: "jr-actions" }, h("button", { class: "jr-btn", type: "button", onClick: e => { e.stopPropagation(); unzoom(); next(); } }, "One last thing… 💖"))
    );

    // Lay out once every item knows its shape, and again when the screen size changes
    Promise.all(medias.map(aspectOf)).then(aspects => {
      if (!collage.isConnected) return;
      const metas = aspects.map(aspect => ({ aspect, weight: 0.7 + Math.random() * 0.6 }));
      layoutCollage(collage, tiles, metas);
      collage.classList.add("ready");

      let timer = null;
      const onResize = () => {
        clearTimeout(timer);
        timer = setTimeout(() => { unzoom(); layoutCollage(collage, tiles, metas); }, 150);
      };
      window.addEventListener("resize", onResize);
      stepCleanups.push(() => { clearTimeout(timer); window.removeEventListener("resize", onResize); });
    });
  }

  function renderMemories() {
    const items = config.memories;
    const photos = items.filter(m => m.type === "photo").length;
    const videos = items.length - photos;
    const summary = [
      photos && `${photos} ${photos === 1 ? "photo" : "photos"}`,
      videos && `${videos} ${videos === 1 ? "video" : "videos"}`,
    ].filter(Boolean).join(" · ");

    const section = h("section", { class: "jr-step step-memories" });
    const card = h("div", { class: "jr-card jr-memories-card" },
      h("span", { class: "jr-big-heart", "aria-hidden": "true" }, "📸"),
      h("h2", { class: "jr-title" }, config.memoriesTitle || "Our Memories"),
      h("p", { class: "jr-sub" }, "A few moments I never want to forget."),
      h("p", { class: "jr-qlabel jr-mt-sm" }, summary),
      h("div", { class: "jr-actions" }, h("button", {
        class: "jr-btn",
        type: "button",
        onClick: () => {
          card.classList.add("leaving");
          later(() => renderCollage(section), reducedMotion() ? 0 : 550);
        },
      }, "Open our memories ✨"))
    );
    section.append(card);
    return section;
  }

  /* ------------------------------------------------------------------------
     Live counter on the final screen
     ------------------------------------------------------------------------ */
  function parseLocalDate(value) {
    const m = /^(\d{4})-(\d{2})-(\d{2})(?:T(\d{2}):(\d{2})(?::(\d{2}))?)?/.exec(value || "");
    if (!m) return null;
    return new Date(+m[1], +m[2] - 1, +m[3], +(m[4] || 0), +(m[5] || 0), +(m[6] || 0));
  }

  function renderCounter() {
    const date = parseLocalDate(config.anniversaryDate);
    if (!date || letterType === "SORRY") return null;

    const formatDay = d => d.toLocaleDateString(undefined, { day: "numeric", month: "long" });
    const formatFull = d => d.toLocaleDateString(undefined, { day: "numeric", month: "long", year: "numeric" });
    const label = h("p", { class: "lbl" });
    const note = h("p", { class: "note" });
    const nums = ["Days", "Hours", "Minutes", "Seconds"].map(() => h("span", { class: "n" }, "0"));
    const tiles = h("div", { class: "jr-tiles" },
      ["Days", "Hours", "Minutes", "Seconds"].map((unit, i) => h("div", { class: "jr-tile" }, nums[i], h("span", { class: "u" }, unit)))
    );

    const showDuration = ms => {
      const total = Math.max(0, Math.floor(ms / 1000));
      const days = Math.floor(total / 86400);
      nums[0].textContent = days.toLocaleString();
      nums[1].textContent = String(Math.floor((total % 86400) / 3600)).padStart(2, "0");
      nums[2].textContent = String(Math.floor((total % 3600) / 60)).padStart(2, "0");
      nums[3].textContent = String(total % 60).padStart(2, "0");
      return days;
    };

    const update = () => {
      const now = new Date();
      if (letterType === "BIRTHDAY") {
        const isToday = now.getMonth() === date.getMonth() && now.getDate() === date.getDate();
        let nextBirthday = new Date(now.getFullYear(), date.getMonth(), date.getDate());
        if (!isToday && nextBirthday <= now) nextBirthday = new Date(now.getFullYear() + 1, date.getMonth(), date.getDate());
        const age = date.getFullYear() >= 1900 && date < now ? nextBirthday.getFullYear() - date.getFullYear() : null;
        if (isToday) {
          showDuration(0);
          label.textContent = "Happy Birthday! 🎂";
          note.textContent = age ? `Happy ${age}th birthday!` : "Today is all about you.";
          return;
        }
        const days = showDuration(nextBirthday - now);
        label.textContent = "Counting down to your birthday 🎂";
        note.textContent = (age ? `Turning ${age} on ${formatDay(nextBirthday)}` : `Your big day: ${formatDay(nextBirthday)}`)
          + ` · ${(days + 1).toLocaleString()} sleeps to go`;
        return;
      }

      const diff = now - date;
      if (diff < 0) {
        const days = showDuration(-diff);
        label.textContent = "Counting down to our day";
        note.textContent = `${(days + 1).toLocaleString()} days to go · ${formatFull(date)}`;
        return;
      }
      const days = showDuration(diff);
      if (letterType === "OTHER") {
        label.textContent = "Since our special day";
        note.textContent = `Since ${formatFull(date)}`;
      } else {
        label.textContent = "Our time together";
        note.textContent = `${days.toLocaleString()} sunrises waking up in love · since ${formatFull(date)}`;
      }
    };
    update();
    every(update, 1000);

    return h("div", { class: "jr-counter" }, label, tiles, note);
  }

  function renderFinal() {
    const heart = h("button", { class: "jr-heart-btn", type: "button", "aria-label": "Send one more heart" }, "💖");
    heart.addEventListener("click", () => burstAt(heart, 30));
    later(() => burstAt(heart, 50), 400);


    return h("section", { class: "jr-step step-final" },
      h("div", { class: "jr-card" },
        heart,
        h("h2", { class: "jr-title" }, config.finalHeading || "You Are My Forever"),
        h("p", { class: "jr-script" }, name),
        h("p", { class: "jr-sub" }, config.finalMessage || "Thank you for being you. I love you more than words can say."),
        renderCounter(),
        config.letter.signature && h("p", { class: "jr-script jr-mt-md" }, `— ${config.letter.signature}`),
        h("div", { class: "jr-actions" }, h("button", { class: "jr-skip", type: "button", onClick: () => show("welcome") }, "Start again"))
      )
    );
  }

  const RENDERERS = {
    welcome: renderWelcome,
    love: renderLoveQuestion,
    letter: renderLetter,
    reasons: renderReasons,
    hearts: renderHearts,
    story: renderStory,
    questions: renderQuestions,
    memories: renderMemories,
    final: renderFinal,
  };

  startAmbientCanvas();
  setUpMusic();
  show("welcome");
})();
