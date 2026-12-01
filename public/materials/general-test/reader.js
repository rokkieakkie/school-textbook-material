(() => {
  const toolbar = document.querySelector('.blank-tabs-toolbar');
  const returnToTop = (event) => {
    if (event.target.closest('[role=tab]')) window.scrollTo(0, 0);
  };
  toolbar.addEventListener('click', returnToTop);
  toolbar.addEventListener('keydown', (event) => {
    if (['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) returnToTop(event);
  });
})();
