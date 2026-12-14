<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Volume Control</title>
  <desc>A volume knob with its level drawn around it.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
  </defs>
  <g transform="translate(256 256) scale(1.2) translate(-256 -256)">
    <!-- The level, on its track. -->
    <g fill="none" stroke-width="30" stroke-linecap="round">
      <path d="M145 367A157 157 0 1 1 367 367" stroke="{{ icon_edge }}"/>
      <path d="M145 367A157 157 0 0 1 334 120" stroke="{{ icon_mark }}"/>
    </g>
    <circle cx="256" cy="256" r="112" fill="{{ icon_shadow }}" transform="translate(0 8)"/>
    <circle cx="256" cy="256" r="112" fill="url(#main)"/>
    <path d="M276 221L300 180" stroke="{{ icon_paper }}" stroke-width="24" stroke-linecap="round"/>
  </g>
</svg>
