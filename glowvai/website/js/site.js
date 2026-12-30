{
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;

/* Top bar and menu */
const top = $('.top'), burger = $('.burger'), hero = $('.hero');
const open = on => { top.classList.toggle('open', on); burger.setAttribute('aria-expanded', on); };
burger.addEventListener('click', () => open(!top.classList.contains('open')));
addEventListener('keydown', e => { if (e.key === 'Escape' && top.classList.contains('open')) { open(false); burger.focus(); } });
document.addEventListener('click', e => { if (!e.target.closest('.top')) open(false); });

/* The rider moves along the route while you scroll */
const map = $('.map'), route = $('#route'), rider = $('#rider');
let len = 0, busy = false;
const tick = () => {
  busy = false;
  top.classList.toggle('on', !hero || scrollY > hero.offsetHeight - 90);
  if (!map) return;
  const r = map.getBoundingClientRect();
  if (len && (r.top > innerHeight || r.bottom < 0)) return;
  len = len || route.getTotalLength();
  const t = calm ? .5 : Math.min(1, Math.max(0, (innerHeight - r.top) / (innerHeight + r.height * .4)));
  const d = 50 + t * (len - 100), a = route.getPointAtLength(d - 7), b = route.getPointAtLength(d + 7);
  rider.setAttribute('transform', `translate(${(a.x + b.x) / 2} ${(a.y + b.y) / 2}) rotate(${Math.atan2(b.y - a.y, b.x - a.x) * 57.2958 + 90})`);
};
const ask = () => { if (!busy) { busy = true; requestAnimationFrame(tick); } };
addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask); tick();

/* Wind: the flowers in each scene sway. Without WebGL the still picture stays. */
const VS = 'attribute vec2 p;varying vec2 u;void main(){u=vec2(p.x*.5+.5,.5-p.y*.5);gl_Position=vec4(p,0.,1.);}';
const FS = `precision highp float;varying vec2 u;uniform sampler2D i;uniform float t,k;
void main(){float h=smoothstep(.58,1.,u.y),x=u.x*k;
float g=.6+.4*sin(t*.35+x*2.);
vec2 d=vec2(sin(t*1.1+x*11.+u.y*5.)*.0030+sin(t*1.9+x*23.+u.y*9.)*.0011,sin(t*1.4+x*15.)*.0009)*h*g;
d.x/=k;gl_FragColor=texture2D(i,clamp(u+d,.001,.999));}`;
const wind = pic => {
  const img = $('img', pic), cv = document.createElement('canvas'), gl = cv.getContext('webgl', { alpha: true, premultipliedAlpha: true, antialias: false, powerPreference: 'low-power' });
  if (!gl) return null;
  const pr = gl.createProgram();
  for (const [ty, src] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]]) { const s = gl.createShader(ty); gl.shaderSource(s, src); gl.compileShader(s); gl.attachShader(pr, s); }
  gl.linkProgram(pr); if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return null;
  gl.useProgram(pr);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.bindAttribLocation(pr, 0, 'p'); gl.vertexAttribPointer(gl.getAttribLocation(pr, 'p'), 2, gl.FLOAT, false, 0, 0);
  gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
  try { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img); } catch { return null; }
  for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b);
  const T = gl.getUniformLocation(pr, 't'), K = gl.getUniformLocation(pr, 'k');
  const size = () => { const r = Math.min(devicePixelRatio || 1, 1.5), w = Math.min(img.naturalWidth, Math.round(pic.clientWidth * r)); cv.width = w; cv.height = Math.round(w * pic.clientHeight / pic.clientWidth); gl.viewport(0, 0, cv.width, cv.height); gl.uniform1f(K, pic.clientWidth / pic.clientHeight / 1.7778); };
  cv.setAttribute('aria-hidden', 'true');
  return { cv, img, size, draw: s => { gl.uniform1f(T, s); gl.drawArrays(gl.TRIANGLES, 0, 3); } };
};
if (!calm && 'IntersectionObserver' in window) $$('.scene').forEach(sc => {
  let L = null, on = false, last = 0, prev = 0, slow = 0;
  const stop = () => { on = false; if (L) L.forEach(l => { l.cv.remove(); l.img.style.visibility = ''; }); L = null; };
  const run = n => { if (!on || !L) return;
    /* a slow device keeps the still picture, so scrolling stays smooth */
    if (prev && n - prev < 400) { slow = Math.max(0, slow + (n - prev > 34 ? 1 : -1)); if (slow > 8) return stop(); } prev = n;
    if (n - last > 30) { last = n; L.forEach(l => l.draw(n / 1000)); } requestAnimationFrame(run); };
  const start = async () => {
    const P = $$('picture', sc);
    try { await Promise.all(P.map(p => $('img', p).decode())); } catch { return; }
    const made = P.map(wind); if (made.some(m => !m)) return;
    const fit = () => { made.forEach(m => m.size()); made.forEach(m => m.draw(last / 1000)); };
    fit(); made.forEach((m, i) => { P[i].append(m.cv); m.img.style.visibility = 'hidden'; }); addEventListener('resize', fit);
    made.forEach((m, i) => m.cv.addEventListener('webglcontextlost', stop));
    L = made; if (on) requestAnimationFrame(run);
  };
  let begun = false;
  new IntersectionObserver(e => { const now = e[0].isIntersecting; if (now && !begun) { begun = true; on = true; start(); } else if (now !== on) { on = now; if (on && L) requestAnimationFrame(run); } }, { rootMargin: '80px' }).observe(sc);
});

/* Kit by skin type */
$$('.tabs button').forEach(b => b.addEventListener('click', () => {
  $$('.tabs button').forEach(x => x.setAttribute('aria-pressed', x === b));
  $$('.kits ol').forEach(o => { o.hidden = o.dataset.kit !== b.dataset.k; });
}));
const kit = $('.kit');
if (kit && 'IntersectionObserver' in window) new IntersectionObserver((e, o) => { if (e[0].isIntersecting) { o.disconnect(); $$('.kits img').forEach(i => { new Image().src = i.src; }); } }, { rootMargin: '600px' }).observe(kit);

/* Shelf arrows */
const shelf = $('.shelf');
if (shelf) {
  const [prev, next] = $$('.arrows button');
  const ends = () => { prev.disabled = shelf.scrollLeft < 8; next.disabled = shelf.scrollLeft > shelf.scrollWidth - shelf.clientWidth - 8; };
  [prev, next].forEach(b => b.addEventListener('click', () => shelf.scrollBy({ left: b.dataset.go * shelf.clientWidth * .8, behavior: calm ? 'auto' : 'smooth' })));
  shelf.addEventListener('scroll', ends, { passive: true }); addEventListener('resize', ends); ends();
}

/* PREVIEW ONLY: remove when the other pages are built */
document.addEventListener('click', e => {
  const a = e.target.closest('a[href$=".html"]'); if (!a || a.getAttribute('href') === 'index.html') return;
  e.preventDefault(); open(false); $('.toast')?.remove();
  const t = document.createElement('p'); t.className = 'toast'; t.setAttribute('role', 'status'); t.textContent = 'This page comes after you approve Home'; document.body.append(t); setTimeout(() => t.remove(), 2200);
});
}
