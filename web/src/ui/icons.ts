/** Small stroke icons (24 x 24), drawn for Boop. */

const wrap = (body: string) =>
  `<svg class="icon" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${body}</svg>`;

export const icons = {
  panel: wrap('<rect x="3.5" y="4.5" width="17" height="15" rx="3"/><path d="M9.5 4.5v15"/>'),
  compose: wrap('<path d="M11 5H7a3 3 0 0 0-3 3v9a3 3 0 0 0 3 3h9a3 3 0 0 0 3-3v-4"/><path d="M17.6 3.9a1.8 1.8 0 0 1 2.5 2.5L13 13.5l-3.3.8.8-3.3z"/>'),
  chevron: wrap('<path d="M7 10l5 5 5-5"/>'),
  more: wrap('<g fill="currentColor" stroke="none"><circle cx="5.5" cy="12" r="1.6"/><circle cx="12" cy="12" r="1.6"/><circle cx="18.5" cy="12" r="1.6"/></g>'),
  send: wrap('<path d="M12 19V5"/><path d="M6 11l6-6 6 6"/>'),
  down: wrap('<path d="M12 5v14"/><path d="M6 13l6 6 6-6"/>'),
  stop: wrap('<rect x="7" y="7" width="10" height="10" rx="2" fill="currentColor" stroke="none"/>'),
  copy: wrap('<rect x="8.5" y="8.5" width="11" height="11" rx="2.5"/><path d="M15.5 8.5V6.5a2 2 0 0 0-2-2h-7a2 2 0 0 0-2 2v7a2 2 0 0 0 2 2h2"/>'),
  check: wrap('<path d="M5 12.5l4.2 4.2L19 7"/>'),
  regenerate: wrap('<path d="M19.5 12a7.5 7.5 0 1 1-2.2-5.3"/><path d="M19.5 4.5v4h-4"/>'),
  pencil: wrap('<path d="M4 20h4L19 9l-4-4L4 16v4z"/><path d="M13.5 6.5l4 4"/>'),
  download: wrap('<path d="M12 4v11"/><path d="M7 10l5 5 5-5"/><path d="M5 20h14"/>'),
  trash: wrap('<path d="M4.5 7h15"/><path d="M9.5 7V5h5v2"/><path d="M6.5 7l1 12h9l1-12"/>'),
  settings: wrap('<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="17" r="2"/>'),
  info: wrap('<circle cx="12" cy="12" r="8.5"/><path d="M12 11v5"/><path d="M12 8h.01"/>'),
  close: wrap('<path d="M6 6l12 12M18 6L6 18"/>'),
};

/** Replace each data-icon placeholder under root with its icon. */
export function fillIcons(root: ParentNode = document): void {
  root.querySelectorAll<HTMLElement>('[data-icon]').forEach((n) => {
    const name = n.dataset.icon as keyof typeof icons;
    if (icons[name]) n.insertAdjacentHTML('afterbegin', icons[name]);
    n.removeAttribute('data-icon');
  });
}
