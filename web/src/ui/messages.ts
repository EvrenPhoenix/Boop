/** One message in the conversation: the person's in a bubble, Boop's as plain text with its actions. */
import type { Message } from '../storage';
import { copyText, toast } from './feedback';
import { icons } from './icons';
import { renderMarkdown } from './markdown';

export interface ReplyContext {
  modelName: string;
  /** Only the last reply offers Regenerate. */
  isLast: boolean;
  canRegenerate: boolean;
  onRegenerate: () => void;
}

export function messageEl(m: Message, ctx?: ReplyContext): HTMLLIElement {
  const li = document.createElement('li');
  li.className = `msg msg--${m.role}`;
  li.dataset.id = m.id;
  if (m.role === 'user') {
    const b = document.createElement('div');
    b.className = 'msg__bubble';
    b.textContent = m.text;
    li.append(b);
    return li;
  }
  const name = document.createElement('h2');
  name.className = 'visually-hidden';
  const text = document.createElement('div');
  text.className = 'msg__text';
  li.append(name, text);
  updateReply(li, m, ctx!);
  return li;
}

/** Re-render the text of a reply (used while it streams). */
export function setReplyText(li: HTMLElement, text: string): void {
  const el = li.querySelector<HTMLElement>('.msg__text');
  if (!el || el.dataset.src === text) return;
  renderMarkdown(text, el);
  el.dataset.src = text; // the model's own text, before it is rendered as Markdown
}

function actionButton(icon: keyof typeof icons, label: string): HTMLButtonElement {
  const b = document.createElement('button');
  b.type = 'button';
  b.className = 'action-btn';
  b.innerHTML = icons[icon];
  b.setAttribute('aria-label', label);
  b.title = label;
  return b;
}

export function updateReply(li: HTMLLIElement, m: Message, ctx: ReplyContext): void {
  const streaming = m.status === 'streaming';
  li.classList.toggle('is-streaming', streaming);
  li.classList.toggle('is-error', m.status === 'error');
  li.classList.toggle('is-last', ctx.isLast);
  li.querySelector('h2')!.textContent = `${ctx.modelName} said:`;
  li.querySelector('.msg__note')?.remove();
  li.querySelector('.msg__actions')?.remove();
  setReplyText(li, m.text);

  let note = '';
  if (m.status === 'error') note = m.error ?? 'Something went wrong.';
  else if (m.status === 'stopped') note = m.text ? 'Stopped.' : 'Stopped before Boop said anything.';
  else if (m.status === 'done' && !m.text) note = "Boop didn't say anything this time. Try again.";
  if (note) {
    const n = document.createElement('p');
    n.className = 'msg__note';
    n.textContent = note;
    li.append(n);
  }
  if (streaming) return;

  const actions = document.createElement('div');
  actions.className = 'msg__actions';
  if (m.text) {
    const copy = actionButton('copy', 'Copy');
    copy.addEventListener('click', async () => {
      const ok = await copyText(m.text);
      toast(ok ? 'Copied' : "Couldn't copy");
      if (ok) {
        copy.innerHTML = icons.check;
        window.setTimeout(() => (copy.innerHTML = icons.copy), 1600);
      }
    });
    actions.append(copy);
  }
  if (ctx.isLast) {
    const regen = actionButton('regenerate', 'Regenerate');
    regen.disabled = !ctx.canRegenerate;
    regen.addEventListener('click', ctx.onRegenerate);
    actions.append(regen);
  }
  if (m.meta?.ms !== undefined && m.meta.chars !== undefined) {
    const meta = document.createElement('span');
    meta.className = 'msg__meta';
    const secs = m.meta.ms / 1000;
    meta.textContent = `${ctx.modelName} · ${secs < 1 ? secs.toFixed(2) : secs.toFixed(1)} s`;
    meta.title = `${m.meta.chars} characters, generated on this device at temperature ${m.meta.temperature}, top-k ${m.meta.topK}, seed ${m.meta.seed}`;
    actions.append(meta);
  }
  li.append(actions);
}
