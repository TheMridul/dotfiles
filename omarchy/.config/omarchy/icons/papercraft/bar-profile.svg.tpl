<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Switch bar profile</title>
  <desc>A desktop window with a pilled bar along its top and two arrows swapping below.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
  </defs>
  <g transform="translate(256 256) scale(1.2) translate(-256 -256)">
    <rect x="76" y="92" width="360" height="328" rx="22" fill="{{ icon_shadow }}" transform="translate(0 8)"/>
    <rect x="76" y="92" width="360" height="328" rx="22" fill="{{ icon_body }}" stroke="{{ icon_edge }}" stroke-width="3"/>
    <!-- The bar, as three pills. -->
    <rect x="100" y="116" width="84" height="36" rx="18" fill="url(#main)"/>
    <rect x="200" y="116" width="112" height="36" rx="18" fill="{{ icon_paper }}"/>
    <rect x="328" y="116" width="84" height="36" rx="18" fill="url(#main)"/>
    <!-- The swap. -->
    <g fill="none" stroke-width="26" stroke-linecap="round" stroke-linejoin="round">
      <path d="M152 242H352M308 198L352 242L308 286" stroke="{{ icon_mark }}"/>
      <path d="M360 342H160M204 298L160 342L204 386" stroke="{{ icon_main }}"/>
    </g>
  </g>
</svg>
