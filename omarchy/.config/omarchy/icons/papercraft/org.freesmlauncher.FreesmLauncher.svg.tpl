<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Freesm Launcher</title>
  <desc>A hexagonal block with a smaller pale block set into it, after the launcher's logo.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
  </defs>
  <g transform="translate(256 256) scale(1.2) translate(-256 -256)">
    <polygon points="256,82 406,168 406,342 256,428 106,342 106,168" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
    <polygon points="106,168 256,254 256,428 106,342" fill="url(#main)"/>
    <polygon points="256,254 406,168 406,342 256,428" fill="url(#main)"/>
    <polygon points="256,254 406,168 406,342 256,428" fill="{{ icon_shadow }}" opacity=".32"/>
    <polygon points="256,82 406,168 256,254 106,168" fill="{{ icon_mark }}"/>
    <!-- The inner block. -->
    <polygon points="256,168 332,212 332,299 256,343 180,299 180,212" fill="{{ icon_paper }}"/>
    <polygon points="180,212 256,256 256,343 180,299" fill="{{ icon_shadow }}" opacity=".16"/>
    <polygon points="256,256 332,212 332,299 256,343" fill="{{ icon_shadow }}" opacity=".34"/>
  </g>
</svg>
