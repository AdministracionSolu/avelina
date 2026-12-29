// Clips que solo corren cuando se ven, postales que se voltean y carrete que se jala con el ratón.
const quieto = matchMedia('(prefers-reduced-motion: reduce)').matches;
const v = document.querySelector('.entrada2 video'), cel = matchMedia('(max-width:800px) and (orientation:portrait)');
if (v) {
  const pon = () => { v.poster = cel.matches ? v.dataset.pcel : '/img/real/portada.webp'; if (!quieto) { v.src = cel.matches ? v.dataset.cel : v.dataset.src; v.play().catch(() => {}); } };
  pon(); cel.addEventListener('change', pon);
}
const ojo = new IntersectionObserver(es => es.forEach(({ target: c, isIntersecting: s }) => { if (s && !quieto) c.play().catch(() => {}); else c.pause(); }), { threshold: .15 });
document.querySelectorAll('main video').forEach(c => ojo.observe(c));
document.querySelectorAll('.postal2').forEach(b => b.addEventListener('click', () => b.setAttribute('aria-pressed', b.getAttribute('aria-pressed') !== 'true')));
const r = document.querySelector('.carrete');
if (r) {
  let x = null, s = 0;
  r.addEventListener('pointerdown', e => { if (e.pointerType === 'mouse') { x = e.clientX; s = r.scrollLeft; } });
  addEventListener('pointermove', e => { if (x !== null && Math.abs(e.clientX - x) > 6) { r.classList.add('jala'); r.scrollLeft = s - (e.clientX - x); } });
  addEventListener('pointerup', () => { x = null; setTimeout(() => r.classList.remove('jala'), 30); });
  r.addEventListener('dragstart', e => e.preventDefault());
}
