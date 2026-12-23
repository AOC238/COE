// Small helpers: menu, news filter, calendar sorting and the contact form. The site still reads without them.
(() => {
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const fold = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  for (const btn of $$('.menu')) {
    const nav = document.getElementById(btn.getAttribute('aria-controls')), label = btn.querySelector('span'), word = label.textContent;
    const set = open => { nav.classList.toggle('open', open); btn.setAttribute('aria-expanded', open); label.textContent = open ? btn.dataset.close : word; };
    btn.closeMenu = () => set(false);
    btn.addEventListener('click', () => set(!nav.classList.contains('open')));
    nav.addEventListener('keydown', e => { if (e.key === 'Escape') { set(false); btn.focus(); } });
  }
  // Larger text, remembered on this device only
  const sizes = $$('[data-size]');
  const size = big => {
    document.documentElement.classList.toggle('big', big);
    sizes.forEach(b => { b.setAttribute('aria-pressed', big); b.textContent = big ? b.dataset.b : b.dataset.a; });
  };
  let saved = false;
  try { saved = localStorage.getItem('text') === 'big'; } catch {}
  size(saved);
  sizes.forEach(b => b.addEventListener('click', () => {
    const big = !document.documentElement.classList.contains('big'); size(big);
    try { localStorage.setItem('text', big ? 'big' : ''); } catch {}
  }));
  $$('[data-top]').forEach(b => b.addEventListener('click', () => { scrollTo(0, 0); b.closest('[data-v]')?.querySelector('main').focus({ preventScroll: true }); }));
  for (const box of $$('[data-isl]')) {
    const q = box.querySelector('input'), none = box.querySelector('.none');
    q.addEventListener('input', () => {
      let n = 0;
      for (const c of $$('.cty', box)) {
        let k = 0;
        for (const r of $$('tbody tr', c)) { const ok = fold(r.textContent).includes(fold(q.value.trim())); r.hidden = !ok; k += ok; }
        c.hidden = !k; n += k;
      }
      none.hidden = n > 0;
      box.classList.toggle('finding', q.value.trim() !== '');
    });
  }
  for (const box of $$('[data-news]')) {
    const rows = $$('.row', box), q = box.querySelector('input'), year = box.querySelector('select'), chips = $$('.chips button', box), none = box.querySelector('.none'), count = box.querySelector('[data-count]');
    let topic = '';
    const run = () => {
      let n = 0;
      for (const r of rows) {
        const ok = (!topic || r.dataset.t.split('|').includes(topic)) && (!year.value || r.dataset.y === year.value) && fold(r.textContent + ' ' + r.dataset.k).includes(fold(q.value.trim()));
        r.hidden = !ok; n += ok;
      }
      none.hidden = n > 0;
      count.textContent = count.dataset.count.replace('{n}', n).replace('{t}', rows.length);
    };
    run();
    const seen = () => { run(); count.scrollIntoView({ block: 'center' }); };
    box.querySelector('[data-go]').addEventListener('click', seen);
    q.addEventListener('keydown', e => { if (e.key === 'Enter') { q.blur(); seen(); } });
    q.addEventListener('input', run); year.addEventListener('change', run);
    chips.forEach(b => b.addEventListener('click', () => { topic = b.dataset.topic; chips.forEach(x => x.setAttribute('aria-pressed', x === b)); run(); }));
  }
  // Events move from "coming up" to "past" by themselves, using the visitor's date.
  const d = new Date(), today = [d.getFullYear(), String(d.getMonth() + 1).padStart(2, '0'), String(d.getDate()).padStart(2, '0')].join('-');
  for (const cal of $$('[data-cal]')) {
    const up = cal.querySelector('.up'), past = cal.querySelector('.past');
    const ev = $$('[data-date]', cal).sort((a, b) => a.dataset.date < b.dataset.date ? -1 : 1);
    ev.filter(e => e.dataset.date >= today).forEach(e => up.append(e));
    ev.filter(e => e.dataset.date < today).reverse().forEach(e => past.append(e));
    cal.querySelector('.empty').hidden = up.querySelector('[data-date]') !== null;
  }
  for (const f of $$('form[data-to]')) {
    const out = f.querySelector('output'), text = () => `${f.elements.message.value.trim()}\n\n${f.elements.name.value.trim()}`;
    const check = () => {
      const bad = [f.elements.name, f.elements.message].filter(x => {
        const empty = !x.value.trim();
        document.getElementById(x.id + '-e').hidden = !empty; x.setAttribute('aria-invalid', empty);
        return empty;
      });
      if (bad[0]) { out.textContent = ''; bad[0].focus(); }
      return !bad[0];
    };
    f.addEventListener('submit', e => {
      e.preventDefault();
      if (!check()) return;
      const a = document.createElement('a');
      a.href = `mailto:${f.dataset.to}?subject=${encodeURIComponent(f.dataset.subject)}&body=${encodeURIComponent(text())}`;
      document.body.append(a); a.click(); a.remove(); out.textContent = f.dataset.opened;
    });
    f.querySelector('[data-copy]').addEventListener('click', async () => {
      if (!check()) return;
      try { await navigator.clipboard.writeText(`${f.dataset.to}\n\n${text()}`); out.textContent = f.dataset.copied; }
      catch { out.textContent = f.dataset.fail; }
    });
  }
  for (const b of $$('[data-copyad]')) b.addEventListener('click', async () => {
    const out = b.parentElement.nextElementSibling;
    try { await navigator.clipboard.writeText(b.dataset.copyad); out.textContent = b.dataset.ok; } catch { out.textContent = b.dataset.copyad; }
  });
})();
