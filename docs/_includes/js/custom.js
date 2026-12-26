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
  document.querySelector("#main-content h1").after(toc);
});
