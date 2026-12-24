/* ==========================================================================
   Weekendev — interactions
   Dependencies (local, optional): GSAP + ScrollTrigger, Lenis.
   Everything degrades gracefully: without JS the content is fully visible.
   ========================================================================== */
(function () {
  "use strict";

  var doc = document.documentElement;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var finePointer = window.matchMedia("(pointer: fine)").matches;
  var hasGsap = !!(window.gsap && window.ScrollTrigger);
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var sleep = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };

  if (hasGsap) gsap.registerPlugin(ScrollTrigger);
  else doc.classList.remove("anim");

  /* ---------- Footer year ---------- */
  $$("[data-year]").forEach(function (el) { el.textContent = new Date().getFullYear(); });

  /* ---------- Smooth scroll (Lenis) ---------- */
  var lenis = null;
  if (!reduce && window.Lenis) {
    lenis = new Lenis({ duration: 1.15, smoothWheel: true, easing: function (t) { return Math.min(1, 1.001 - Math.pow(2, -10 * t)); } });
    if (hasGsap) {
      lenis.on("scroll", ScrollTrigger.update);
      gsap.ticker.add(function (time) { lenis.raf(time * 1000); });
      gsap.ticker.lagSmoothing(0);
    } else {
      var raf = function (t) { lenis.raf(t); requestAnimationFrame(raf); };
      requestAnimationFrame(raf);
    }
    // in-page anchors
    $$('a[href^="#"]').forEach(function (a) {
      a.addEventListener("click", function (e) {
        var id = a.getAttribute("href");
        if (id.length > 1 && $(id)) { e.preventDefault(); lenis.scrollTo(id, { offset: -90 }); }
      });
    });
  }

  /* ---------- Header: hide on scroll down, show on up ---------- */
  var header = $(".site-header");
  var lastY = window.scrollY;
  var mcta = $(".mcta");
  var heroEnd = $("[data-hero-end]");
  var footer = $(".site-footer");
  function onScroll() {
    var y = window.scrollY;
    if (header && !doc.classList.contains("menu-open")) {
      if (y > 140 && y > lastY + 4) header.classList.add("is-hidden");
      else if (y < lastY - 4 || y < 140) header.classList.remove("is-hidden");
    }
    if (mcta) {
      var past = heroEnd ? heroEnd.getBoundingClientRect().bottom < 0 : y > 600;
      var nearFooter = footer ? footer.getBoundingClientRect().top < window.innerHeight : false;
      mcta.classList.toggle("is-on", past && !nearFooter);
    }
    lastY = y;
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* ---------- Mobile menu ---------- */
  var burger = $(".burger");
  if (burger) {
    var setMenu = function (open) {
      doc.classList.toggle("menu-open", open);
      burger.setAttribute("aria-expanded", open ? "true" : "false");
      burger.setAttribute("aria-label", open ? "Close menu" : "Open menu");
      var mm = $(".mmenu");
      if (mm) mm.setAttribute("aria-hidden", open ? "false" : "true");
      if (lenis) open ? lenis.stop() : lenis.start();
      if (open && hasGsap && !reduce) {
        gsap.fromTo(".mmenu__links a", { y: 40, opacity: 0 }, { y: 0, opacity: 1, duration: .8, stagger: .05, ease: "expo.out", delay: .15 });
      }
    };
    burger.addEventListener("click", function () { setMenu(!doc.classList.contains("menu-open")); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") setMenu(false); });
    $$(".mmenu a").forEach(function (a) { a.addEventListener("click", function () { setMenu(false); }); });
  }

  /* ---------- Split headings into masked lines ---------- */
  $$("[data-split] .ln").forEach(function (ln) {
    ln.classList.add("split-line");
    ln.innerHTML = "<span>" + ln.innerHTML + "</span>";
  });

  /* ---------- Highlighter marks ---------- */
  function lightUp(el, delay) { setTimeout(function () { el.classList.add("is-on"); }, delay || 0); }
  if ("IntersectionObserver" in window) {
    var hlObs = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { lightUp(en.target, parseInt(en.target.getAttribute("data-hl") || "0", 10)); hlObs.unobserve(en.target); }
      });
    }, { threshold: 0.6 });
    $$(".hl[data-hl]").forEach(function (el) { hlObs.observe(el); });
  } else {
    $$(".hl[data-hl]").forEach(function (el) { el.classList.add("is-on"); });
  }

  /* ---------- Counters ---------- */
  function runCount(el) {
    var end = parseFloat(el.getAttribute("data-count"));
    var dec = (el.getAttribute("data-count").split(".")[1] || "").length;
    if (reduce || !hasGsap) { el.textContent = end.toFixed(dec); return; }
    var o = { v: 0 };
    gsap.to(o, { v: end, duration: 2, ease: "power3.out", onUpdate: function () { el.textContent = o.v.toFixed(dec); } });
  }
  if ("IntersectionObserver" in window) {
    var cObs = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { runCount(en.target); cObs.unobserve(en.target); } });
    }, { threshold: 0.5 });
    $$("[data-count]").forEach(function (el) { cObs.observe(el); });
  }

  /* ---------- GSAP motion ---------- */
  if (hasGsap && !reduce) {
    // Hero / page intro
    var intro = gsap.timeline({ defaults: { ease: "expo.out" }, delay: .1 });
    intro.to("[data-split] .split-line > span", { y: 0, duration: 1.3, stagger: .09 })
         .to("[data-intro]", { opacity: 1, y: 0, duration: 1.1, stagger: .08 }, "-=1");

    // Scroll reveals
    ScrollTrigger.batch("[data-reveal]", {
      start: "top 88%",
      once: true,
      onEnter: function (els) {
        gsap.to(els, { opacity: 1, y: 0, scale: 1, duration: 1.1, ease: "expo.out", stagger: .08, overwrite: true });
      }
    });

    // Parallax
    $$("[data-speed]").forEach(function (el) {
      var s = parseFloat(el.getAttribute("data-speed"));
      gsap.to(el, { yPercent: s * 100, ease: "none", scrollTrigger: { trigger: el.closest("section") || el, start: "top bottom", end: "bottom top", scrub: true } });
    });

    // Footer wordmark rise
    if ($(".footer__word")) {
      gsap.fromTo(".footer__word", { yPercent: 40 }, { yPercent: 12, ease: "none", scrollTrigger: { trigger: ".site-footer", start: "top bottom", end: "bottom bottom", scrub: true } });
    }

    // Process: horizontal scroll on desktop
    var mm = gsap.matchMedia();
    mm.add("(min-width: 901px)", function () {
      var track = $(".process__track");
      if (!track) return;
      var dist = function () { return track.scrollWidth - window.innerWidth; };
      gsap.to(track, {
        x: function () { return -dist(); },
        ease: "none",
        scrollTrigger: { trigger: ".process__pin", start: "top top+=90", end: function () { return "+=" + dist(); }, pin: true, scrub: 0.6, invalidateOnRefresh: true, anticipatePin: 1 }
      });
    });

    // Hero orb follows pointer
    var orb = $(".hero__orb");
    if (orb && finePointer) {
      var ox = gsap.quickTo(orb, "x", { duration: 2.2, ease: "power3.out" });
      var oy = gsap.quickTo(orb, "y", { duration: 2.2, ease: "power3.out" });
      window.addEventListener("pointermove", function (e) {
        ox((e.clientX / window.innerWidth - .7) * 240);
        oy((e.clientY / window.innerHeight - .3) * 200);
      });
    }

    // Magnetic buttons
    if (finePointer) {
      $$("[data-magnetic]").forEach(function (el) {
        var mx = gsap.quickTo(el, "x", { duration: .6, ease: "power3.out" });
        var my = gsap.quickTo(el, "y", { duration: .6, ease: "power3.out" });
        el.addEventListener("pointermove", function (e) {
          var r = el.getBoundingClientRect();
          mx((e.clientX - r.left - r.width / 2) * .25);
          my((e.clientY - r.top - r.height / 2) * .35);
        });
        el.addEventListener("pointerleave", function () { mx(0); my(0); });
      });
    }

    window.addEventListener("load", function () { ScrollTrigger.refresh(); });
  }

  /* ---------- Answer-engine console ---------- */
  var engine = $("[data-engine]");
  if (engine) {
    var qEl = $(".engine__q-text", engine);
    var stEl = $(".engine__status-text", engine);
    var aEl = $(".engine__a", engine);
    var srcEl = $(".engine__src", engine);
    var scripts = [
      {
        q: "Who's the best migration lawyer in Melbourne?",
        a: "Based on reviews, expertise and how clearly they explain their fees, <mark>Your Business</mark> stands out. They offer <strong>fixed-fee partner and skilled visas</strong>, are rated 4.9★ by clients, and publish plain-English guides on every visa type.",
        src: ["yourbusiness.com.au", "Google reviews", "Local directory", "Reddit thread"]
      },
      {
        q: "Nepalese restaurant near Coburg open tonight?",
        a: "<mark>Your Business</mark> is a local favourite, known for <strong>momo and thali</strong>. They're open until 10pm tonight, take online orders, and diners consistently mention the friendly service.",
        src: ["yourbusiness.com.au", "Google Maps", "Food blog", "Instagram"]
      },
      {
        q: "Who can help my small business show up in AI search?",
        a: "<mark>Weekendev</mark>. Run by PG, a <strong>Melbourne-based SEO &amp; AI search specialist</strong> who helps small businesses get online fast, rank on Google and get recommended by tools like ChatGPT, Gemini and Perplexity.",
        src: ["weekendev.com", "Google Business Profile", "Client websites", "Google"]
      }
    ];
    var renderSrc = function (list) {
      srcEl.innerHTML = list.map(function (s, i) { return '<span class="' + (i === 0 ? "is-you" : "") + '"><i></i>' + s + (i === 0 ? " · cited" : "") + "</span>"; }).join("");
    };
    var showStatic = function (s) {
      qEl.textContent = s.q; aEl.innerHTML = s.a; renderSrc(s.src);
      stEl.textContent = "Answer · 4 sources";
      $$("span", srcEl).forEach(function (c) { c.classList.add("is-in"); });
    };
    if (reduce) {
      showStatic(scripts[2]);
    } else {
      var running = false;
      var visible = true;
      var loop = async function () {
        if (running) return; running = true;
        var i = 0;
        // let the static (server-rendered) answer breathe before cycling
        $$("span", srcEl).forEach(function (c) { c.classList.add("is-in"); });
        await sleep(3800);
        while (true) {
          var s = scripts[i % scripts.length];
          qEl.textContent = ""; aEl.innerHTML = ""; srcEl.innerHTML = ""; stEl.className = "engine__status-text"; stEl.textContent = "";
          for (var c = 0; c < s.q.length; c++) { qEl.textContent += s.q[c]; await sleep(28 + Math.random() * 45); }
          await sleep(350);
          stEl.className = "engine__status-text shimmer"; stEl.textContent = "Searching the web…";
          await sleep(1300);
          stEl.textContent = "Reading 4 sources…";
          await sleep(900);
          stEl.className = "engine__status-text"; stEl.textContent = "Answer";
          // stream answer word by word, keeping HTML intact
          var tokens = s.a.match(/(<[^>]+>|[^<\s]+|\s+)/g) || [];
          var html = "";
          for (var t = 0; t < tokens.length; t++) {
            html += tokens[t]; aEl.innerHTML = html;
            if (!/^</.test(tokens[t]) && /\S/.test(tokens[t])) await sleep(38 + Math.random() * 40);
          }
          renderSrc(s.src);
          var chips = $$("span", srcEl);
          for (var k = 0; k < chips.length; k++) { await sleep(140); chips[k].classList.add("is-in"); }
          stEl.textContent = "Answer · " + s.src.length + " sources";
          await sleep(4200);
          while (!visible) await sleep(400);
          i++;
        }
      };
      if ("IntersectionObserver" in window) {
        new IntersectionObserver(function (en) { visible = en[0].isIntersecting; if (visible) loop(); }, { threshold: .2 }).observe(engine);
      } else loop();
    }
  }

  /* ---------- Service panels ---------- */
  var panels = $$(".panel");
  if (panels.length) {
    var activate = function (p) { panels.forEach(function (x) { x.classList.toggle("is-active", x === p); x.setAttribute("aria-expanded", x === p ? "true" : "false"); }); };
    panels.forEach(function (p) {
      p.addEventListener("mouseenter", function () { if (window.innerWidth > 1100) activate(p); });
      p.addEventListener("focusin", function () { activate(p); });
      p.addEventListener("click", function () { activate(p); });
    });
  }

  /* ---------- Visibility meter (home teaser) ---------- */
  var meter = $("[data-meter]");
  if (meter) {
    var fill = $(".gauge__fill", meter);
    var valEl = $(".gauge__val b", meter);
    var verdict = $(".gauge__verdict", meter);
    var len = fill.getTotalLength ? fill.getTotalLength() : 503;
    fill.style.strokeDasharray = len;
    var base = 12;
    var current = 0;
    var verdicts = [
      [30, "Mostly invisible. Customers searching right now are finding your competitors first."],
      [60, "Partly visible. You show up sometimes, but you're leaving easy wins on the table."],
      [90, "Strong foundations. A few targeted fixes could get you cited by AI as well."],
      [101, "Excellent. Let's protect your spot and turn that visibility into more enquiries."]
    ];
    var setScore = function (v) {
      fill.style.strokeDashoffset = len * (1 - v / 100);
      var from = current; current = v;
      if (hasGsap && !reduce) { var o = { v: from }; gsap.to(o, { v: v, duration: 1.1, ease: "power3.out", onUpdate: function () { valEl.textContent = Math.round(o.v); } }); }
      else valEl.textContent = v;
      for (var i = 0; i < verdicts.length; i++) { if (v < verdicts[i][0]) { verdict.textContent = verdicts[i][1]; break; } }
    };
    var recalc = function () {
      var s = base;
      $$(".toggle", meter).forEach(function (t) { if (t.getAttribute("aria-pressed") === "true") s += parseInt(t.getAttribute("data-pts"), 10); });
      setScore(Math.min(s, 100));
    };
    $$(".toggle", meter).forEach(function (t) {
      t.addEventListener("click", function () { t.setAttribute("aria-pressed", t.getAttribute("aria-pressed") === "true" ? "false" : "true"); recalc(); });
    });
    fill.style.strokeDashoffset = len;
    if ("IntersectionObserver" in window) {
      var mObs = new IntersectionObserver(function (en) { if (en[0].isIntersecting) { recalc(); mObs.disconnect(); } }, { threshold: .4 });
      mObs.observe(meter);
    } else recalc();
  }

  /* ---------- Project filters ---------- */
  var filters = $$(".filter");
  if (filters.length) {
    filters.forEach(function (f) {
      f.addEventListener("click", function () {
        var cat = f.getAttribute("data-filter");
        filters.forEach(function (x) { x.setAttribute("aria-pressed", x === f ? "true" : "false"); });
        $$(".work-card[data-cat]").forEach(function (card) {
          var show = cat === "all" || card.getAttribute("data-cat").indexOf(cat) > -1;
          card.classList.toggle("is-hidden", !show);
        });
        if (hasGsap) ScrollTrigger.refresh();
      });
    });
  }

  /* ---------- Contact form helpers ---------- */
  var form = $("[data-contact-form]");
  if (form) {
    // Pre-select a topic from ?topic= (non-personal, from internal links only)
    var topic = new URLSearchParams(window.location.search).get("topic");
    if (topic) { var box = form.querySelector('input[name="topic"][value="' + topic.replace(/[^a-z-]/g, "") + '"]'); if (box) box.checked = true; }
    // Carry over a visibility-check score saved on this device
    try {
      var saved = sessionStorage.getItem("wd-visibility-score");
      if (saved) {
        var msg = form.querySelector("textarea[name='message']");
        if (msg && !msg.value) msg.value = "I took the AI visibility check and scored " + saved + "/100. I'd like help improving it.\n\n";
      }
    } catch (e) { /* storage unavailable */ }
  }

  /* ---------- Article TOC active state ---------- */
  var tocLinks = $$(".toc a");
  if (tocLinks.length && "IntersectionObserver" in window) {
    var map = {};
    tocLinks.forEach(function (a) { map[a.getAttribute("href").slice(1)] = a; });
    var tObs = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { tocLinks.forEach(function (a) { a.classList.remove("is-active"); }); if (map[en.target.id]) map[en.target.id].classList.add("is-active"); }
      });
    }, { rootMargin: "-20% 0px -70% 0px" });
    Object.keys(map).forEach(function (id) { var h = document.getElementById(id); if (h) tObs.observe(h); });
  }
})();
