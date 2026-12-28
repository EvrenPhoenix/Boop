/** The sidebar: chat history grouped by date, the menu on each chat, and opening and closing. */
import { store, type Conversation } from '../storage';
import { $, isNarrow } from './dom';
import { announce } from './feedback';
import { icons } from './icons';

export interface HistoryActions {
  open: (id: string) => void;
  remove: (c: Conversation) => void;
  rename: (c: Conversation, title: string) => void;
  export: (c: Conversation) => void;
}

/* ---------- open and close ---------- */

/** On narrow screens the sidebar is a drawer; on wide ones it can be hidden, which is remembered. */
export function setSidebar(open: boolean): void {
  const app = $('app');
  const narrow = isNarrow();
  app.classList.toggle('sidebar-open', narrow && open);
  app.classList.toggle('sidebar-collapsed', !narrow && !open);
  $('scrim').hidden = !(narrow && open);
  $('menu-btn').setAttribute('aria-expanded', String(open));
  if (!narrow) store.saveSidebar(open);
  else if (open) $('new-chat').focus();
}

export function initSidebar(): void {
  const restore = () => {
    const open = !isNarrow() && store.loadSidebar();
    $('app').classList.remove('sidebar-open');
    $('app').classList.toggle('sidebar-collapsed', !isNarrow() && !open);
    $('scrim').hidden = true;
    $('menu-btn').setAttribute('aria-expanded', String(open));
  };
  restore();
  window.matchMedia('(max-width: 899px)').addEventListener('change', restore);
  $('menu-btn').addEventListener('click', () => setSidebar(true));
  $('sidebar-close').addEventListener('click', () => {
    setSidebar(false);
    $('menu-btn').focus();
  });
  $('scrim').addEventListener('click', () => setSidebar(false));
  // Settings is opened from the drawer: close the drawer behind it, so that Done returns to the chat.
  $('settings-btn').addEventListener('click', () => {
    if (isNarrow()) setSidebar(false);
  });
  $('settings-dialog').addEventListener('close', () => {
    if (isNarrow()) $('menu-btn').focus();
  });
}

/* ---------- history ---------- */

const DAY = 86_400_000;

function groupName(updatedAt: number, now = new Date()): string {
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime();
  if (updatedAt >= today) return 'Today';
  if (updatedAt >= today - DAY) return 'Yesterday';
  if (updatedAt >= today - 7 * DAY) return 'Previous 7 days';
  return 'Older';
}

let actions: HistoryActions;
let menuFor: { conversation: Conversation; item: HTMLLIElement; button: HTMLButtonElement } | null = null;

export function renderHistory(conversations: Conversation[], currentId: string | null): void {
  closeMenu();
  const root = $('chat-list');
  root.innerHTML = '';
  $('chat-list-empty').hidden = conversations.length > 0;
  let list: HTMLUListElement | null = null;
  let group = '';
  for (const c of [...conversations].sort((a, b) => b.updatedAt - a.updatedAt)) {
    const name = groupName(c.updatedAt);
    if (name !== group) {
      group = name;
      const h = document.createElement('h2');
      h.className = 'history__group';
      h.textContent = name;
      list = document.createElement('ul');
      list.className = 'history__list';
      root.append(h, list);
    }
    const li = document.createElement('li');
    li.className = 'chat-item' + (c.id === currentId ? ' is-active' : '');
    const open = document.createElement('button');
    open.type = 'button';
    open.className = 'chat-item__open';
    open.textContent = c.title;
    open.title = c.title;
    if (c.id === currentId) open.setAttribute('aria-current', 'true');
    open.addEventListener('click', () => actions.open(c.id));
    const more = document.createElement('button');
    more.type = 'button';
    more.className = 'chat-item__more';
    more.setAttribute('aria-label', `Options for chat: ${c.title}`);
    more.setAttribute('aria-haspopup', 'menu');
    more.setAttribute('aria-expanded', 'false');
    more.innerHTML = icons.more;
    more.addEventListener('click', () => {
      if (menuFor?.button === more) closeMenu();
      else openMenu(c, li, more);
    });
    li.append(open, more);
    list!.append(li);
  }
}

function openMenu(conversation: Conversation, item: HTMLLIElement, button: HTMLButtonElement): void {
  closeMenu();
  menuFor = { conversation, item, button };
  button.setAttribute('aria-expanded', 'true');
  item.classList.add('has-menu');
  const menu = $('chat-menu');
  menu.hidden = false;
  const at = button.getBoundingClientRect();
  const top = at.bottom + 4 + menu.offsetHeight > window.innerHeight ? at.top - menu.offsetHeight - 4 : at.bottom + 4;
  menu.style.top = `${Math.max(8, top)}px`;
  menu.style.left = `${Math.max(8, Math.min(at.left, window.innerWidth - menu.offsetWidth - 8))}px`;
  menu.querySelector<HTMLButtonElement>('[role=menuitem]')!.focus();
}

function closeMenu(focusButton = false): void {
  if (!menuFor) return;
  const { item, button } = menuFor;
  menuFor = null;
  button.setAttribute('aria-expanded', 'false');
  item.classList.remove('has-menu');
  $('chat-menu').hidden = true;
  if (focusButton) button.focus();
}

function startRename(c: Conversation, li: HTMLLIElement): void {
  const input = document.createElement('input');
  input.type = 'text';
  input.className = 'chat-item__rename';
  input.value = c.title;
  input.maxLength = 80;
  input.setAttribute('aria-label', 'New chat name');
  li.replaceChildren(input);
  input.focus();
  input.select();
  let done = false;
  const finish = (keep: boolean) => {
    if (done) return;
    done = true;
    const title = input.value.trim();
    if (keep && title) announce(`Chat renamed to ${title}`);
    actions.rename(c, keep && title ? title : c.title);
  };
  input.addEventListener('keydown', (ev) => {
    if (ev.key === 'Enter') finish(true);
    if (ev.key === 'Escape') {
      ev.stopPropagation();
      finish(false);
    }
  });
  input.addEventListener('blur', () => finish(true));
}

export function initHistory(handlers: HistoryActions): void {
  actions = handlers;
  const menu = $('chat-menu');
  menu.addEventListener('click', (ev) => {
    const action = (ev.target as HTMLElement).closest<HTMLElement>('[data-action]')?.dataset.action;
    if (!action || !menuFor) return;
    const { conversation, item } = menuFor;
    closeMenu(action !== 'rename');
    if (action === 'rename') startRename(conversation, item);
    else if (action === 'export') actions.export(conversation);
    else actions.remove(conversation);
  });
  menu.addEventListener('keydown', (ev) => {
    const items = [...menu.querySelectorAll<HTMLButtonElement>('[role=menuitem]')];
    const i = items.indexOf(document.activeElement as HTMLButtonElement);
    if (ev.key === 'ArrowDown' || ev.key === 'ArrowUp') {
      ev.preventDefault();
      items[(i + (ev.key === 'ArrowDown' ? 1 : items.length - 1)) % items.length].focus();
    } else if (ev.key === 'Escape' || ev.key === 'Tab') {
      ev.preventDefault();
      ev.stopPropagation();
      closeMenu(true);
    }
  });
  document.addEventListener('pointerdown', (ev) => {
    const t = ev.target as Node;
    if (menuFor && !menu.contains(t) && !menuFor.button.contains(t)) closeMenu();
  });
  window.addEventListener('resize', () => closeMenu());
  document.querySelector('.history')!.addEventListener('scroll', () => closeMenu());
}
