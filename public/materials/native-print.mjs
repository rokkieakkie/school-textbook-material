const stylesheet = document.createElement('link');
stylesheet.rel = 'stylesheet';
stylesheet.href = '/materials/native-print.css';
document.head.append(stylesheet);

const controls = '[data-school-print],[data-automation-native-print],[data-brother-print],[data-browser-print],[data-current-print],[data-print-sheet],[data-sheet-print],a.print-link[href*="print"]:not([download])';
const standaloneFlag = 'sheet-print';

// Questions and answers share one print action. The worksheet's print CSS selects the current side.
for (const toolbar of document.querySelectorAll('.blank-tabs-toolbar')) {
  const q = toolbar.querySelector('[data-blank-controls="questions"]')?.querySelector(controls);
  const a = toolbar.querySelector('[data-blank-controls="answers"]')?.querySelector(controls);
  if (!q || !a) continue;
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'sheet-print';
  button.dataset.schoolPrint = '';
  button.textContent = 'Print';
  q.remove();
  a.remove();
  toolbar.append(button);
}

// Some embedded browsers silently ignore print(). If there was no print event,
// keep the exact selected worksheet available in the browser's PDF viewer.
function printPage(control) {
  const initialURL = location.href;
  const isAnswer = document.documentElement.dataset.blankPrint === 'answers';
  const file = control.dataset.printFile || (isAnswer ? control.dataset.printAnswers : control.dataset.printQuestions);
  let started = false;
  const notePrint = () => { started = true; };
  window.addEventListener('beforeprint', notePrint, {once:true});
  window.addEventListener('afterprint', notePrint, {once:true});
  try { window.print(); } catch { /* Use the same fallback for blocked dialogs. */ }
  window.setTimeout(() => {
    window.removeEventListener('beforeprint',notePrint);
    window.removeEventListener('afterprint',notePrint);
    if (started || location.href !== initialURL || !control.isConnected) return;
    if (file) { location.assign(new URL(file,document.baseURI).href); return; }
    let message = document.getElementById('native-print-status');
    if (!message) {
      message = document.createElement('p');
      message.id = 'native-print-status';
      message.setAttribute('role','status');
      control.after(message);
    }
    message.textContent = 'Print dialog unavailable.';
  }, 2500);
}

function printCurrent(control) {
  const frameId = control.dataset.printFrame || control.dataset.brotherFrame;
  if (frameId) {
    const frame = document.getElementById(frameId);
    if (frame?.contentWindow) {
      try {
        frame.contentWindow.focus();
        frame.contentWindow.print();
      } catch {
        window.open(frame.src, '_blank', 'noopener');
      }
    }
    return;
  }
  printPage(control);
}

function printReaderInWindow(popup) {
  // Readers keep the selected textbook page and unsaved annotations in the current DOM.
  const copy = document.documentElement.cloneNode(true);
  const fields = document.querySelectorAll('input,textarea,select');
  copy.querySelectorAll('input,textarea,select').forEach((field, i) => {
    const live = fields[i];
    if (field.tagName === 'TEXTAREA') field.textContent = live.value;
    else if (field.tagName === 'SELECT') Array.from(field.options).forEach((o,j) => o.toggleAttribute('selected',live.options[j].selected));
    else {field.setAttribute('value',live.value);field.toggleAttribute('checked',live.checked);}
  });
  copy.querySelectorAll('base,script,iframe,link[rel="modulepreload"],link[as="script"]').forEach(el => el.remove());
  copy.querySelectorAll('img[loading="lazy"]').forEach(img => img.removeAttribute('loading'));
  const base = document.createElement('base');
  base.href = document.baseURI;
  copy.querySelector('head').prepend(base);
  popup.opener = null;
  const page = popup.document;
  page.open();
  page.write('<!doctype html>' + copy.outerHTML);
  const button = page.querySelector(controls);
  button?.addEventListener('click', () => popup.print());
  popup.addEventListener('load', () => popup.print(), {once:true});
  page.close();
}

document.addEventListener('click', event => {
  const control = event.target instanceof Element && event.target.closest(controls);
  if (!control || control.disabled || event.defaultPrevented) return;
  event.preventDefault();
  if (window.self === window.top) {
    printCurrent(control);
    return;
  }

  // A Sites embed can suppress print dialogs. Open the same worksheet as a normal
  // browser page during the original click so the browser can show its own preview.
  const popup = window.open('', '_blank');
  if (!popup) {printCurrent(control);return;}
  const frameId = control.dataset.printFrame || control.dataset.brotherFrame;
  const pdf = frameId && document.getElementById(frameId);
  if (pdf?.src) {
    const preview = new URL('/materials/pdf-print.html',location.origin);
    preview.searchParams.set('file',pdf.src);
    popup.opener = null;
    popup.location.replace(preview.href);
  } else if (location.pathname.startsWith('/materials/') && !document.querySelector('input:not([type=button]),textarea,select')) {
    const url = new URL(location.href);
    url.searchParams.set(standaloneFlag,'1');
    popup.opener = null;
    popup.location.replace(url.href);
  } else {
    printReaderInWindow(popup);
  }
});

const url = new URL(location.href);
if (url.searchParams.get(standaloneFlag) === '1' && window.self === window.top) {
  url.searchParams.delete(standaloneFlag);
  history.replaceState(history.state,'',url.href);
  const openPreview = () => {
    const control = document.querySelector(controls);
    if (control) printCurrent(control);
  };
  if (document.readyState === 'complete') openPreview();
  else window.addEventListener('load',openPreview,{once:true});
}
