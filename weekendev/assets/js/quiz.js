/* Weekendev — AI & Google visibility check (client-side only, nothing is sent anywhere) */
(function () {
  "use strict";
  var root = document.querySelector("[data-quiz]");
  if (!root) return;

  var Q = [
    { cat: "Google Business Profile", q: "Is your Google Business Profile complete, with photos, hours, services and a description?", why: "For local searches, your profile is often the first (and only) thing customers see.",
      fix: ["Complete your Google Business Profile", "Fill in every field, add 10+ real photos and list each service. It's the fastest local win there is."] },
    { cat: "Reviews", q: "Do you have 20+ Google reviews from the past year, and reply to them?", why: "Recent reviews are one of the strongest signals for both Maps rankings and AI recommendations.",
      fix: ["Build a steady review engine", "Ask every happy customer with a short link and reply to every review. AI tools quote review themes directly."] },
    { cat: "Website speed", q: "Does your website load in under 3 seconds on a phone?", why: "Slow sites lose visitors and rankings. Most of your customers are on mobile.",
      fix: ["Speed up your website", "Compress images, trim heavy plugins and use fast hosting. Aim to pass Google's Core Web Vitals."] },
    { cat: "Site structure", q: "Does each of your main services have its own dedicated page?", why: "One page per service lets Google and AI match you to specific searches and questions.",
      fix: ["Give every service its own page", "Dedicated, answer-first service pages are what search engines and AI quote when recommending you."] },
    { cat: "Consistency", q: "Are your business name, address and phone number identical everywhere online?", why: "Inconsistent details confuse search engines and make AI less confident about who you are.",
      fix: ["Clean up your business listings", "Make your name, address and phone match exactly across your site, Google, Apple Maps, Bing and directories."] },
    { cat: "Structured data", q: "Does your website use schema markup (structured data)?", why: "Schema tells machines exactly what you do, where and for whom. Not sure? That usually means no.",
      fix: ["Add schema markup", "LocalBusiness, Service and FAQ schema help Google and AI understand and cite your business accurately."] },
    { cat: "Reputation", q: "Are you mentioned on other trusted sites: directories, local news or industry websites?", why: "AI assistants lean heavily on what other sites say about you, not just your own website.",
      fix: ["Earn mentions beyond your website", "Get listed on respected directories and pursue local press, partner and industry mentions."] },
    { cat: "AI visibility", q: "If you ask ChatGPT for \"the best [your service] in [your suburb]\", are you mentioned?", why: "Try it now in another tab. This is exactly what a growing number of customers are doing.",
      fix: ["Optimise for AI search", "Make your expertise easy for AI to access, understand, trust and quote. This is where most small businesses are invisible today."] }
  ];
  var OPTS = [
    { label: "Yes", pts: 12.5, key: "1" },
    { label: "Partly / sometimes", pts: 6, key: "2" },
    { label: "No", pts: 0, key: "3" },
    { label: "Not sure", pts: 0, key: "4" }
  ];
  var answers = [];
  var idx = 0;

  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  function renderQ() {
    var item = Q[idx];
    var pct = (idx / Q.length) * 100;
    root.innerHTML =
      '<div class="quiz__progress" aria-hidden="true"><i style="width:' + pct + '%"></i></div>' +
      '<div class="quiz__slide">' +
        '<div class="quiz__meta"><span>' + esc(item.cat) + '</span><span>' + (idx + 1) + " / " + Q.length + "</span></div>" +
        '<h2 class="quiz__q" tabindex="-1">' + esc(item.q) + "</h2>" +
        '<p class="quiz__why">' + esc(item.why) + "</p>" +
        '<div class="quiz__opts" role="group" aria-label="Your answer">' +
          OPTS.map(function (o, i) { return '<button type="button" class="quiz__opt" data-i="' + i + '">' + esc(o.label) + "<kbd>" + o.key + "</kbd></button>"; }).join("") +
        "</div>" +
        (idx > 0 ? '<button type="button" class="link-arrow quiz__back" style="margin-top:1.25rem;align-self:flex-start;font-size:.9rem">← Back</button>' : "") +
      "</div>";
    root.querySelectorAll(".quiz__opt").forEach(function (b) { b.addEventListener("click", function () { pick(parseInt(b.getAttribute("data-i"), 10), b); }); });
    var back = root.querySelector(".quiz__back");
    if (back) back.addEventListener("click", function () { idx--; answers.pop(); renderQ(); });
    var h = root.querySelector(".quiz__q"); if (h && idx > 0) h.focus({ preventScroll: true });
  }

  var locked = false;
  function pick(i, btn) {
    if (locked) return; locked = true;
    if (btn) btn.classList.add("is-picked");
    answers[idx] = i;
    setTimeout(function () {
      locked = false;
      idx++;
      if (idx < Q.length) renderQ(); else renderResult();
    }, 280);
  }

  document.addEventListener("keydown", function (e) {
    if (idx >= Q.length || !root.querySelector(".quiz__opt")) return;
    var n = parseInt(e.key, 10);
    if (n >= 1 && n <= OPTS.length && !/input|textarea|select/i.test(document.activeElement.tagName)) {
      pick(n - 1, root.querySelectorAll(".quiz__opt")[n - 1]);
    }
  });

  function renderResult() {
    var score = Math.round(answers.reduce(function (s, a) { return s + OPTS[a].pts; }, 0));
    var band, msg;
    if (score < 35) { band = "Mostly invisible"; msg = "Right now, most customers searching for what you do are finding competitors first. The upside: the fixes below are very achievable, and they compound quickly."; }
    else if (score < 65) { band = "Partly visible"; msg = "You've got some foundations in place, but there are clear gaps that are costing you calls. A few focused fixes could make a real difference within weeks."; }
    else if (score < 88) { band = "Strong foundations"; msg = "You're ahead of most small businesses. The next step is turning that into consistent AI recommendations and top-three map rankings."; }
    else { band = "Highly visible"; msg = "Excellent work. Your job now is to protect your position and convert more of that visibility into enquiries. Let's make sure you stay there."; }

    // weakest answers first: No / Not sure, then Partly
    var order = answers.map(function (a, i) { return { i: i, w: OPTS[a].pts }; })
      .filter(function (x) { return x.w < 12.5; })
      .sort(function (a, b) { return a.w - b.w || a.i - b.i; })
      .slice(0, 3);
    var recs = order.length ? order.map(function (x) { return "<li><b>" + esc(Q[x.i].fix[0]) + "</b>" + esc(Q[x.i].fix[1]) + "</li>"; }).join("")
      : "<li><b>Keep the momentum</b>Track your AI mentions monthly and keep earning fresh reviews and mentions.</li>";

    try { sessionStorage.setItem("wd-visibility-score", String(score)); } catch (e) { /* ignore */ }

    root.innerHTML =
      '<div class="quiz__progress" aria-hidden="true"><i style="width:100%"></i></div>' +
      '<div class="quiz__slide" aria-live="polite">' +
        '<span class="result-band">' + band + "</span>" +
        '<div style="display:flex;align-items:baseline;gap:.5rem;margin-top:1.25rem"><b class="quiz__score" style="font-size:clamp(4.5rem,3rem + 5vw,7.5rem);font-weight:600;letter-spacing:-.06em;line-height:.9">0</b><span class="mono muted">/ 100</span></div>' +
        '<p class="quiz__why" style="font-size:1.08rem;color:var(--ink)">' + msg + "</p>" +
        '<h3 class="h3" style="margin-top:2rem;font-size:1.2rem">Your top ' + Math.max(order.length, 1) + " " + (order.length === 1 ? "fix" : "fixes") + "</h3>" +
        '<ol class="recs">' + recs + "</ol>" +
        '<div class="btn-row" style="margin-top:2rem">' +
          '<a class="btn" href="/contact/?topic=audit">Get help with these fixes <span class="btn__ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 5l7 7-7 7"/></svg></span></a>' +
          '<button type="button" class="btn btn--ghost quiz__restart">Retake</button>' +
        "</div>" +
        '<p class="form__fine" style="margin-top:1rem">Your answers stay in your browser. Nothing is sent or stored unless you contact me.</p>' +
      "</div>";

    var el = root.querySelector(".quiz__score");
    if (window.gsap && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      var o = { v: 0 }; gsap.to(o, { v: score, duration: 1.6, ease: "power3.out", onUpdate: function () { el.textContent = Math.round(o.v); } });
    } else el.textContent = score;
    root.querySelector(".quiz__restart").addEventListener("click", function () { idx = 0; answers = []; renderQ(); });
  }

  renderQ();
})();
