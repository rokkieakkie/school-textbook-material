(() => {
  const sections = ['questions', 'answers'];
  const tab = (name) => document.getElementById('blank-tab-' + name);
  const panel = (name) => document.getElementById('blank-document-' + name);
  const controls = (name) => document.querySelector('[data-blank-controls="' + name + '"]');
  const select = (name, updateHash = true) => {
    for (const part of sections) {
      const selected = part === name;
      tab(part).setAttribute('aria-selected', String(selected));
      tab(part).tabIndex = selected ? 0 : -1;
      panel(part).hidden = !selected;
      const partControls = controls(part);
      if (partControls) partControls.hidden = !selected;
    }
    document.documentElement.dataset.blankPrint = name;
    if (updateHash) history.replaceState(null, '', name === 'answers' ? '#answers' : location.pathname + location.search);
  };
  for (const part of sections) {
    tab(part).addEventListener('click', () => select(part));
    tab(part).addEventListener('keydown', (event) => {
      const next = event.key === 'Home' ? sections[0] :
        event.key === 'End' ? sections[1] :
        ['ArrowRight', 'ArrowLeft'].includes(event.key) ? sections.find((x) => x !== part) : null;
      if (!next) return;
      event.preventDefault();
      select(next);
      tab(next).focus();
    });
  }
  const selectHash = () => select(location.hash === '#answers' ? 'answers' : 'questions', false);
  selectHash();
  window.addEventListener('hashchange', selectHash);
})();

import('/materials/native-print.mjs');
