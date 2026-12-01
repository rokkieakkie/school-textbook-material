const requested = new URLSearchParams(location.search).get('section');
const sections = [...document.querySelectorAll('.exam-section')];
const active = sections.find(section => section.id === requested);
if (active) {
  sections.forEach(section => { section.hidden = section !== active; });
  document.documentElement.classList.add('section-view');
  document.title = active.querySelector('h2').textContent + ' · ' + document.title;
  const other = document.querySelector('[data-other]');
  other.href += '?section=' + active.id;
  document.querySelector('[data-full]').hidden = false;
  const print = document.querySelector('[data-school-print]');
  print.dataset.printFile = print.dataset.sectionPrefix + active.id + '.pdf';
}
