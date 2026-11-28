// taqnikx.in — small helpers. The site works without this file.

// YouTube: show a thumbnail first; load the player (privacy-enhanced mode) only on click.
document.querySelectorAll('[data-yt]').forEach((btn) => {
  btn.addEventListener('click', () => {
    const id = btn.getAttribute('data-yt');
    const frame = document.createElement('iframe');
    frame.src = `https://www.youtube-nocookie.com/embed/${id}?autoplay=1&rel=0`;
    frame.title = btn.getAttribute('aria-label') || 'Video';
    frame.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture';
    frame.allowFullscreen = true;
    btn.replaceChildren(frame);
    btn.removeAttribute('aria-label');
    btn.style.cursor = 'default';
  }, { once: true });
});

// SOP templates: filter cards by department.
const chips = document.querySelectorAll('[data-filter]');
chips.forEach((chip) => {
  chip.addEventListener('click', () => {
    const f = chip.getAttribute('data-filter');
    chips.forEach((c) => c.setAttribute('aria-pressed', String(c === chip)));
    document.querySelectorAll('[data-cat]').forEach((card) => {
      card.hidden = f !== 'all' && card.getAttribute('data-cat') !== f;
    });
  });
});

// Copy buttons.
document.querySelectorAll('[data-copy]').forEach((btn) => {
  btn.addEventListener('click', async () => {
    const text = btn.getAttribute('data-copy');
    try {
      await navigator.clipboard.writeText(text);
      btn.textContent = 'Copied';
    } catch {
      const sel = window.getSelection();
      const range = document.createRange();
      range.selectNodeContents(btn.previousElementSibling);
      sel.removeAllRanges();
      sel.addRange(range);
      btn.textContent = 'Press Ctrl+C';
    }
    setTimeout(() => { btn.textContent = 'Copy'; }, 2500);
  });
});
