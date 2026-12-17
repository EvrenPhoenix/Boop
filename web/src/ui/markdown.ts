/**
 * A small, safe Markdown renderer for Boop's replies.
 *
 * It builds DOM nodes directly and never assigns model text to innerHTML, so raw HTML in a reply is
 * shown as text and can never run. Supported: paragraphs, line breaks, **bold**, *italic*,
 * `inline code`, fenced code blocks (with light keyword highlighting), bullet and numbered lists,
 * headings (rendered as bold lines) and links. Links are only http(s) or mailto, open in a new tab
 * with no referrer, and show their address; images and other embeds are never loaded.
 */

const SAFE_URL = /^(https?:\/\/|mailto:)[^\s<>"'`]+$/i;

export function safeUrl(href: string): string | null {
  const h = href.trim();
  if (!SAFE_URL.test(h)) return null;
  try {
    const u = new URL(h);
    return ['http:', 'https:', 'mailto:'].includes(u.protocol) ? u.href : null;
  } catch {
    return null;
  }
}

function inline(text: string, parent: Node): void {
  // tokens: `code`, **bold**, *italic* or _italic_, [label](url), bare http(s) URLs
  const re = /`([^`\n]+)`|\*\*([^*\n]+)\*\*|\*([^*\n]+)\*|(?<![\w])_([^_\n]+)_(?![\w])|\[([^\]\n]+)\]\(([^)\s]+)\)|(https?:\/\/[^\s<>()]+[^\s<>().,!?;:'"])/g;
  let last = 0;
  for (const m of text.matchAll(re)) {
    if (m.index! > last) parent.appendChild(document.createTextNode(text.slice(last, m.index)));
    if (m[1] !== undefined) {
      const c = document.createElement('code');
      c.textContent = m[1];
      parent.appendChild(c);
    } else if (m[2] !== undefined) {
      const b = document.createElement('strong');
      inline(m[2], b);
      parent.appendChild(b);
    } else if (m[3] !== undefined || m[4] !== undefined) {
      const i = document.createElement('em');
      inline(m[3] ?? m[4], i);
      parent.appendChild(i);
    } else {
      const label = m[5] ?? m[7];
      const url = safeUrl(m[6] ?? m[7]);
      if (url) {
        const a = document.createElement('a');
        a.href = url;
        a.target = '_blank';
        a.rel = 'noopener noreferrer nofollow';
        a.referrerPolicy = 'no-referrer';
        a.textContent = label;
        if (m[5] !== undefined) a.title = url;
        parent.appendChild(a);
      } else {
        parent.appendChild(document.createTextNode(m[0]));
      }
    }
    last = m.index! + m[0].length;
  }
  if (last < text.length) parent.appendChild(document.createTextNode(text.slice(last)));
}

const KEYWORDS = new Set(('def class return if elif else for while in import from as with try except finally raise lambda ' +
  'function const let var new this async await export default switch case break continue true false null None True False ' +
  'print public private static void int float double string bool fn pub mut struct enum impl use').split(' '));

/** Code with minimal highlighting: comments, strings, numbers and keywords become spans. */
export function highlight(code: string, pre: HTMLElement): void {
  const re = /(#[^\n]*|\/\/[^\n]*)|("(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*')|(\b\d+(?:\.\d+)?\b)|([A-Za-z_][A-Za-z0-9_]*)/g;
  let last = 0;
  for (const m of code.matchAll(re)) {
    if (m.index! > last) pre.appendChild(document.createTextNode(code.slice(last, m.index)));
    const cls = m[1] ? 'tok-comment' : m[2] ? 'tok-string' : m[3] ? 'tok-number' : KEYWORDS.has(m[4]) ? 'tok-keyword' : '';
    if (cls) {
      const s = document.createElement('span');
      s.className = cls;
      s.textContent = m[0];
      pre.appendChild(s);
    } else {
      pre.appendChild(document.createTextNode(m[0]));
    }
    last = m.index! + m[0].length;
  }
  if (last < code.length) pre.appendChild(document.createTextNode(code.slice(last)));
}

export function renderMarkdown(src: string, target: HTMLElement): void {
  target.replaceChildren();
  const lines = src.replace(/\r\n?/g, '\n').split('\n');
  let i = 0;
  let para: string[] = [];
  const flush = () => {
    if (!para.length) return;
    const p = document.createElement('p');
    para.forEach((l, k) => {
      if (k) p.appendChild(document.createElement('br'));
      inline(l, p);
    });
    target.appendChild(p);
    para = [];
  };
  while (i < lines.length) {
    const line = lines[i];
    const fence = line.match(/^\s*```\s*([\w+-]*)\s*$/);
    if (fence) {
      flush();
      const body: string[] = [];
      i++;
      while (i < lines.length && !/^\s*```\s*$/.test(lines[i])) body.push(lines[i++]);
      i++; // closing fence (or end of a reply still streaming)
      const wrap = document.createElement('div');
      wrap.className = 'code-block';
      if (fence[1]) wrap.dataset.lang = fence[1];
      const pre = document.createElement('pre');
      const code = document.createElement('code');
      highlight(body.join('\n'), code);
      pre.appendChild(code);
      wrap.appendChild(pre);
      target.appendChild(wrap);
      continue;
    }
    const li = line.match(/^\s*(?:([-*•])|(\d{1,3})[.)])\s+(.*)$/);
    if (li) {
      flush();
      const ordered = li[2] !== undefined;
      const list = document.createElement(ordered ? 'ol' : 'ul');
      if (ordered && li[2] !== '1') (list as HTMLOListElement).start = Number(li[2]);
      while (i < lines.length) {
        const m = lines[i].match(/^\s*(?:([-*•])|(\d{1,3})[.)])\s+(.*)$/);
        if (!m || (m[2] !== undefined) !== ordered) break;
        const item = document.createElement('li');
        inline(m[3], item);
        list.appendChild(item);
        i++;
      }
      target.appendChild(list);
      continue;
    }
    const h = line.match(/^\s*#{1,6}\s+(.*)$/);
    if (h) {
      flush();
      const p = document.createElement('p');
      const b = document.createElement('strong');
      inline(h[1], b);
      p.appendChild(b);
      target.appendChild(p);
      i++;
      continue;
    }
    if (!line.trim()) flush();
    else para.push(line);
    i++;
  }
  flush();
}
