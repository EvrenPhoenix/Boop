/** Toasts, screen-reader announcements, the confirm dialog and copying. */
import { $ } from './dom';

let toastTimer = 0;
export function toast(text: string): void {
  const el = $('toast');
  el.textContent = text;
  el.classList.add('is-visible');
  clearTimeout(toastTimer);
  toastTimer = window.setTimeout(() => el.classList.remove('is-visible'), 2600);
}

export function announce(text: string): void {
  const el = $('announcer');
  el.textContent = '';
  window.setTimeout(() => (el.textContent = text), 50);
}

export function confirmAction(title: string, text: string, okLabel = 'Delete'): Promise<boolean> {
  return new Promise((resolve) => {
    const dialog = $<HTMLDialogElement>('confirm-dialog');
    $('confirm-title').textContent = title;
    $('confirm-text').textContent = text;
    const ok = $('confirm-ok');
    ok.textContent = okLabel;
    ok.classList.toggle('btn--danger', /^Delete/.test(okLabel));
    ok.classList.toggle('btn--primary', !/^Delete/.test(okLabel));
    dialog.returnValue = '';
    dialog.addEventListener('close', () => resolve(dialog.returnValue === 'ok'), { once: true });
    dialog.showModal();
  });
}

export async function copyText(text: string): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    const ok = document.execCommand('copy');
    ta.remove();
    return ok;
  }
}
