{
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];

/* Menu */
const burger = $('.burger'), menu = $('#menu');
const open = on => { menu.classList.toggle('on', on); burger.setAttribute('aria-expanded', on); };
burger.addEventListener('click', () => open(!menu.classList.contains('on')));
addEventListener('keydown', e => { if (e.key === 'Escape' && menu.classList.contains('on')) { open(false); burger.focus(); } });
document.addEventListener('click', e => { if (!e.target.closest('.top')) open(false); });

/* Join bar on phones: shows after the first screen, hides at the cart and the last join button */
const stick = $('.stick'), hero = $('.hero'), join = $('.join'), cart = $('.cart');
if (stick && hero && 'IntersectionObserver' in window) {
  const seen = new Map([[hero, true], [join, false], [cart, false]]);
  const io = new IntersectionObserver(es => { es.forEach(e => seen.set(e.target, e.isIntersecting)); stick.hidden = [...seen.values()].some(Boolean); });
  io.observe(hero); io.observe(join); io.observe(cart);
}

/* Kit by skin type: the same kits as the app */
const KITS = {
  oil: [['sali', '2% Salicylic Acid Gel Face Wash'], ['bha', 'Salicylic Acid 2% Face Serum'], ['b5', 'Vitamin B5 10% Moisturizer'], ['spf50', 'SPF 50 Sunscreen PA++++']],
  dry: [['aqua', 'Aquaporin 5% Cleanser'], ['hya', 'Hyaluronic and Ceramides Hydrating Serum'], ['marula', 'Marula Oil 5% Face Moisturizer'], ['spf50', 'SPF 50 Sunscreen PA++++']],
  spots: [['kojic', '1% Kojic Acid Face Wash'], ['arb', 'Alpha Arbutin 2% Face Serum'], ['b5', 'Vitamin B5 10% Moisturizer'], ['spf50', 'SPF 50 Sunscreen PA++++']]
};
$$('.chips button').forEach(b => b.addEventListener('click', () => {
  $$('.chips button').forEach(x => x.setAttribute('aria-pressed', x === b));
  $$('.kit li').forEach((li, i) => { const [id, name] = KITS[b.dataset.k][i]; $('img', li).src = `img/p-${id}.webp`; $('span', li).textContent = name; });
}));

/* Sample cart: ₹800 free delivery, ₹1,000 Refund Program */
const FREE = 800, REFUND = 1000, MAX = 1200, rs = n => '₹' + n.toLocaleString('en-IN');
const rows = $$('.shelf li');
const draw = () => {
  const sum = rows.reduce((t, r) => t + r.dataset.price * r.dataset.n, 0);
  rows.forEach(r => { r.classList.toggle('in', r.dataset.n > 0); $('output', r).textContent = r.dataset.n; });
  $('.sum strong').textContent = rs(sum);
  $('.bar i').style.width = Math.min(100, sum / MAX * 100) + '%';
  $$('.marks li').forEach(l => l.classList.toggle('ok', sum >= l.dataset.at));
  $('.msg').textContent = sum < FREE ? `Add ${rs(FREE - sum)} more for free delivery` : sum < REFUND ? `Free delivery unlocked. Add ${rs(REFUND - sum)} for the Refund Program` : 'Free delivery and the Refund Program are both on';
};
rows.forEach(r => r.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return;
  const add = b.classList.contains('add');
  r.dataset.n = Math.max(0, Math.min(9, +r.dataset.n + (add ? 1 : +b.dataset.d))); draw();
  if (add) $('[data-d="1"]', r).focus({ preventScroll: true }); else if (r.dataset.n === '0') $('.add', r).focus({ preventScroll: true });
}));
if (rows.length) draw();

/* PREVIEW ONLY: remove when the other pages are built */
document.addEventListener('click', e => {
  const a = e.target.closest('a[href$=".html"]'); if (!a || a.getAttribute('href') === 'index.html') return;
  e.preventDefault(); $('.toast')?.remove();
  const t = document.createElement('p'); t.className = 'toast'; t.setAttribute('role', 'status'); t.textContent = 'This page comes after you approve Home'; document.body.append(t); setTimeout(() => t.remove(), 2200);
});
}
