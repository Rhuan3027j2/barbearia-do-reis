/* Filtro por categoria + busca instantânea na página inicial */
document.addEventListener("DOMContentLoaded", () => {
  const searchInput = document.getElementById("homeServiceSearch");
  const pills = document.querySelectorAll("[data-cat-filter]");
  const groups = document.querySelectorAll(".catalog-group");
  if (!groups.length) return;

  let activeCat = "all";

  function applyFilters() {
    const query = (searchInput ? searchInput.value : "").trim().toLowerCase();

    groups.forEach((group) => {
      const slug = group.dataset.groupSlug;
      const catMatch = activeCat === "all" || slug === activeCat;
      const items = group.querySelectorAll(".catalog-item");
      let visibleCount = 0;

      items.forEach((item) => {
        const text = item.dataset.searchText || "";
        const show = catMatch && (!query || text.includes(query));
        item.classList.toggle("d-none", !show);
        if (show) visibleCount += 1;
      });

      group.classList.toggle("d-none", visibleCount === 0);
    });
  }

  pills.forEach((pill) => {
    pill.addEventListener("click", () => {
      pills.forEach((p) => p.classList.remove("active"));
      pill.classList.add("active");
      activeCat = pill.dataset.catFilter;
      applyFilters();
    });
  });

  if (searchInput) {
    searchInput.addEventListener("input", applyFilters);
  }
});
