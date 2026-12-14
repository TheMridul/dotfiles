<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Online Accounts</title>
  <desc>A cloud in the main color with a pale account badge in front.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
  </defs>
  <g transform="translate(256 256) scale(1.2) translate(-256 -256)">
    <path d="M152 372a76 76 0 0 1-12-151a66 66 0 0 1 84-62a100 100 0 0 1 172 70a72 72 0 0 1-14 143Z" fill="{{ icon_shadow }}" transform="translate(0 8)"/>
    <path d="M152 372a76 76 0 0 1-12-151a66 66 0 0 1 84-62a100 100 0 0 1 172 70a72 72 0 0 1-14 143Z" fill="url(#main)"/>
    <!-- The account. -->
    <circle cx="256" cy="244" r="38" fill="{{ icon_paper }}"/>
    <path d="M184 344a72 52 0 0 1 144 0Z" fill="{{ icon_paper }}" stroke="{{ icon_paper }}" stroke-width="8" stroke-linejoin="round"/>
  </g>
</svg>
