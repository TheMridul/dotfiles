<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Easy Effects</title>
  <desc>Three equalizer sliders on a disc in the main color.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
  </defs>
  <g transform="translate(256 256) scale(1.2) translate(-256 -256)">
    <circle cx="256" cy="256" r="168" fill="{{ icon_shadow }}" transform="translate(0 8)"/>
    <circle cx="256" cy="256" r="168" fill="url(#main)"/>
    <g fill="{{ icon_shadow }}" opacity=".35">
      <rect x="165" y="168" width="22" height="176" rx="11"/>
      <rect x="245" y="144" width="22" height="224" rx="11"/>
      <rect x="325" y="168" width="22" height="176" rx="11"/>
    </g>
    <g fill="{{ icon_shadow }}" transform="translate(0 6)">
      <circle cx="176" cy="262" r="27"/><circle cx="256" cy="204" r="27"/><circle cx="336" cy="292" r="27"/>
    </g>
    <circle cx="176" cy="262" r="27" fill="{{ icon_paper }}"/>
    <circle cx="256" cy="204" r="27" fill="{{ icon_mark }}"/>
    <circle cx="336" cy="292" r="27" fill="{{ icon_paper }}"/>
  </g>
</svg>
