// Each option is an original worksheet included in the same Word attachment.
const worksheetPicker = document.querySelector('[data-worksheet-picker]');
function showWorksheetVersion() {
  const selected = worksheetPicker.value;
  for (const panel of document.querySelectorAll('[data-worksheet-version]')) {
    panel.hidden = panel.dataset.worksheetVersion !== selected;
  }
}
worksheetPicker.addEventListener('change', showWorksheetVersion);
showWorksheetVersion();
