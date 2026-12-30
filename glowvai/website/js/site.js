{
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;

/* Top bar and menu */
const top = $('.top'), burger = $('.burger'), hero = $('.hero');
const open = on => { top.classList.toggle('open', on); burger.setAttribute('aria-expanded', on); document.body.style.overflow = on ? 'hidden' : ''; };
burger.addEventListener('click', () => open(!top.classList.contains('open')));
addEventListener('keydown', e => { if (e.key === 'Escape' && top.classList.contains('open')) { open(false); burger.focus(); } });
matchMedia('(min-width:1140px)').addEventListener('change', () => open(false));

/* Rider moves along the route as the map scrolls through the screen */
const map = $('.map'), route = $('#route'), rider = $('#rider');
let len = 0, busy = false;
const ride = () => {
  busy = false;
  if (hero) top.classList.toggle('on', scrollY > hero.offsetHeight - 80);
  if (!map) return;
  const r = map.getBoundingClientRect();
  if (len && (r.top > innerHeight || r.bottom < 0)) return;
  len = len || route.getTotalLength();
  const t = calm ? .5 : Math.min(1, Math.max(0, (innerHeight - r.top) / (innerHeight + r.height * .35)));
  const d = 44 + t * (len - 88), a = route.getPointAtLength(d - 7), b = route.getPointAtLength(d + 7);
  rider.setAttribute('transform', `translate(${(a.x + b.x) / 2} ${(a.y + b.y) / 2}) rotate(${Math.atan2(b.y - a.y, b.x - a.x) * 57.2958 + 90})`);
};
const tick = () => { if (!busy) { busy = true; requestAnimationFrame(ride); } };
addEventListener('scroll', tick, { passive: true }); addEventListener('resize', tick); ride();

/* Kit by skin type */
const skin = $('.skin');
if (skin) {
  $$('.tabs button').forEach(b => b.addEventListener('click', () => {
    skin.dataset.skin = b.dataset.k;
    $$('.tabs button').forEach(x => x.setAttribute('aria-pressed', x === b));
    $$('.kits ol').forEach(o => { o.hidden = o.dataset.kit !== b.dataset.k; });
  }));
  /* fetch the other kits early so a tap feels instant */
  new IntersectionObserver((e, o) => { if (e[0].isIntersecting) { o.disconnect(); $$('.kits img').forEach(i => { new Image().src = i.src; }); } }, { rootMargin: '600px' }).observe(skin);
}

/* Shelf arrows */
const shelf = $('.shelf');
if (shelf) {
  const [prev, next] = $$('.arrows button');
  const ends = () => { prev.disabled = shelf.scrollLeft < 8; next.disabled = shelf.scrollLeft > shelf.scrollWidth - shelf.clientWidth - 8; };
  [prev, next].forEach(b => b.addEventListener('click', () => shelf.scrollBy({ left: b.dataset.go * shelf.clientWidth * .8, behavior: calm ? 'auto' : 'smooth' })));
  shelf.addEventListener('scroll', ends, { passive: true }); addEventListener('resize', ends); ends();
}

/* Cart slider: free delivery from ₹800, Refund Program from ₹1,000 */
const cart = $('#cart'), rs = n => '₹' + n.toLocaleString('en-IN');
if (cart) {
  const draw = () => {
    const v = +cart.value;
    cart.style.setProperty('--p', v / cart.max); cart.setAttribute('aria-valuetext', rs(v));
    $('.save output').textContent = rs(v);
    const t = v < 800 ? `Add ${rs(800 - v)} for free delivery` : v < 1000 ? `Free delivery. Add ${rs(1000 - v)} for the Refund Program` : 'Free delivery and Refund Program, both on';
    if ($('.say').textContent !== t) $('.say').textContent = t;
  };
  cart.addEventListener('input', draw); draw();
}

/* PREVIEW ONLY: remove when the other pages are built */
document.addEventListener('click', e => {
  const a = e.target.closest('a[href$=".html"]'); if (!a || a.getAttribute('href') === 'index.html') return;
  e.preventDefault(); open(false); $('.toast')?.remove();
  const t = document.createElement('p'); t.className = 'toast'; t.setAttribute('role', 'status'); t.textContent = 'This page comes after you approve Home'; document.body.append(t); setTimeout(() => t.remove(), 2200);
});
}
