(function () {
  const dataNode = document.querySelector("#bond-samples");
  const results = document.querySelector("#bond-results");
  const count = document.querySelector("#bond-count");
  const query = document.querySelector("#bond-query");
  if (!dataNode || !results || !count || !query) return;

  const bonds = JSON.parse(dataNode.textContent);
  const selected = {
    yield: new Set(),
    tenure: new Set(),
    frequency: new Set(),
    security: new Set(),
    rating: new Set(),
    redemption: new Set(),
  };

  const labels = {
    monthly: "Monthly",
    quarterly: "Quarterly",
    semi: "Semi-annually",
    annual: "Annually",
    cumulative: "Cumulative at maturity",
    secured: "Secured",
    unsecured: "Unsecured",
    maturity: "On maturity",
    staggered: "Staggered / partial",
  };

  function yieldBucket(value) {
    if (value >= 6 && value <= 8) return "6-8";
    if (value > 8 && value <= 10) return "8-10";
    if (value > 10) return "10plus";
    return "under6";
  }

  function tenureBucket(years) {
    if (years <= 1) return "0-1";
    if (years <= 3) return "1-3";
    if (years <= 5) return "3-5";
    return "5plus";
  }

  function passes(bond) {
    const text = (bond.name + " " + bond.isin).toLowerCase();
    if (query.value.trim() && !text.includes(query.value.trim().toLowerCase())) return false;
    if (selected.yield.size && !selected.yield.has(yieldBucket(bond.yield))) return false;
    if (selected.tenure.size && !selected.tenure.has(tenureBucket(bond.years))) return false;
    if (selected.frequency.size && !selected.frequency.has(bond.frequency)) return false;
    if (selected.security.size && !selected.security.has(bond.security)) return false;
    if (selected.rating.size && !selected.rating.has(bond.rating)) return false;
    if (selected.redemption.size && !selected.redemption.has(bond.redemption)) return false;
    return true;
  }

  function render() {
    const shown = bonds.filter(passes);
    count.textContent = shown.length + " of " + bonds.length + " sample rows";
    results.innerHTML = "";
    if (!shown.length) {
      const empty = document.createElement("li");
      empty.className = "rounded-xl border border-zinc-200 bg-white px-4 py-3 text-zinc-500";
      empty.textContent = "No sample row matches these filters.";
      results.appendChild(empty);
      return;
    }
    shown.forEach((bond) => {
      const item = document.createElement("li");
      item.className = "rounded-xl border border-zinc-200 bg-white px-3.5 py-3";
      item.dataset.testid = "bond-row";
      const title = document.createElement("strong");
      title.textContent = bond.name;
      const meta = document.createElement("p");
      meta.className = "m-0 text-[0.86rem] text-zinc-500";
      meta.textContent = [
        bond.isin,
        bond.yield.toFixed(2) + "% yield",
        bond.years + " years left",
        labels[bond.frequency],
        labels[bond.security],
        bond.rating,
        labels[bond.redemption],
      ].join(" · ");
      item.append(title, meta);
      results.appendChild(item);
    });
  }

  document.querySelectorAll(".chip-row button").forEach((button) => {
    button.addEventListener("click", () => {
      const group = button.parentElement.dataset.filter;
      const value = button.dataset.value;
      if (selected[group].has(value)) {
        selected[group].delete(value);
        button.setAttribute("aria-pressed", "false");
      } else {
        selected[group].add(value);
        button.setAttribute("aria-pressed", "true");
      }
      render();
    });
  });

  query.addEventListener("input", render);
  document.querySelector("#bond-clear").addEventListener("click", () => {
    Object.values(selected).forEach((set) => set.clear());
    document.querySelectorAll(".chip-row button").forEach((button) => {
      button.setAttribute("aria-pressed", "false");
    });
    query.value = "";
    render();
  });

  render();
})();
