// Escrito con Codex (gpt-6.2-astra). SPDX-License-Identifier: MIT
const state = { lang: 'es', view: 'header', variant: 1, width: 1600, route: 'Python', tab: 'map', menu: false };
const t = (es, en) => state.lang === 'es' ? es : en;
const el = id => document.getElementById(id);
const paths = {
  dojo: 'M2 7l10-4 10 4 M4 9h16 M7 9v12 M17 9v12 M6 14h12',
  map: 'M3 5l6-2 6 3 6-2v15l-6 2-6-3-6 2z M9 3v15 M15 6v15',
  read: 'M3 5q5-2 9 1 4-3 9-1v14q-5-2-9 1-4-3-9-1z M12 6v14',
  practice: 'M8 7l-5 5 5 5 M16 7l5 5-5 5 M14 4l-4 16',
  arrow: 'M4 12h15 M14 6l6 6-6 6', menu: 'M3 6h18 M3 12h18 M3 18h18',
  settings: 'M3 7h6m5 0h7 M3 17h10m5 0h3 M9 4h5v6H9z M13 14h5v6h-5z',
  globe: 'M2 12a10 10 0 1 0 20 0 10 10 0 1 0-20 0 M2 12h20 M12 2q-9 10 0 20 9-10 0-20'
};
const icon = key => '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="' + paths[key] + '"/></svg>';
const brand = () => '<div class="brand">' + icon('dojo') + 'Dojo</div>';
const words = () => ({
  header: t('Cabecera','Header'), welcome: t('Bienvenida','Welcome'), map: t('Mapa','Map'),
  read: t('Leer','Read'), practice: t('Practicar','Practice'), lang: t('Idioma','Language')
});
function button(action, value, label, selected, className = '') {
  const pressed = selected === undefined ? '' : ' aria-pressed="' + selected + '"';
  return '<button class="' + className + '" data-action="' + action + '" data-value="' + value + '"' + pressed + '>' + label + '</button>';
}
function group(label, buttons) {
  return '<div class="group" role="group" aria-label="' + label + '">' + buttons.join('') + '</div>';
}
function language() {
  return button('lang','toggle',icon('globe') + words().lang + ' · ' + state.lang.toUpperCase());
}
const routeName = name => name + t(' desde cero',' from scratch');
function selector() {
  return '<select data-route aria-label="' + t('Ruta','Path') + '">' + ['Python','Rust'].map(name =>
    '<option value="' + name + '"' + (name === state.route ? ' selected' : '') + '>' + routeName(name) + '</option>').join('') + '</select>';
}
function tabs() {
  return '<div class="tabs">' + ['map','read','practice'].map(key =>
    button('tab',key,icon(key) + words()[key],state.tab === key)).join('') + '</div>';
}
function content() {
  const lesson = t('Tu primer programa','Your first program');
  const contents = {
    map: '<div class="lesson"><span>' + icon('read') + ' &nbsp;01 &nbsp;' + lesson + '</span>' + button('tab','read',words().read + icon('arrow')) + '</div>',
    read: '<div class="lesson"><code>' + (state.route === 'Python' ? 'print("Hello!")' : 'fn main() { println!("Hello!"); }') + '</code>' + button('tab','practice',words().practice + icon('arrow')) + '</div>',
    practice: '<div class="lesson"><div><small>' + t('Selector de reto','Challenge selector') + '</small><p>' + lesson + '</p></div><span class="sample">' + t('Generar','Generate') + '</span></div><p class="hint">' + icon('settings') + ' ' + t('Editor · Ajustes · Autocompletar','Editor · Settings · Autocomplete') + '</p>'
  };
  return '<section class="content"><p class="kicker">' + words()[state.tab] + ' / ' + state.route + '</p><h2>' +
    (state.tab === 'map' ? routeName(state.route) : lesson) + '</h2>' + contents[state.tab] + '</section>';
}
function header() {
  const tools = selector() + language();
  const mobile = '<div class="mobile mobilebar">' + brand() + '<details id="menu"' + (state.menu ? ' open' : '') + '><summary>' + icon('menu') + t('Menú','Menu') + '</summary><div class="tools">' + tools + tabs() + '</div></details></div>';
  const routeTools = '<div class="tools">' + tools + '</div>';
  if (state.variant === 3) return mobile + '<div class="rail-layout"><aside class="rail">' + brand() + tabs() + '</aside><div><div class="desktop bar row">' + selector() + language() + '</div>' + content() + '</div></div>';
  const progress = '<small>' + t('Ruta · 0 de 12 unidades','Path · 0 of 12 units') + '</small>';
  const bar = state.variant === 1 ? '<div class="bar row desktop"><div class="row">' + brand() + selector() + '</div>' + tabs() + language() + '</div>' :
    '<div class="bar levels desktop"><div class="row">' + brand() + progress + routeTools + '</div>' + tabs() + '</div>';
  return mobile + bar + content();
}
function welcome() {
  const pathList = '<div><h3>' + t('Elige una ruta','Choose a path') + '</h3><div class="paths">' + ['Python','Rust'].map(name =>
    button('path',name,icon('map') + '<span>' + routeName(name) + '</span>' + icon('arrow'),undefined,'track')).join('') + '</div></div>';
  const doctor = '<details class="doctor"' + (state.variant === 3 ? ' open' : '') + '><summary>' + icon('settings') + t('Configurar IA (opcional)','Configure AI (optional)') + '</summary><div>doctor</div><div class="good">Python ✓</div><div>Rust ✗ · ' + t('sin instalar','not installed') + '</div><div>' + t('IA · sin configurar','AI · not configured') + '</div></details>';
  const intro = '<div><p class="kicker">' + t('Primera sesión','First session') + '</p><h2>' + t('Bienvenido a Dojo','Welcome to Dojo') + '</h2><div class="actions">' + button('try','practice',t('Probar un reto','Try a challenge') + icon('arrow'),undefined,'primary') + '<small>' + t('Sin IA','No AI needed') + '</small></div></div>';
  const layouts = [intro + '<div>' + pathList + doctor + '</div>', intro + pathList + doctor,
    '<div>' + intro + doctor + '</div><div class="diagnostics">' + pathList + '</div>'];
  return '<div class="bar row">' + brand() + language() + '</div><section class="welcome ' + ['split','center','console'][state.variant-1] + '">' + layouts[state.variant-1] + '</section>';
}
const descriptions = {
  header: [
    ['Barra única','Single bar','Las tres vistas comparten una fila con la ruta.','All three views share a row with the path.','Deja más espacio para la lección. Los nombres de ruta largos compiten con las pestañas.','Leaves more room for the lesson. Long path names compete with the tabs.'],
    ['Dos niveles','Two levels','La primera fila reúne ruta y progreso. La segunda cambia de vista.','The first row groups path and progress. The second switches views.','El avance queda a la vista. La cabecera ocupa dos filas.','Progress stays visible. The header takes up two rows.'],
    ['Navegación lateral','Side navigation','Una columna de iconos y texto recorre las vistas.','A column of labeled icons switches between views.','Las vistas se localizan de un vistazo. La columna reduce el ancho de lectura.','Views are easy to scan. The column reduces reading width.']
  ],
  welcome: [
    ['Entrada dividida','Split entry','El reto y las rutas ocupan columnas contiguas.','The challenge and paths sit side by side.','Ambos comienzos quedan visibles. Compiten por la atención.','Both starting points are visible. They compete for attention.'],
    ['Reto primero','Challenge first','El reto encabeza una secuencia centrada.','The challenge leads a centered sequence.','El primer paso es evidente. Las rutas quedan más abajo.','The first step is clear. Paths sit further down.'],
    ['Entorno a la vista','Environment overview','El diagnóstico se abre junto a las opciones de aprendizaje.','Diagnostics open alongside learning options.','Las dependencias se ven al entrar. Hay más información en la primera visita.','Dependencies are visible immediately. There is more to read on the first visit.']
  ]
};
function render() {
  document.documentElement.lang = state.lang;
  document.title = 'Dojo | ' + t('Variantes','Variants');
  el('title').textContent = t('Variantes de Dojo','Dojo variants');
  el('language').innerHTML = icon('globe') + (state.lang === 'es' ? 'English' : 'Español');
  const label = t('Ancho','Width');
  el('controls').innerHTML = group(t('Vista','View'), ['header','welcome'].map(key => button('view',key,words()[key],state.view === key))) +
    group(t('Variante','Variant'), [1,2,3].map(n => button('variant',n,n,state.variant === n))) +
    '<label class="group"><span class="label">' + label + '</span><select id="width">' + [1600,1100,900,600].map(n =>
      '<option value="' + n + '"' + (n === state.width ? ' selected' : '') + '>' + n + ' px</option>').join('') + '</select></label>' +
    '<small>' + t('1, 2, 3 · variante | Tab desde la vista · alternar','1, 2, 3 · variant | Tab from view · switch') + '</small>';
  el('frame').style.setProperty('--width',state.width + 'px');
  el('scene').innerHTML = state.view === 'header' ? header() : welcome();
  const d = descriptions[state.view][state.variant-1];
  el('notes').innerHTML = '<h3>' + state.variant + ' · ' + t(d[0],d[1]) + '</h3><p>' + t(d[2],d[3]) + '</p><p>' + t(d[4],d[5]) + '</p>';
}
function update(action, value) {
  if (action === 'lang') state.lang = state.lang === 'es' ? 'en' : 'es';
  if (action === 'view') state.view = value;
  if (action === 'variant') state.variant = Number(value);
  if (action === 'tab') state.tab = value;
  if (action === 'try' || action === 'path') {
    state.view = 'header';
    state.tab = action === 'try' ? 'practice' : 'map';
    if (action === 'path') state.route = value;
  }
  state.menu = Boolean(el('menu')?.open);
  render();
}
function focusButton(action,value) {
  const buttons = document.querySelectorAll('[data-action="' + action + '"][data-value="' + value + '"]');
  [...buttons].find(b => b.getClientRects().length)?.focus();
}
el('language').onclick = () => update('lang');
document.addEventListener('click', event => {
  const b = event.target.closest('[data-action]');
  if (!b) return;
  const {action,value} = b.dataset;
  update(action,value);
  if (action === 'path' || action === 'try') focusButton('view','header');
  else focusButton(action,value);
});
document.addEventListener('change', event => {
  if (event.target.id === 'width') {
    state.width = Number(event.target.value);
    el('frame').style.setProperty('--width',state.width + 'px');
  }
  if (event.target.matches('[data-route]')) {
    state.route = event.target.value;
    state.menu = Boolean(el('menu')?.open);
    render();
    [...document.querySelectorAll('[data-route]')].find(s => s.getClientRects().length)?.focus();
  }
});
document.addEventListener('keydown', event => {
  if (event.ctrlKey || event.altKey || event.metaKey || event.target.matches('select')) return;
  if (/^[123]$/.test(event.key)) {
    update('variant',event.key);
    focusButton('variant',event.key);
  }
  if (event.key === 'Tab' && !event.shiftKey && (event.target === document.body || event.target.dataset.action === 'view')) {
    event.preventDefault();
    update('view',state.view === 'header' ? 'welcome' : 'header');
    focusButton('variant',state.variant);
  }
});
render();
