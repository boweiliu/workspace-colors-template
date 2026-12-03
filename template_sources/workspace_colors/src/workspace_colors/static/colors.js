const desktop = document.querySelector('#desktop');
const color = document.querySelector('#color');
const hex = document.querySelector('#hex');
const status = document.querySelector('#status');
const buttons = [...document.querySelectorAll('.preset')];
const reset = document.querySelector('#reset');
const confirm = document.querySelector('#confirm');
const controls = [...buttons, color, hex, reset, confirm];
const original = '#4a67b8';
let active = null;
let busy = false;

function preview(value) {
  const match = buttons.find(button => button.dataset.color === value);
  hex.value = color.value = value;
  for (const button of buttons) button.setAttribute('aria-pressed', String(button === match));
  const mix = (percent, white = '#fff') => `color-mix(in srgb, ${value} ${percent}%, ${white})`;
  const isOriginal = value === original;
  const colors = {
    accent: value, window: isOriginal ? '#8fa6e0' : mix(63),
    bar: isOriginal ? '#f4f6fc' : mix(6), chat: isOriginal ? '#f7f8fd' : mix(4),
    trim: isOriginal ? '#c7d4f2' : mix(26), bubble: mix(12, isOriginal ? '#f7f8fd' : mix(4)),
  };
  for (const [name, shade] of Object.entries(colors)) desktop.style.setProperty('--' + name, shade);
  status.textContent = active?.color === value ? 'Current color' : `${match?.textContent || 'Custom accent'} preview`;
}

function adoptInput() {
  const value = hex.value.trim().toLowerCase();
  if (/^#?[0-9a-f]{6}$/.test(value)) {
    preview(value.startsWith('#') ? value : '#' + value);
    return true;
  }
  status.textContent = 'Enter a six-digit hex color.';
  return false;
}

function setBusy(next) {
  busy = next;
  for (const control of controls) control.disabled = next;
}

async function currentColor() {
  setBusy(true);
  try {
    const response = await fetch('/api/colors');
    if (!response.ok) throw new Error();
    active = await response.json();
    preview(active.color || original);
    status.textContent = `Current theme: ${active.name}`;
  } catch {
    status.textContent = 'Could not read the current theme.';
  } finally {
    setBusy(false);
  }
}

for (const button of buttons) button.addEventListener('click', () => preview(button.dataset.color));
color.addEventListener('input', () => preview(color.value));
hex.addEventListener('change', adoptInput);
hex.addEventListener('keydown', event => { if (event.key === 'Enter') adoptInput(); });
reset.addEventListener('click', currentColor);
confirm.addEventListener('click', async () => {
  if (busy || !adoptInput()) return;
  setBusy(true);
  status.textContent = 'Applying color…';
  try {
    const response = await fetch('/api/colors', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-Workspace-Colors': 'confirm' },
      body: JSON.stringify({ color: color.value }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error);
    active = data;
    status.textContent = 'Applied to this workspace.';
  } catch (error) {
    status.textContent = error instanceof SyntaxError ? 'Could not apply the color. Try again.' : error.message;
  } finally {
    setBusy(false);
  }
});
currentColor();
