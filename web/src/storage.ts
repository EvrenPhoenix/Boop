/**
 * Conversations and settings, kept only in this browser's localStorage.
 * Nothing is sent anywhere.
 */

export type Role = 'user' | 'boop';
export type MessageStatus = 'streaming' | 'done' | 'stopped' | 'error';

export interface MessageMeta {
  modelId: string;
  seed: number;
  temperature: number;
  topK: number;
  maxNewChars: number;
  ms?: number;
  chars?: number;
}

export interface Message {
  id: string;
  role: Role;
  text: string;
  createdAt: number;
  status?: MessageStatus;
  error?: string;
  meta?: MessageMeta;
}

export interface Conversation {
  id: string;
  title: string;
  createdAt: number;
  updatedAt: number;
  messages: Message[];
}

export type Theme = 'system' | 'light' | 'dark';

export interface Settings {
  temperature: number;
  topK: number;
  maxNewChars: number;
  memoryTurns: number;
}

const KEYS = {
  conversations: 'boop.conversations.v1',
  settings: 'boop.settings.v1',
  theme: 'boop.theme',
  model: 'boop.model',
  sidebar: 'boop.sidebar',
};

function read<T>(key: string, fallback: T): T {
  try {
    const raw = localStorage.getItem(key);
    return raw ? (JSON.parse(raw) as T) : fallback;
  } catch {
    return fallback;
  }
}

function write(key: string, value: unknown): boolean {
  try {
    localStorage.setItem(key, JSON.stringify(value));
    return true;
  } catch {
    return false; // storage full or disabled
  }
}

export const store = {
  loadConversations: (): Conversation[] => {
    const list = read<Conversation[]>(KEYS.conversations, []);
    // a reload mid-answer leaves a message marked as streaming: mark it stopped
    for (const c of list) for (const m of c.messages) if (m.status === 'streaming') m.status = 'stopped';
    return list;
  },
  saveConversations: (list: Conversation[]) => write(KEYS.conversations, list),
  clearConversations: () => {
    try {
      localStorage.removeItem(KEYS.conversations);
    } catch {
      /* ignore */
    }
  },
  loadSettings: (): Partial<Settings> => read<Partial<Settings>>(KEYS.settings, {}),
  saveSettings: (s: Settings) => write(KEYS.settings, s),
  loadTheme: (): Theme | null => read<Theme | null>(KEYS.theme, null),
  saveTheme: (t: Theme) => write(KEYS.theme, t),
  /** Whether the sidebar is shown on wide screens. */
  loadSidebar: (): boolean => read<boolean>(KEYS.sidebar, true),
  saveSidebar: (open: boolean) => write(KEYS.sidebar, open),
  loadModel: (): string | null => read<string | null>(KEYS.model, null),
  saveModel: (id: string) => write(KEYS.model, id),
  /** Whether a large model's files were verified and stored in Cache Storage (so no download prompt). */
  isDownloaded: (id: string): boolean => read<string[]>('boop.downloaded', []).includes(id),
  markDownloaded: (id: string, yes: boolean) => {
    const list = read<string[]>('boop.downloaded', []).filter((x) => x !== id);
    write('boop.downloaded', yes ? [...list, id] : list);
  },
};

export function newId(): string {
  if (typeof crypto !== 'undefined' && 'randomUUID' in crypto) return crypto.randomUUID();
  return `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`;
}
