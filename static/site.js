'use strict';
const panels = [...document.querySelectorAll('.coach-details details')];
document.querySelectorAll('.coach-toggle').forEach(link => {
  link.setAttribute('aria-expanded', 'false');
  link.addEventListener('click', () => {
    panels.forEach(panel => { panel.open = panel.id === link.getAttribute('aria-controls'); });
  });
});
panels.forEach(panel => panel.addEventListener('toggle', () => {
  document.querySelector(`[aria-controls="${panel.id}"]`).setAttribute('aria-expanded', String(panel.open));
}));
document.querySelectorAll('[name="direction"]').forEach(radio => radio.addEventListener('change', () => {
  document.getElementById('boxing-contact').hidden = radio.value !== 'boxing';
  document.getElementById('thai-contact').hidden = radio.value !== 'thai';
  document.getElementById('selection-help').textContent = radio.value === 'boxing' ? 'Выбран классический бокс — Александр.' : 'Выбран тайский бокс — Данил.';
}));
const result = document.getElementById('form-result');
if (result) result.focus();
