const sectionId = new URLSearchParams(window.location.search).get('section');
const sections = Array.from(document.querySelectorAll('.exam-section'));
const activeSection = sections.find(section => section.id === sectionId);

if (activeSection) {
  for (const section of sections) section.hidden = section !== activeSection;

  document.documentElement.classList.add('section-view');
  document.title = activeSection.querySelector('h2').textContent + ' · ' + document.title;
  document.getElementById('questions-link').href = activeSection.dataset.questions;
  document.getElementById('all-answers').hidden = false;
  document.querySelector('[data-school-print]').dataset.printFile = activeSection.id + '.pdf';
}
