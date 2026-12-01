const answerLink = document.querySelector('.exam-view-switch a');
const fullAnswerKey = new URL(answerLink.href);
const printButton = document.querySelector('.sheet-print');
const fullPaperFile = printButton.dataset.printFile;
const paper = document.querySelector('.exam-legacy-paper');

function syncExamSection() {
  const marker = document.getElementById(location.hash.slice(1));
  const selected = marker?.closest('[data-exam-print-part]');
  const section = selected?.dataset.examPrintPart;
  const destination = new URL(fullAnswerKey);
  if (section) destination.searchParams.set('section', section);
  answerLink.href = destination.href;
  printButton.dataset.printFile = section ? 'questions-' + section + '.pdf' : fullPaperFile;
  paper.classList.toggle('print-single-part', Boolean(selected));
  for (const part of paper.querySelectorAll('[data-exam-print-part]')) {
    part.classList.toggle('print-active-part', part === selected);
  }
}

syncExamSection();
window.addEventListener('hashchange', syncExamSection);
