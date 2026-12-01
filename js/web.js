{
  const voces = [
    ["Yaniris S.", "Yo quiero hacer esta reseña a mi psicóloga Cristina el mejor descubrimiento que hice en el año 2023 en diciembre es una persona espectacular y una psicóloga donde la haya superprofesional me ha ayudado en todo y más súper recomendable. Las sesiones con ella son lo mejor aún sabiendo que la terapia es como una montaña rusa, pero siempre está ella ahí. Muchas gracias Cristina"],
    ["Alicia G.", "Cristina es una excelente profesional, muy amable y empática. Sus explicaciones son coherentes y claras, y te sientes segura desde el primer momento con ella. Además da herramientas y pautas para incorporar en el día a día. Gracias por tu trabajo ☺️"],
    ["Marta R.", "Todo el mundo necesitamos desahogarnos, y contar nuestras cosas que a veces en el día a día se hacen complicadas. Desde el minuto uno, he estado muy a gusto y comprendida. Cristina me ayuda a gestionar, enfocar las emociones y sentimientos, hablando mucho y con diferentes herramientas. Gracias ❤️"],
    ["Rosalía D.", "Cristina, es una profesional muy competente. Nos ha ayudado a alcanzar metas, romper bloqueos y explorar sentimientos que no comprendíamos. Es empática, amable y de una gran confianza. A parte de ser una estupenda profesional, es una gran persona, cálida y muy humana. Nos ha ayudado mucho. Sentimos una gran estima hacia ella."],
    ["Pilar B.", "Mi experiencia con Cristina ha sido increíblemente enriquecedora, creo que es una profesional con mucho talento. Desde la primera sesión conecté con ella (y con mis emociones) lo que me abrió la puerta a mi propio trabajo y crecimiento personal. Me siento muy afortunada de haber llegado a ella y la recomiendo 100 por 100 (siempre que se quiera hacer el trabajo, que es una parte primordial del proceso/progreso). Muchas gracias, Cristina."]
  ];
  const esc = s => s.replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const carril = document.getElementById('carril');
  if (carril) {
  carril.innerHTML = voces.map(([n, t]) => `<figure class="voz"><blockquote>«${esc(t)}»</blockquote><figcaption>${esc(n)}</figcaption></figure>`).join('');
  const paso = dir => {
    const card = carril.querySelector('.voz');
    const w = card ? card.getBoundingClientRect().width + 24 : 300;
    carril.scrollBy({left: dir * w, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'});
  };
  document.getElementById('prev').addEventListener('click', () => paso(-1));
  document.getElementById('next').addEventListener('click', () => paso(1));
  carril.addEventListener('keydown', e => { if (e.key === 'ArrowRight') { e.preventDefault(); paso(1); } if (e.key === 'ArrowLeft') { e.preventDefault(); paso(-1); } });
  }

  const btn = document.getElementById('menuBtn'), menu = document.getElementById('menu');
  btn.addEventListener('click', () => { const a = menu.classList.toggle('abierto'); btn.setAttribute('aria-expanded', a); });
  menu.addEventListener('click', e => { if (e.target.closest('a') && !e.target.closest('.con-sub > a')) { menu.classList.remove('abierto'); btn.setAttribute('aria-expanded', false); } });

  const form = document.getElementById('form'), ok = document.getElementById('ok');
  if (form) form.addEventListener('submit', e => {
    e.preventDefault();
    const d = new FormData(form);
    if (!d.get('nombre') || !d.get('email') || !d.get('privacidad')) { ok.textContent = 'Falta tu nombre, tu correo o aceptar la política de privacidad.'; return; }
    ok.textContent = 'Este formulario es de muestra: en la web real llegará a Cristina.';
  });

  const revs = document.querySelectorAll('.rev');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => es.forEach(x => { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } }), {threshold: .12});
    revs.forEach(r => io.observe(r));
  } else revs.forEach(r => r.classList.add('in'));
}
