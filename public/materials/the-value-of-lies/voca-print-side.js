// The print window copies the document, so retain the selected side on the root element.
function selectVocabularyPaper() {
  document.documentElement.dataset.vocaSide = location.hash === '#answers' ? 'answers' : 'questions';
}
selectVocabularyPaper();
window.addEventListener('hashchange', selectVocabularyPaper);
