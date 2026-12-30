(function () {
  const dialog = document.querySelector("#search-dialog");
  const input = document.querySelector("#search-input");
  const results = document.querySelector("#search-results");
  const openBtn = document.querySelector("#search-open");
  const dataNode = document.querySelector("#search-index");
  if (!dialog || !input || !results || !dataNode) return;

  const posts = JSON.parse(dataNode.textContent);
  let active = 0;

  function render(query) {
    const q = query.trim().toLowerCase();
    const matches = posts.filter((post) => {
      if (!q) return true;
      return (post.title + " " + post.category + " " + post.series + " " + post.description)
        .toLowerCase()
        .includes(q);
    }).slice(0, 30);
    active = 0;
    results.innerHTML = "";
    if (!matches.length) {
      const empty = document.createElement("li");
      empty.dataset.testid = "search-empty";
      empty.className = "px-3 py-2 text-zinc-500";
      empty.textContent = "No guides match that search.";
      results.appendChild(empty);
      return;
    }
    matches.forEach((post, index) => {
      const item = document.createElement("li");
      const link = document.createElement("a");
      link.href = post.url;
      link.className = "block rounded-lg px-3 py-2 text-inherit no-underline hover:bg-indigo-50 aria-selected:bg-indigo-50";
      link.dataset.testid = "search-result";
      link.setAttribute("aria-selected", index === 0 ? "true" : "false");
      const title = document.createElement("strong");
      title.textContent = post.title;
      const meta = document.createElement("small");
      meta.className = "block text-sm text-zinc-500";
      meta.textContent = post.category + " · " + post.series;
      const detail = document.createElement("small");
      detail.className = "block text-sm text-zinc-500";
      detail.textContent = post.description;
      link.append(title, meta, detail);
      item.appendChild(link);
      results.appendChild(item);
    });
  }

  function openSearch() {
    dialog.showModal();
    input.value = "";
    render("");
    input.focus();
  }

  openBtn?.addEventListener("click", openSearch);
  input.addEventListener("input", () => render(input.value));
  document.addEventListener("keydown", (event) => {
    const key = event.key.toLowerCase();
    if ((event.metaKey || event.ctrlKey) && key === "k") {
      event.preventDefault();
      if (dialog.open) dialog.close();
      else openSearch();
    }
  });
})();

(function () {
  const drops = document.querySelectorAll("details.nav-drop");
  if (!drops.length) return;

  function closeAll(except) {
    drops.forEach((drop) => {
      if (drop !== except) drop.removeAttribute("open");
    });
  }

  drops.forEach((drop) => {
    drop.addEventListener("toggle", () => {
      if (drop.open) closeAll(drop);
    });
    drop.querySelectorAll(".nav-drop-panel a").forEach((link) => {
      link.addEventListener("click", () => {
        drop.removeAttribute("open");
      });
    });
  });

  document.addEventListener("click", (event) => {
    drops.forEach((drop) => {
      if (!drop.contains(event.target)) drop.removeAttribute("open");
    });
  });
})();

(function () {
  const node = document.querySelector("#home-quotes");
  const text = document.querySelector("#home-quote-text");
  const meter = document.querySelector("#quote-meter");
  const bar = document.querySelector("#quote-bar");
  if (!node || !text) return;
  const quotes = JSON.parse(node.textContent);
  if (quotes.length < 2) return;
  let index = 0;
  const pause = 7000;

  function fillBar() {
    if (!bar || typeof bar.getTotalLength !== "function") return;
    const length = bar.getTotalLength();
    bar.style.transition = "none";
    bar.style.strokeDasharray = String(length);
    bar.style.strokeDashoffset = String(length);
    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        bar.style.transition = "stroke-dashoffset " + pause + "ms linear";
        bar.style.strokeDashoffset = "0";
      });
    });
  }

  function show(next) {
    index = (next + quotes.length) % quotes.length;
    text.textContent = quotes[index];
    fillBar();
  }

  if (meter) meter.removeAttribute("hidden");
  let timer = 0;
  function start() {
    clearInterval(timer);
    fillBar();
    timer = setInterval(() => show(index + 1), pause);
  }
  const box = document.querySelector(".quote-box");
  box.addEventListener("mouseenter", () => {
    clearInterval(timer);
    if (bar) bar.style.transition = "none";
  });
  box.addEventListener("mouseleave", start);
  show(0);
  start();
})();
