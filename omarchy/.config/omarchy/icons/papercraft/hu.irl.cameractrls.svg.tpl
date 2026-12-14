<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Cameractrls</title>
  <desc>A camera lens seen from the front, its iris in the main color.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
  </defs>
  <g transform="translate(256 256) scale(1.2) translate(-256 -256)">
    <circle cx="256" cy="256" r="168" fill="{{ icon_shadow }}" transform="translate(0 8)"/>
    <circle cx="256" cy="256" r="168" fill="{{ icon_paper }}"/>
    <circle cx="256" cy="256" r="146" fill="{{ icon_body }}"/>
    <!-- The iris: six blades around the opening. -->
    <circle cx="256" cy="256" r="112" fill="url(#main)"/>
    <g stroke="{{ icon_body }}" stroke-width="9" stroke-linecap="round">
      <path d="M256.0 210.0L323.0 171.3"/>
      <path d="M295.8 233.0L362.9 271.7"/>
      <path d="M295.8 279.0L295.8 356.4"/>
      <path d="M256.0 302.0L189.0 340.7"/>
      <path d="M216.2 279.0L149.1 240.3"/>
      <path d="M216.2 233.0L216.2 155.6"/>
    </g>
    <polygon points="256.0,212.0 294.1,234.0 294.1,278.0 256.0,300.0 217.9,278.0 217.9,234.0" fill="{{ icon_shadow }}"/>
    <circle cx="256" cy="256" r="18" fill="{{ icon_mark }}"/>
  </g>
</svg>
