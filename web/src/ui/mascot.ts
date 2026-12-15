/**
 * Boop the mascot: a round lavender creature with a heart-shaped nose.
 * The nose is boopable. States are set with classes: is-sleeping, is-thinking.
 */

let uid = 0;

export function mascotSvg(opts: { size?: number; label?: string; className?: string } = {}): string {
  const id = `m${++uid}`;
  const size = opts.size ?? 120;
  const label = opts.label ?? 'Boop, a round lavender creature with a pink heart-shaped nose';
  return `
<svg class="mascot ${opts.className ?? ''}" width="${size}" height="${size}" viewBox="0 0 120 120" role="img" aria-label="${label}">
  <defs>
    <radialGradient id="${id}-body" cx="42%" cy="35%" r="70%">
      <stop offset="0" stop-color="#E6DCFF"/>
      <stop offset="0.55" stop-color="#C3AEFF"/>
      <stop offset="1" stop-color="#9F86F2"/>
    </radialGradient>
  </defs>
  <g class="mascot__float">
    <ellipse class="mascot__shadow" cx="60" cy="112" rx="30" ry="4"/>
    <g class="mascot__ear mascot__ear--l"><ellipse cx="31" cy="30" rx="13" ry="16" fill="#AE97F6"/><ellipse cx="31" cy="31" rx="7" ry="9.5" fill="#FFB3CF"/></g>
    <g class="mascot__ear mascot__ear--r"><ellipse cx="89" cy="30" rx="13" ry="16" fill="#AE97F6"/><ellipse cx="89" cy="31" rx="7" ry="9.5" fill="#FFB3CF"/></g>
    <circle cx="60" cy="64" r="46" fill="url(#${id}-body)"/>
    <ellipse cx="60" cy="84" rx="26" ry="17" fill="#F1EBFF" opacity="0.7"/>
    <g class="mascot__eyes mascot__eyes--open">
      <ellipse cx="43" cy="58" rx="5.2" ry="6.6" fill="#2A2340"/>
      <ellipse cx="77" cy="58" rx="5.2" ry="6.6" fill="#2A2340"/>
      <circle cx="45" cy="55.5" r="1.9" fill="#fff"/>
      <circle cx="79" cy="55.5" r="1.9" fill="#fff"/>
    </g>
    <g class="mascot__eyes mascot__eyes--closed" fill="none" stroke="#2A2340" stroke-width="2.6" stroke-linecap="round">
      <path d="M37.5 59 q5.5 4.5 11 0"/><path d="M71.5 59 q5.5 4.5 11 0"/>
    </g>
    <ellipse cx="33" cy="71" rx="7" ry="4.2" fill="#FF9EC4" opacity="0.55"/>
    <ellipse cx="87" cy="71" rx="7" ry="4.2" fill="#FF9EC4" opacity="0.55"/>
    <g class="mascot__nose" data-boop-nose>
      <path d="M60 76.5 C52 70.5 52.5 64 56.3 63.4 C58.2 63.1 59.4 64.3 60 65.6 C60.6 64.3 61.8 63.1 63.7 63.4 C67.5 64 68 70.5 60 76.5 Z" fill="#FF6FA5"/>
      <ellipse cx="57" cy="66.4" rx="1.6" ry="1.1" fill="#fff" opacity="0.8"/>
    </g>
    <path d="M54.5 81 q2.75 2.6 5.5 0 q2.75 2.6 5.5 0" fill="none" stroke="#2A2340" stroke-width="2" stroke-linecap="round"/>
  </g>
</svg>`;
}
