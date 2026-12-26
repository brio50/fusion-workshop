// The bulb switches light and dark, and the browser remembers the choice (setTheme is in head_custom.html).
document.addEventListener("DOMContentLoaded", function () {
  function show(theme) {
    setTheme(theme);
    // Mermaid colours a diagram only when it draws it, so its pages load again.
    if (document.querySelector(".language-mermaid")) location.reload();
  }
  const bulb = document.getElementById("theme-switch");
  const item = document.createElement("li"); // the theme's hook puts the bulb before the GitHub link; this puts it after
  item.className = "aux-nav-list-item";
  item.append(bulb);
  document.querySelector(".aux-nav-list").append(item);
  bulb.addEventListener("click", function () {
    const theme = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    try { localStorage.setItem("fusion-workshop-theme", theme); } catch (e) { /* not remembered */ }
    show(theme);
  });
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", function (event) {
    if (!savedTheme()) show(event.matches ? "dark" : "light");
  });
});

// The sidebar starts with every section open. The arrows still close and open them.
document.addEventListener("DOMContentLoaded", function () {
  document.querySelectorAll("#site-nav .nav-list-expander").forEach(function (button) {
    button.parentNode.classList.add("active");
    button.setAttribute("aria-expanded", "true");
  });
});

// "On this page": lists the page's headings. Styled in _sass/custom/custom.scss.
document.addEventListener("DOMContentLoaded", function () {
  const headings = document.querySelectorAll("#main-content h2[id], #main-content h3[id]");
  if (headings.length < 2) return;

  const toc = document.createElement("nav");
  toc.className = "page-toc";
  toc.setAttribute("aria-label", "On this page");
  const title = document.createElement("strong");
  title.textContent = "On this page";
  const list = document.createElement("ul");
  headings.forEach(function (heading) {
    const item = document.createElement("li");
    item.className = "page-toc-" + heading.tagName.toLowerCase();
    const link = document.createElement("a");
    link.href = "#" + heading.id;
    link.textContent = heading.textContent.trim();
    item.append(link);
    list.append(item);
  });
  toc.append(title, list);
  const pageTitle = document.querySelector("#main-content h1");
  if (pageTitle) pageTitle.after(toc);
  else document.querySelector("#main-content main").prepend(toc); // Home has no title
});

// Back and Next links in the footer of every page, in the sidebar's order.
document.addEventListener("DOMContentLoaded", function () {
  const pages = Array.from(document.querySelectorAll("#site-nav a.nav-list-link"));
  // The theme marks the open page's link "active" and removes its address.
  const here = pages.findIndex(function (page) {
    return page.classList.contains("active") || page.pathname === location.pathname;
  });
  if (here < 0) return;

  const nav = document.createElement("nav");
  nav.className = "page-turn";
  nav.setAttribute("aria-label", "Back and next");
  [["back", pages[here - 1]], ["next", pages[here + 1]]].forEach(function ([way, page]) {
    if (!page) return;
    const link = document.createElement("a");
    link.className = "page-turn-" + way;
    link.rel = way === "back" ? "prev" : "next";
    link.href = page.href;
    const name = page.textContent.trim();
    link.textContent = way === "back" ? "← " + name : name + " →";
    nav.append(link);
  });
  document.querySelector("#main-content footer").prepend(nav);
});
