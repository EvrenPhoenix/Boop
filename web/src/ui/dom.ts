/** Small DOM helpers shared by the interface modules. */
export const $ = <T extends HTMLElement = HTMLElement>(id: string) => document.getElementById(id) as T;

/** Narrow screens show the sidebar as a drawer over the chat. Matches the breakpoint in styles.css. */
export const isNarrow = () => window.matchMedia('(max-width: 899px)').matches;
