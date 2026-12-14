<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>nvtop</title>
  <desc>A graphics card chip with pins and a load graph across it.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
  </defs>
  <g transform="translate(256 256) scale(1.2) translate(-256 -256)">
    <!-- The pins. -->
    <g stroke="{{ icon_mark }}" stroke-width="20" stroke-linecap="round">
      <path d="M176 92V420M229 92V420M283 92V420M336 92V420M92 176H420M92 229H420M92 283H420M92 336H420"/>
    </g>
    <rect x="116" y="116" width="280" height="280" rx="28" fill="{{ icon_shadow }}" transform="translate(0 8)"/>
    <rect x="116" y="116" width="280" height="280" rx="28" fill="{{ icon_body }}" stroke="{{ icon_edge }}" stroke-width="3"/>
    <rect x="144" y="144" width="224" height="224" rx="14" fill="url(#main)"/>
    <!-- The load over time. -->
    <path d="M168 310L210 250L246 286L294 196L344 250" fill="none" stroke="{{ icon_body }}" stroke-width="22" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
</svg>
