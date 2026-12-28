// ===== Mises à jour (application Android) =====
// La recherche et le téléchargement se font côté Android (MajPlugin.java), dès l'ouverture. Ici : l'affichage à
// l'accueil et le bon moment. Une version prête ne coupe jamais une navigation, elle attend le retour à l'accueil.
const MJ = { p: window.Capacitor?.Plugins?.Maj, e: null, t: 0, neuf: '' };
const mo = n => fr(n / 1048576, n < 10485760 ? 1 : 0), esc = s => String(s).replace(/[&<>"]/g, c => `&#${c.charCodeAt(0)};`);
const majTexte = e => {
  const v = `<b>Version ${esc(e.nomActuel)}</b>`;
  if (e.phase === 'apk-prete') return ['go', `Installer la version ${esc(e.nom)}`];
  if (e.phase === 'telechargement') return ['v', `<b>Mise à jour ${esc(e.nom)}</b> · ${mo(e.fait)} sur ${mo(e.total)} Mo<i><u style="width:${e.total ? Math.round(100 * e.fait / e.total) : 0}%"></u></i>`];
  if (e.phase === 'prete') return ['v', `<b>Mise à jour ${esc(e.nom)}</b> · c’est prêt, le jeu redémarre<i><u style="width:100%"></u></i>`];
  if (e.refus) return ['v', `${v} · la 0.1.${e.refus} ne démarrait pas, retour à celle-ci`];
  if (MJ.neuf) return ['v', `${v} installée<br>${esc(MJ.neuf)}`];
  return ['', `${v} · ${{ recherche: 'recherche d’une mise à jour…', bloquee: 'mises à jour bloquées, le dépôt GitHub est encore privé', 'hors-ligne': 'pas de réseau, le jeu marche quand même', erreur: 'téléchargement interrompu, nouvel essai à la prochaine ouverture' }[e.phase] || 'à jour'}`];
};
function majAffiche() {
  const e = MJ.e, b = $('mj'); if (!e) return; const [c, h] = majTexte(e); b.hidden = false; if (b.className !== c) b.className = c; if (b.dataset.h !== h) b.innerHTML = b.dataset.h = h;
  if (!$('maj').hidden) { const x = `<p>${h.replace(/<i>.*/, '')}</p>` + (e.notesActuelles ? `<h3>Dans cette version</h3><p>${esc(e.notesActuelles)}</p>` : '') + (e.phase === 'apk-prete' ? `<h3>Installer la ${esc(e.nom)}</h3><p>${esc(e.notes)}</p><p>Cette fois l’application elle-même a changé. Android demande de confirmer, et la première fois d’autoriser « Simulateur de voile » à installer.</p><button class="go" id="mji" style="width:100%">Installer</button>` : '') + '<h3>Versions à recevoir</h3>' + seg('canal', [['stable', 'Stables'], ['essai', 'Essais']], e.canal) + '<p>Les essais arrivent en premier et peuvent avoir des défauts.</p>'; if ($('mjl').dataset.h !== x) $('mjl').innerHTML = $('mjl').dataset.h = x; }
}
async function majSuivre() {
  clearTimeout(MJ.t); if (!MJ.p || G.mode !== 'home') return;
  try { MJ.e = await MJ.p.etat(); } catch (x) { return; }
  if (G.mode !== 'home') return; majAffiche();
  if (MJ.e.phase === 'prete' && $('maj').hidden && $('vr').hidden && !document.hidden) { await new Promise(r => setTimeout(r, 700)); if (G.mode === 'home') await MJ.p.appliquer().catch(() => {}); }
  MJ.t = setTimeout(majSuivre, MJ.e.phase === 'telechargement' || MJ.e.phase === 'recherche' ? 250 : 1000);
}
const majAccueil = () => { $('maj').hidden = true; majSuivre(); };
function majPage(oui) { $('home').hidden = oui; $('maj').hidden = !oui; majSuivre(); }
$('mj').onclick = () => { if (MJ.neuf) { MJ.neuf = ''; } majPage(true); }; $('mjb').onclick = () => majPage(false);
$('mjr').onclick = () => { MJ.p.chercher().then(majSuivre); };
$('mjl').onclick = async e => { const b = e.target.closest('button'); if (!b) return; if (b.id === 'mji') MJ.p.installer().catch(() => {}); else if (b.dataset.s === 'canal') { await MJ.p.canal({ canal: b.dataset.v }); majSuivre(); } };
// Après vingt images sans erreur, la version est déclarée bonne. Sinon Android remet la précédente.
async function majDemarre() {
  if (!MJ.p) return; const n0 = fN; await new Promise(r => { const f = () => fN - n0 > 20 ? r() : requestAnimationFrame(f); f(); });
  if (window.__planté) return; window.__prêt = true; await MJ.p.pret(); MJ.e = await MJ.p.etat();
  const vu = localStorage.getItem('voile-version'); if (vu && vu !== MJ.e.nomActuel && !MJ.e.refus) MJ.neuf = MJ.e.notesActuelles || 'Merci d’essayer cette version.'; localStorage.setItem('voile-version', MJ.e.nomActuel); majSuivre();
}
