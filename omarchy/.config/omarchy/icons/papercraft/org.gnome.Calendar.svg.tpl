<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Calendar</title>
  <desc>A pale month page under a header in the main color, with one day picked.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
  </defs>
  <g transform="translate(256 256) scale(1.2) translate(-256 -256)">
    <rect x="92" y="92" width="328" height="328" rx="28" fill="{{ icon_shadow }}" transform="translate(0 8)"/>
    <rect x="92" y="92" width="328" height="328" rx="28" fill="{{ icon_paper }}"/>
    <path d="M92 184V120a28 28 0 0 1 28-28H392a28 28 0 0 1 28 28V184Z" fill="url(#main)"/>
    <g fill="{{ icon_shadow }}" opacity=".35">
      <rect x="160" y="116" width="20" height="44" rx="10"/><rect x="332" y="116" width="20" height="44" rx="10"/>
    </g>
    <g fill="{{ icon_ink }}">
      <circle cx="220" cy="236" r="14"/><circle cx="292" cy="236" r="14"/><circle cx="364" cy="236" r="14"/>
      <circle cx="148" cy="302" r="14"/><circle cx="292" cy="302" r="14"/><circle cx="364" cy="302" r="14"/>
      <circle cx="148" cy="368" r="14"/><circle cx="220" cy="368" r="14"/><circle cx="292" cy="368" r="14"/>
    </g>
    <circle cx="220" cy="302" r="30" fill="{{ icon_mark }}"/>
  </g>
</svg>
