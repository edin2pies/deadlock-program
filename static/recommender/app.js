(() => {
  const form = document.querySelector('[data-planner]');
  if (!form) return;
  const options = [...form.querySelectorAll('.hero-option')];
  const search = form.querySelector('[data-hero-search]');
  const count = form.querySelector('[data-selection-count]');
  const empty = form.querySelector('[data-filter-empty]');
  const updateCount = () => {
    const selected = form.querySelectorAll('input[name="enemy_heroes"]:checked').length;
    count.textContent = selected + (selected === 1 ? ' selected' : ' selected');
  };
  search.addEventListener('input', () => {
    const query = search.value.trim().toLowerCase();
    let visible = 0;
    options.forEach((option) => {
      const match = option.dataset.heroName.includes(query);
      option.hidden = !match;
      if (match) visible++;
    });
    empty.hidden = visible !== 0;
  });
  form.addEventListener('change', updateCount);
  form.querySelector('[data-clear]').addEventListener('click', () => {
    options.forEach((option) => { option.querySelector('input').checked = false; });
    updateCount();
  });
  updateCount();
})();
