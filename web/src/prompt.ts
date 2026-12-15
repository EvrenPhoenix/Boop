/** Conversation formatting, identical to chat_prompt() in src/boop/inference.py. */

export interface Exchange {
  user: string;
  boop: string;
}

export interface ChatFormat {
  userPrefix: string;
  botPrefix: string;
  lineBreak: string;
}

export const DEFAULT_FORMAT: ChatFormat = { userPrefix: 'User: ', botPrefix: 'Boop:', lineBreak: '\n' };

export function chatPrompt(history: Exchange[], userMessage: string, fmt: ChatFormat = DEFAULT_FORMAT): string {
  const lines: string[] = [];
  for (const h of history) {
    lines.push(`${fmt.userPrefix}${h.user}`, `${fmt.botPrefix} ${h.boop}`);
  }
  lines.push(`${fmt.userPrefix}${userMessage}`, fmt.botPrefix);
  return lines.join(fmt.lineBreak);
}

/** Boop models read one line per turn, so line breaks in a message become spaces (as in chat.py). */
export function cleanUserText(text: string): string {
  return text.replace(/\s*[\r\n]+\s*/g, ' ').trim();
}
