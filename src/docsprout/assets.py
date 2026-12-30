"""Shared DocSprout browser assets."""

from hashlib import sha1

SITE_CSS = r'''
:root{
  color-scheme:light dark;
  --dk-accent:#2563eb;
  --dk-accent-secondary:#0ea5e9;
  --dk-bg:#fff;
  --dk-surface:#f8fafc;
  --dk-text:#1c2433;
  --dk-muted:#526074;
  --dk-border:#dfe5ed;
  --dk-code-bg:#f5f7fa;
  --dk-code-text:#e5e7eb;
  --dk-raised:#fff;
  --dk-focus-ring:#087ea4;
  --dk-interactive:color-mix(in srgb,var(--dk-accent) 78%,#000);
  --dk-on-interactive:#fff;
  --dk-content-width:46rem;
  --dk-reading-width:60ch;
  --dk-shell-width:90rem;
  --dk-radius:.5rem;
  --dk-space-1:.25rem;
  --dk-space-2:.5rem;
  --dk-space-3:.75rem;
  --dk-space-4:1rem;
  --dk-space-5:1.5rem;
  --dk-space-6:2rem;
  --dk-space-7:3rem;
  --dk-shadow:0 .75rem 2rem color-mix(in srgb,#1e293b 12%,transparent);
  --dk-focus-offset:.2rem;
  --dk-control-height:2.5rem;
  --dk-z-header:2;
  --dk-z-progress:3;
  --dk-z-results:4;
  --dk-z-skip:5;
  --dk-sticky-top:6rem;
  --dk-sticky-offset:7rem;
  --dk-font-ui:system-ui,-apple-system,"Segoe UI",Inter,"Aptos",sans-serif;
  --dk-font-display:var(--dk-font-ui);
  --dk-font-body:var(--dk-font-ui);
  --dk-font-mono:ui-monospace,SFMono-Regular,Menlo,Consolas,"Cascadia Code",monospace;
}
html[data-content-width="compact"]{--dk-content-width:40rem;--dk-reading-width:54ch;--dk-shell-width:84rem}
html[data-content-width="wide"]{--dk-content-width:54rem;--dk-reading-width:64ch;--dk-shell-width:98rem}
html[data-theme="light"]{color-scheme:light}
html[data-theme="dark"]{color-scheme:dark;--dk-bg:#0f1117;--dk-surface:#171b25;--dk-text:#e6eaf0;--dk-muted:#adb7c8;--dk-border:#303746;--dk-code-bg:#10131b;--dk-raised:#1e2430;--dk-focus-ring:#67e8f9;--dk-interactive:color-mix(in srgb,var(--dk-accent) 45%,#fff);--dk-shadow:0 .75rem 2rem color-mix(in srgb,#000 55%,transparent),0 1px 0 color-mix(in srgb,#fff 6%,transparent)}
html[data-visual-theme="paper"]{--dk-bg:#fdfbf7;--dk-surface:#f4eee3;--dk-text:#312d26;--dk-muted:#6c6254;--dk-border:#d7cab7;--dk-code-bg:#f3ecdf;--dk-code-text:#3a332a;--dk-raised:#fffefb;--dk-focus-ring:#9a3412;--dk-interactive:color-mix(in srgb,var(--dk-accent) 78%,#000);--dk-shadow:0 .75rem 2rem color-mix(in srgb,#4a3b2a 14%,transparent);--dk-radius:.15rem;--dk-font-display:Georgia,"Times New Roman",serif;--dk-font-body:Georgia,"Times New Roman",serif}
html[data-visual-theme="paper"][data-theme="dark"]{color-scheme:dark;--dk-bg:#1c1a17;--dk-surface:#29251f;--dk-text:#f7f0e5;--dk-muted:#c9bcaa;--dk-border:#554b3d;--dk-code-bg:#11100e;--dk-code-text:#e9e1d3;--dk-raised:#24211c;--dk-focus-ring:#fdba74;--dk-interactive:color-mix(in srgb,var(--dk-accent) 45%,#fff);--dk-shadow:0 .75rem 2rem color-mix(in srgb,#000 55%,transparent),0 1px 0 color-mix(in srgb,#f7f0e5 7%,transparent)}
html[data-visual-theme="e-ink"]{color-scheme:light;--dk-bg:#fff;--dk-surface:#f2f2ee;--dk-text:#121212;--dk-muted:#4a4a4a;--dk-border:#d8d8d2;--dk-code-bg:#f5f5f3;--dk-code-text:#121212;--dk-raised:#fff;--dk-focus-ring:#121212;--dk-interactive:color-mix(in srgb,var(--dk-accent) 78%,#000);--dk-shadow:none;--dk-radius:0}
html[data-visual-theme="e-ink"][data-theme="dark"]{color-scheme:dark;--dk-bg:#0d0d0d;--dk-surface:#181818;--dk-text:#dadada;--dk-muted:#9b9b9b;--dk-border:#303030;--dk-code-bg:#050505;--dk-code-text:#d6d6d6;--dk-raised:#1e1e1e;--dk-focus-ring:#f5f5f5;--dk-interactive:color-mix(in srgb,var(--dk-accent) 45%,#fff)}
html[data-visual-theme="glassmorphic"]{color-scheme:light;--dk-bg:#eaf1fa;--dk-surface:#f3f7fd;--dk-text:#14202f;--dk-muted:#47566e;--dk-border:#c2d1e6;--dk-code-bg:#0f1b2d;--dk-raised:#fff;--dk-focus-ring:#075985;--dk-interactive:color-mix(in srgb,var(--dk-accent) 78%,#000);--dk-radius:1rem;--dk-mesh-1:11%;--dk-mesh-2:10%;--dk-mesh-3:8%;--dk-mesh-4:7%;--dk-glass:linear-gradient(180deg,color-mix(in srgb,var(--dk-raised) 40%,transparent),transparent 45%),color-mix(in srgb,var(--dk-surface) 82%,transparent)}
html[data-visual-theme="glassmorphic"][data-theme="dark"]{color-scheme:dark;--dk-bg:#070b16;--dk-surface:#111b2e;--dk-text:#e9eeff;--dk-muted:#98abd0;--dk-border:#2b3a58;--dk-code-bg:#050810;--dk-raised:#1a2540;--dk-focus-ring:#67e8f9;--dk-interactive:color-mix(in srgb,var(--dk-accent) 45%,#fff);--dk-mesh-1:15%;--dk-mesh-2:14%;--dk-mesh-3:11%;--dk-mesh-4:9%}
@media(prefers-color-scheme:dark){html[data-visual-theme="classic"]:not([data-theme]){--dk-syn-property:#93c5fd;--dk-syn-keyword:#c4b5fd;--dk-syn-function:#67e8f9;--dk-syn-string:#86efac;--dk-syn-number:#fcd34d;--dk-syn-constant:#f9a8d4;--dk-syn-comment:#a2afc3;--dk-code-text:#e5e7eb;color-scheme:dark;--dk-bg:#0f1117;--dk-surface:#171b25;--dk-text:#e6eaf0;--dk-muted:#adb7c8;--dk-border:#303746;--dk-code-bg:#10131b;--dk-raised:#1e2430;--dk-focus-ring:#67e8f9;--dk-interactive:color-mix(in srgb,var(--dk-accent) 45%,#fff);--dk-shadow:0 .75rem 2rem color-mix(in srgb,#000 55%,transparent),0 1px 0 color-mix(in srgb,#fff 6%,transparent)}}
@media(prefers-color-scheme:dark){html[data-visual-theme="paper"]:not([data-theme]){color-scheme:dark;--dk-bg:#1c1a17;--dk-surface:#29251f;--dk-text:#f7f0e5;--dk-muted:#c9bcaa;--dk-border:#554b3d;--dk-code-bg:#11100e;--dk-code-text:#e9e1d3;--dk-raised:#24211c;--dk-focus-ring:#fdba74;--dk-interactive:color-mix(in srgb,var(--dk-accent) 45%,#fff);--dk-shadow:0 .75rem 2rem color-mix(in srgb,#000 55%,transparent),0 1px 0 color-mix(in srgb,#f7f0e5 7%,transparent)}}
@media(prefers-color-scheme:dark){html[data-visual-theme="e-ink"]:not([data-theme]){color-scheme:dark;--dk-bg:#0d0d0d;--dk-surface:#181818;--dk-text:#dadada;--dk-muted:#9b9b9b;--dk-border:#303030;--dk-code-bg:#050505;--dk-code-text:#d6d6d6;--dk-raised:#1e1e1e;--dk-focus-ring:#f5f5f5;--dk-interactive:color-mix(in srgb,var(--dk-accent) 45%,#fff)}}
@media(prefers-color-scheme:dark){html[data-visual-theme="glassmorphic"]:not([data-theme]){color-scheme:dark;--dk-bg:#070b16;--dk-surface:#111b2e;--dk-text:#e9eeff;--dk-muted:#98abd0;--dk-border:#2b3a58;--dk-code-bg:#050810;--dk-raised:#1a2540;--dk-focus-ring:#67e8f9;--dk-interactive:color-mix(in srgb,var(--dk-accent) 45%,#fff);--dk-shadow:0 .75rem 2rem color-mix(in srgb,#000 55%,transparent),0 1px 0 color-mix(in srgb,#fff 6%,transparent);--dk-mesh-1:15%;--dk-mesh-2:14%;--dk-mesh-3:11%;--dk-mesh-4:9%}}
/* Base: stacking order (--dk-z-*) and sticky offsets (--dk-sticky-*) are defined in :root. */
*{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:6.5rem}
.visually-hidden{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
.skip-link{position:fixed;top:.5rem;left:.5rem;z-index:var(--dk-z-skip);transform:translateY(-200%);padding:.5rem .75rem;border:2px solid var(--dk-focus-ring);border-radius:var(--dk-radius);background:var(--dk-bg);color:var(--dk-text);font-family:var(--dk-font-ui);font-weight:700}
.skip-link:focus{transform:none}
body{margin:0;background:var(--dk-bg);color:var(--dk-text);font-family:var(--dk-font-body);font-size:17px;line-height:1.7;font-synthesis:none;font-kerning:normal;font-optical-sizing:auto;font-variant-ligatures:common-ligatures contextual;text-rendering:optimizeLegibility}
::selection{background:color-mix(in srgb,var(--dk-accent) 24%,transparent)}
.reading-progress{position:fixed;inset:0 0 auto;z-index:var(--dk-z-progress);height:3px;background:var(--dk-border);pointer-events:none}.reading-progress span{display:block;width:100%;height:100%;background:var(--dk-accent);transform:scaleX(0);transform-origin:left}
.site-header{position:sticky;top:0;z-index:var(--dk-z-header);border-bottom:1px solid var(--dk-border);background:var(--dk-bg)}
:is(.site-header,.sidebar,.toc,.mobile-nav,.capability-strip,.hero-actions,.release-context){font-family:var(--dk-font-ui)}
.brand>span{color:var(--dk-text)}.brand em{color:var(--dk-interactive);font-style:normal}
.brand-row{display:contents}
.mobile-version{display:none}
.brand-mark{display:block;width:1.35rem;height:1.35rem;flex:0 0 1.35rem}
.search-control{position:relative;display:flex;align-items:center;flex:1;grid-column:2;grid-row:2;min-width:12rem;max-width:30rem;align-self:stretch}
.topbar .search-control input{width:100%;min-width:0;max-width:none;height:var(--dk-control-height);min-height:var(--dk-control-height);padding:.55rem 2.25rem .55rem .75rem;border:1px solid var(--dk-border);border-radius:var(--dk-radius);background:var(--dk-surface);color:var(--dk-text);font:inherit;font-size:.82rem}
.search-control kbd{position:absolute;top:50%;transform:translateY(-50%);right:.45rem;border:1px solid var(--dk-border);border-radius:.2rem;padding:0 .22rem;color:var(--dk-muted);font-family:var(--dk-font-mono);font-size:.7rem;line-height:1.3}
select,button{min-height:2.5rem;border:1px solid var(--dk-border);border-radius:var(--dk-radius);padding:.35rem .5rem;background:var(--dk-surface);color:var(--dk-text);font:inherit;font-size:.82rem}
button:focus-visible,a:focus-visible,input:focus-visible,select:focus-visible,summary:focus-visible{outline:3px solid var(--dk-focus-ring);outline-offset:3px}
.topbar .search-control input::placeholder{color:var(--dk-muted);opacity:1}
.sidebar a:focus-visible,.toc a:focus-visible,.sidebar .nav-group summary:focus-visible{outline-offset:-3px}
.prose pre :focus-visible{outline-color:var(--dk-code-text)}
.shell{max-width:var(--dk-shell-width);margin:auto;display:grid;grid-template-columns:minmax(12rem,15rem) minmax(0,var(--dk-content-width)) minmax(10rem,13rem);gap:clamp(1.75rem,3.5vw,3.5rem);padding:clamp(2rem,5vw,4rem) clamp(1rem,3vw,2rem) 3rem}
.shell-no-toc{grid-template-columns:minmax(12rem,15rem) minmax(0,var(--dk-content-width));justify-content:center}
.sidebar{position:sticky;top:var(--dk-sticky-top);align-self:start;max-height:calc(100vh - var(--dk-sticky-offset));overflow:auto;padding-right:.35rem;font-size:.86rem;line-height:1.45;scrollbar-color:var(--dk-border) transparent;scrollbar-width:thin}
.sidebar a{display:block;padding:.42rem .7rem;border-left:2px solid transparent;border-radius:0 .25rem .25rem 0;color:var(--dk-text);font-size:.88rem;font-weight:500;text-decoration:none;overflow-wrap:anywhere}
.sidebar a:hover{background:var(--dk-surface);color:var(--dk-text);text-decoration:none}
.sidebar a.active{border-left:2px solid var(--dk-accent);background:color-mix(in srgb,var(--dk-accent) 9%,transparent);color:var(--dk-interactive);font-weight:700;text-decoration:none}
.sidebar h2{margin:1.85rem 0 .55rem;padding-left:.7rem;color:var(--dk-muted);font-size:.75rem;font-weight:650;letter-spacing:.12em;text-transform:uppercase}
.sidebar h2:first-child{margin-top:.25rem}
.nav-group{margin:0 0 .25rem;padding:0;border:0}
.nav-group summary{display:flex;align-items:center;justify-content:space-between;gap:.5rem;margin:0;padding:.42rem .5rem .42rem .7rem;border-radius:.25rem;color:var(--dk-text);font-size:.86rem;font-weight:650;cursor:pointer;list-style:none}
.nav-group summary::-webkit-details-marker{display:none}
.nav-group summary::after{content:"\203A";flex:0 0 auto;color:var(--dk-muted);font-size:1rem;font-weight:400;line-height:1;transition:transform .15s ease}
.nav-group[open] summary::after{transform:rotate(90deg)}
.nav-group summary:hover{background:var(--dk-surface)}
.nav-group-links{display:flex;flex-direction:column;margin:.15rem 0 .35rem .7rem;padding-left:.55rem;border-left:1px solid var(--dk-border)}
.nav-group-links a{padding:.34rem .6rem;font-size:.84rem}
.prose{min-width:0;max-width:var(--dk-content-width);padding-bottom:var(--dk-space-2);scroll-margin-top:6.5rem}
.page-context{margin:0 0 .85rem;color:var(--dk-muted);font-family:var(--dk-font-ui);font-size:.72rem;font-weight:700;letter-spacing:.08em;line-height:1.4;text-transform:uppercase;overflow-wrap:anywhere}.page-context ol{list-style:none;display:flex;flex-wrap:wrap;align-items:baseline;gap:.35rem 0;margin:0;padding:0}.page-context li{display:inline}.page-context li+li::before{content:"/";margin:0 .6rem;color:var(--dk-muted);opacity:.55;letter-spacing:0}.page-context a{color:var(--dk-muted);text-decoration:none}.page-context a:hover{color:var(--dk-interactive);text-decoration:underline}
.prose h1,.prose h2,.prose h3{font-family:var(--dk-font-display);font-weight:720;letter-spacing:-.032em;text-wrap:balance;scroll-margin-top:6.5rem}
.prose :is(h1,h2,h3,h4,h5,h6,dt,dd){overflow-wrap:anywhere}
.prose h1{font-size:clamp(2.3rem,4vw,3rem);line-height:1.12;max-width:none;margin:0 0 1.25rem}
.prose h2{margin:3.5rem 0 .8rem;padding-top:.25rem;font-size:1.7rem;line-height:1.2}
.prose h3{margin:2.5rem 0 .6rem;font-size:1.25rem;line-height:1.3}
.prose h4,.prose h5,.prose h6{font-family:var(--dk-font-display);font-weight:700;letter-spacing:0;text-wrap:balance;scroll-margin-top:6.5rem}
.prose h4{font-size:1.05rem;line-height:1.4;margin:1.9rem 0 .5rem}
.prose h5{font-size:.95rem;line-height:1.4;margin:1.7rem 0 .45rem}
.prose h6{font-size:.85rem;line-height:1.45;margin:1.6rem 0 .4rem;color:var(--dk-muted);letter-spacing:.05em;text-transform:uppercase}
.prose p,.prose li,.prose dl{max-width:var(--dk-reading-width)}
.prose img{max-width:100%;height:auto}
.flow{margin:1.75rem 0;text-align:center}
.flow .figure-open{margin:auto}
.flow svg{display:block;margin:auto;max-width:100%;height:auto}
:is(.flow,.image-viewer) svg rect{fill:var(--dk-surface);stroke:var(--dk-border);stroke-width:2}
:is(.flow,.image-viewer) svg text{fill:var(--dk-text);font:600 15px var(--dk-font-mono);text-anchor:middle}
:is(.flow,.image-viewer) svg path{fill:none;stroke:var(--dk-interactive);stroke-width:2}
:is(.flow,.image-viewer) svg polygon{fill:var(--dk-interactive)}
.image-viewer .canvas svg{margin:auto;flex:none;height:auto;align-self:center;user-select:none}
@media print{.flow svg{max-height:80vh}}
.figure-open{display:block;padding:0;border:0;background:transparent;cursor:zoom-in;max-width:100%}
.figure-open img{display:block}
.image-viewer{box-sizing:border-box;width:100%;height:100%;max-width:none;max-height:none;padding:1rem;border:0;background:var(--dk-bg);color:var(--dk-text)}
.image-viewer[open]{display:flex;flex-direction:column;gap:.75rem}
.image-viewer nav{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:.5rem}
.image-viewer button{min-width:2.75rem;min-height:2.75rem;border:1px solid var(--dk-border);border-radius:.5rem;background:var(--dk-raised);color:inherit;font:inherit;cursor:pointer}
.image-viewer figure{margin:0;flex:1;min-height:0;display:flex;flex-direction:column;gap:.75rem}
.image-viewer figcaption{text-align:center;max-height:25%;overflow:auto}
.image-viewer .canvas{flex:1;overflow:auto;display:flex;cursor:grab}
.image-viewer img{margin:auto;flex:none;max-width:none;user-select:none}
@media print{.image-viewer[open]{display:none}}
.prose ul,.prose ol{margin:1rem 0 1.35rem;padding-left:1.45rem}
.prose blockquote{max-width:var(--dk-reading-width);margin:1.5rem 0;padding:.2rem 1.25rem;border-left:3px solid var(--dk-border);color:var(--dk-muted)}
.prose hr{margin:3rem 0;border:0;border-top:1px solid var(--dk-border)}
html[data-visual-theme="paper"] .prose{padding:clamp(1rem,3vw,2.5rem);border:1px solid var(--dk-border);background:var(--dk-raised);box-shadow:0 4px 0 -1px var(--dk-bg),0 4px 0 var(--dk-border),0 14px 32px -24px var(--dk-text)}
html[data-visual-theme="paper"] .prose :is(h1,h2,h3){font-weight:500;letter-spacing:-.035em}
html[data-visual-theme="paper"] .prose blockquote{border-left-color:color-mix(in srgb,var(--dk-accent) 38%,var(--dk-border));background:color-mix(in srgb,var(--dk-surface) 62%,transparent);font-style:italic;font-size:1.04em}
html[data-visual-theme="paper"] .capability-strip li{box-shadow:0 4px 0 -1px var(--dk-bg),0 4px 0 var(--dk-border)}
html[data-visual-theme="paper"] .prose hr{border-top-style:dashed;border-top-color:color-mix(in srgb,var(--dk-muted) 45%,transparent)}
/* E-ink keeps structural rules and removes decorative depth and motion. */
html[data-visual-theme="e-ink"]{--dk-font-body:system-ui,sans-serif;--dk-font-display:var(--dk-font-body)}
html[data-visual-theme="e-ink"] :is(.prose pre,.capability-strip li,.search-results,.hero){box-shadow:none;border-color:var(--dk-border)}
html[data-visual-theme="e-ink"] .prose pre{border-color:light-dark(var(--dk-muted),var(--dk-border))}
html[data-visual-theme="e-ink"] .code-bar .copy-code{border-color:light-dark(var(--dk-muted),#ffffff59);background:light-dark(var(--dk-raised),#ffffff12)}
html[data-visual-theme="e-ink"] .hero{border-color:var(--dk-text)}
html:not([data-visual-theme="glassmorphic"]) .hero::before,html:not([data-visual-theme="glassmorphic"]) .hero::after{display:none}
html[data-visual-theme="e-ink"] .prose :is(.hero-actions a,.capability-strip li){box-shadow:none;transition:none}
html[data-visual-theme="e-ink"] .prose h2{padding-bottom:.35rem;border-bottom:1px solid var(--dk-border)}
html[data-visual-theme="e-ink"] .prose h3{font-size:1.1rem;letter-spacing:.06em;text-transform:uppercase}
html[data-visual-theme="e-ink"] .prose hr{border-top:3px double var(--dk-text)}
html[data-visual-theme="e-ink"] .prose tbody tr:nth-child(even){background:none}
html[data-visual-theme="e-ink"] .admonition{--admonition-accent:var(--dk-text)}
html[data-visual-theme="e-ink"] body{--dk-accent:var(--dk-text);--dk-accent-secondary:var(--dk-muted);--dk-interactive:var(--dk-text);--dk-focus-ring:var(--dk-text);--dk-on-interactive:var(--dk-bg)}
html[data-visual-theme="e-ink"] .admonition.note{border-left-width:2px}
html[data-visual-theme="e-ink"] .admonition.tip{border-left:3px dashed var(--dk-text)}
html[data-visual-theme="e-ink"] .admonition.important{border-left:6px double var(--dk-text)}
html[data-visual-theme="e-ink"] .admonition.warning{border:2px solid var(--dk-text);border-left-width:6px}
html[data-visual-theme="e-ink"] .admonition.tip>strong::before{background:none;box-shadow:inset 0 0 0 1.5px var(--dk-text)}
html[data-visual-theme="e-ink"] .admonition.important>strong::before{border-radius:0}
html[data-visual-theme="e-ink"] .admonition.warning>strong::before{border-radius:0;transform:rotate(45deg) scale(.82)}
html[data-visual-theme="e-ink"] .syntax-highlight [class*="tok-"]{color:inherit}
html[data-visual-theme="e-ink"] .syntax-highlight :is(.tok-keyword,.tok-heading){font-weight:700}
html[data-visual-theme="e-ink"] .syntax-highlight .tok-comment{font-style:italic;color:color-mix(in srgb,var(--dk-code-text) 72%,var(--dk-code-bg))}
html[data-visual-theme="classic"]{--dk-syn-property:#155597;--dk-syn-keyword:#6635a7;--dk-syn-function:#035f78;--dk-syn-string:#146346;--dk-syn-number:#934308;--dk-syn-constant:#a02955;--dk-syn-comment:#526074;--dk-code-text:#243149}
html[data-visual-theme="classic"][data-theme="dark"]{--dk-syn-property:#93c5fd;--dk-syn-keyword:#c4b5fd;--dk-syn-function:#67e8f9;--dk-syn-string:#86efac;--dk-syn-number:#fcd34d;--dk-syn-constant:#f9a8d4;--dk-syn-comment:#a2afc3;--dk-code-text:#e5e7eb}
html[data-visual-theme="paper"]{--dk-syn-property:#3d5a6c;--dk-syn-keyword:#8c3a1c;--dk-syn-function:#6a4a73;--dk-syn-string:#4b6427;--dk-syn-number:#835600;--dk-syn-constant:#963a3a;--dk-syn-comment:#736856}
html[data-visual-theme="paper"][data-theme="dark"]{--dk-syn-property:#a9c2cf;--dk-syn-keyword:#e3a07f;--dk-syn-function:#d2b6d8;--dk-syn-string:#bccb98;--dk-syn-number:#e2c27f;--dk-syn-constant:#e9a7a0;--dk-syn-comment:#a39784}
@media(prefers-color-scheme:dark){html[data-visual-theme="paper"]:not([data-theme]){--dk-syn-property:#a9c2cf;--dk-syn-keyword:#e3a07f;--dk-syn-function:#d2b6d8;--dk-syn-string:#bccb98;--dk-syn-number:#e2c27f;--dk-syn-constant:#e9a7a0;--dk-syn-comment:#a39784}}
html:is([data-visual-theme="paper"],[data-visual-theme="classic"]) .syntax-highlight :is(.tok-property,.tok-heading){color:var(--dk-syn-property)}html:is([data-visual-theme="paper"],[data-visual-theme="classic"]) .syntax-highlight .tok-keyword{color:var(--dk-syn-keyword)}html:is([data-visual-theme="paper"],[data-visual-theme="classic"]) .syntax-highlight .tok-function{color:var(--dk-syn-function)}html:is([data-visual-theme="paper"],[data-visual-theme="classic"]) .syntax-highlight .tok-string{color:var(--dk-syn-string)}html:is([data-visual-theme="paper"],[data-visual-theme="classic"]) .syntax-highlight :is(.tok-number,.tok-code){color:var(--dk-syn-number)}html:is([data-visual-theme="paper"],[data-visual-theme="classic"]) .syntax-highlight :is(.tok-boolean,.tok-constant){color:var(--dk-syn-constant)}html:is([data-visual-theme="paper"],[data-visual-theme="classic"]) .syntax-highlight .tok-comment{color:var(--dk-syn-comment)}
/* Georgia's old-style "0" is narrow, so Paper needs fewer ch for the same measure. */
html[data-visual-theme="paper"]{--dk-reading-width:49ch}html[data-visual-theme="paper"][data-content-width="compact"]{--dk-reading-width:46ch}html[data-visual-theme="paper"][data-content-width="wide"]{--dk-reading-width:53ch}
html[data-visual-theme="paper"] .prose pre{border-color:var(--dk-border)}
html[data-visual-theme="paper"] .code-bar .copy-code{border-color:color-mix(in srgb,var(--dk-code-text) 30%,transparent);background:color-mix(in srgb,var(--dk-code-text) 6%,transparent)}
html[data-visual-theme="paper"] .code-lang{opacity:.85}
html[data-visual-theme="glassmorphic"] .prose pre{background:color-mix(in srgb,var(--dk-code-bg) 88%,transparent);border-color:color-mix(in srgb,var(--dk-code-text) 14%,transparent);box-shadow:inset 0 1px 0 color-mix(in srgb,#fff 10%,transparent),var(--dk-shadow)}
@supports((backdrop-filter:blur(1px)) or (-webkit-backdrop-filter:blur(1px))){html[data-visual-theme="glassmorphic"] .prose pre{backdrop-filter:blur(14px) saturate(1.2);-webkit-backdrop-filter:blur(14px) saturate(1.2)}}
html[data-visual-theme="e-ink"] .prose a:not(:where(.hero-actions a,.page-navigation a)){text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:.18em}
html[data-visual-theme="e-ink"] .prose a:not(:where(.hero-actions a,.page-navigation a)):hover{text-decoration-thickness:2px}
html[data-visual-theme="e-ink"] .prose blockquote{border-left-color:var(--dk-text);font-style:italic}
html[data-visual-theme="e-ink"] .table-scroll{border-color:var(--dk-text)}
html[data-visual-theme="e-ink"] .prose th{border-bottom:2px solid var(--dk-text)}
html[data-visual-theme="e-ink"] .reading-progress span{background:var(--dk-text)}
html[data-visual-theme="e-ink"] .release-context{border-left-color:var(--dk-text)}
html[data-visual-theme="e-ink"] .sidebar a.active{border-left-color:var(--dk-interactive)}
html[data-visual-theme="e-ink"] ::selection,html[data-visual-theme="e-ink"]::selection{background:color-mix(in srgb,var(--dk-text) 18%,transparent)}
.task-list{display:inline-block;width:1.25em;color:var(--dk-interactive);font-weight:700}
.prose .capability-strip{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));align-items:stretch;grid-template-rows:minmax(0,1fr);gap:var(--dk-space-3);margin:0 0 2.75rem;padding:0;list-style:none}
.capability-strip li{display:flex;flex-direction:column;align-self:stretch;min-height:0;padding:1.15rem 1.2rem;border:1px solid var(--dk-border);border-radius:var(--dk-radius);max-width:none;background:var(--dk-raised);line-height:1.5;transition:border-color .18s ease,box-shadow .18s ease,transform .18s ease}
.capability-strip strong{display:block;font-family:var(--dk-font-display);font-size:.88rem;font-weight:750;letter-spacing:.01em;line-height:1.35;color:var(--dk-text)}
.capability-strip span{display:block;margin-top:.5rem;color:var(--dk-muted);font-size:.84rem;line-height:1.6}
.release-context{display:flex;gap:.65rem;align-items:baseline;margin:1.5rem 0;padding:.75rem 1rem;border-left:3px solid var(--dk-accent);border-radius:0 .3rem .3rem 0;background:var(--dk-surface);font-size:.82rem}.release-context strong{font-family:var(--dk-font-display);font-size:.76rem;letter-spacing:.08em;text-transform:uppercase}.release-context span{color:var(--dk-muted);font-family:var(--dk-font-mono);font-size:.8rem}
.prose a{color:var(--dk-interactive);font-weight:650;text-decoration-thickness:.08em;text-underline-offset:.16em}
.prose a:hover{text-decoration-thickness:.13em}
.prose pre{position:relative;overflow:auto;margin:1.5rem 0;padding:1.1rem 1.25rem 1.25rem;border:1px solid color-mix(in srgb,var(--dk-border) 55%,transparent);border-radius:var(--dk-radius);background:var(--dk-code-bg);color:var(--dk-code-text);font-size:.9rem;line-height:1.65;tab-size:2;box-shadow:var(--dk-shadow);scrollbar-color:#64748b var(--dk-code-bg);scrollbar-width:thin}
.code-bar{position:sticky;left:1.25rem;display:flex;align-items:center;gap:.6rem;margin-bottom:.9rem;white-space:normal}
.code-bar .code-lang{min-width:0;overflow-wrap:anywhere}
.code-bar .copy-code{flex:none}
.prose pre:focus-visible,.table-scroll:focus-visible{outline:3px solid var(--dk-focus-ring);outline-offset:3px}
.code-lang{color:var(--dk-code-text);font-family:var(--dk-font-mono);font-size:.78rem;opacity:.9;letter-spacing:.04em;text-transform:lowercase}
.prose code{font-family:var(--dk-font-mono);font-size:.88em}
.prose :not(pre)>code{background:var(--dk-surface);border:1px solid var(--dk-border);padding:.08rem .28rem;border-radius:.2rem;color:var(--dk-text);font-weight:650;line-height:1.4;hyphens:none;overflow-wrap:break-word}
.syntax-highlight .tok-property{color:#93c5fd}.syntax-highlight .tok-keyword{color:#c4b5fd}.syntax-highlight .tok-function{color:#67e8f9}.syntax-highlight .tok-string{color:#86efac}.syntax-highlight .tok-number{color:#fcd34d}.syntax-highlight .tok-boolean{color:#f9a8d4}.syntax-highlight .tok-constant{color:#fda4af}.syntax-highlight .tok-comment{color:#94a3b8;font-style:italic}.syntax-highlight .tok-heading{color:#93c5fd;font-weight:700}.syntax-highlight .tok-code{color:#fcd34d}
.code-bar .copy-code{margin-left:auto;min-height:2rem;padding:.3rem .55rem;border-color:#ffffff59;border-color:color-mix(in srgb,#fff 35%,transparent);border-radius:.25rem;background:#ffffff12;background:color-mix(in srgb,#fff 7%,transparent);color:inherit;font-family:var(--dk-font-mono);font-size:.78rem;line-height:1.3;letter-spacing:.01em;opacity:.95;transition:opacity .15s ease}.prose pre:hover .copy-code,.copy-code:focus-visible{opacity:1}
.table-scroll{overflow:auto;margin:1.5rem 0;border:1px solid var(--dk-border);border-radius:var(--dk-radius);-webkit-overflow-scrolling:touch;scrollbar-color:var(--dk-border) transparent;scrollbar-width:thin}
.prose table{border-collapse:collapse;min-width:min(32rem,100%);width:100%;font-size:.9rem;line-height:1.5;font-variant-numeric:tabular-nums}
.prose th,.prose td{border:0;border-bottom:1px solid var(--dk-border);padding:.75rem .9rem;text-align:left;vertical-align:top}
.prose tr:last-child td{border-bottom:0}.prose tbody tr:nth-child(even){background:color-mix(in srgb,var(--dk-surface) 62%,transparent)}
.prose th{font-family:var(--dk-font-display);font-weight:700;background:var(--dk-surface);font-size:.88rem;letter-spacing:.01em}
.admonition{--admonition-accent:var(--dk-accent);display:grid;grid-template-columns:auto minmax(0,1fr);gap:.15rem .75rem;max-width:var(--dk-reading-width);margin:1.6rem 0;padding:1rem 1.1rem;border:1px solid var(--dk-border);border-left:4px solid var(--admonition-accent);border-radius:0 .4rem .4rem 0;background:var(--dk-surface)}
:root{--dk-callout-note:#0369a1;--dk-callout-important:#6d28d9;--dk-callout-tip:#0f766e;--dk-callout-warning:#92400e}
html[data-theme="dark"]{--dk-callout-note:#38bdf8;--dk-callout-important:#c4b5fd;--dk-callout-tip:#5eead4;--dk-callout-warning:#fbbf24}
@media(prefers-color-scheme:dark){html:not([data-theme]){--dk-callout-note:#38bdf8;--dk-callout-important:#c4b5fd;--dk-callout-tip:#5eead4;--dk-callout-warning:#fbbf24}}
.admonition.note{--admonition-accent:var(--dk-callout-note)}.admonition.important{--admonition-accent:var(--dk-callout-important)}.admonition.tip{--admonition-accent:var(--dk-callout-tip)}.admonition.warning{--admonition-accent:var(--dk-callout-warning)}
.banner{display:block;width:100%;max-width:100%;height:auto;max-height:16rem;margin:0 0 1.75rem;border:1px solid var(--dk-border);border-radius:var(--dk-radius);object-fit:cover}
/* Search popover: anchored to .search-control, floats above content at --dk-z-results. */
.search-results{position:absolute;top:calc(100% + .4rem);left:0;right:0;width:auto;max-width:34rem;max-height:min(60vh,30rem);overflow:auto;padding:.45rem;background:var(--dk-raised);border:1px solid var(--dk-border);border-radius:var(--dk-radius);box-shadow:var(--dk-shadow);z-index:var(--dk-z-results)}
.search-results a{display:block;padding:.7rem .75rem;border-radius:.25rem;color:var(--dk-text);text-decoration:none}.search-results small{display:block;margin-top:.2rem;color:var(--dk-muted);font-size:.76rem;line-height:1.45}.search-results mark{padding:0 .1em;background:color-mix(in srgb,var(--dk-accent) 22%,transparent);border-radius:.1rem;color:var(--dk-text);font-weight:700}.search-empty{margin:.25rem;padding:.7rem .75rem;color:var(--dk-muted);font-size:.82rem}.search-count{margin:.25rem .75rem .35rem;color:var(--dk-muted);font-size:.72rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase}
.mobile-nav{display:none}.toc{position:sticky;top:var(--dk-sticky-top);align-self:start;max-height:calc(100vh - var(--dk-sticky-offset));overflow:auto;padding-left:1rem;border-left:1px solid var(--dk-border);font-size:.8rem;line-height:1.4;color:var(--dk-muted);scrollbar-color:var(--dk-border) transparent;scrollbar-width:thin}
.inline-toc{display:none}
.inline-toc summary{min-height:2.75rem;padding:.65rem 0;font-family:var(--dk-font-ui);font-size:.86rem;font-weight:700}
.inline-toc nav{margin-top:.75rem;padding-top:.65rem;border-top:1px solid var(--dk-border)}
.prose .inline-toc a{display:block;padding:.5rem .25rem;color:var(--dk-text);font-family:var(--dk-font-ui);font-size:.85rem;font-weight:500;line-height:1.4;text-decoration:none;overflow-wrap:anywhere}
.prose .inline-toc a:hover{color:var(--dk-interactive);text-decoration:underline}
.prose .inline-toc a.is-active{color:var(--dk-interactive);font-weight:700;background:color-mix(in srgb,var(--dk-accent) 9%,transparent);box-shadow:inset 2px 0 var(--dk-accent)}
.prose .inline-toc .toc-level-3{padding-left:1rem}.prose .inline-toc .toc-level-4{padding-left:1.75rem}.prose .inline-toc .toc-level-5{padding-left:2.5rem}.prose .inline-toc .toc-level-6{padding-left:3.25rem}
.toc-title{margin:0 0 .65rem;font-family:var(--dk-font-display);font-size:.75rem;font-weight:750;letter-spacing:.1em;text-transform:uppercase;color:var(--dk-text)}
.toc a{display:block;padding:.3rem .6rem;border-left:2px solid transparent;color:var(--dk-muted);text-decoration:none;overflow-wrap:anywhere}.toc a:hover{background:var(--dk-surface);color:var(--dk-text)}.toc .toc-level-3{padding-left:1.15rem;font-size:.94em}.toc-empty-copy{margin:0;font-size:.9em}
.page-navigation{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));align-items:start;gap:var(--dk-space-3);margin:4rem 0 1rem;padding-top:1.25rem;border-top:1px solid var(--dk-border)}.page-navigation a{min-height:0;max-width:none;padding:0;border:0;border-radius:0;background:transparent;display:flex;flex-direction:column;color:var(--dk-text);font-family:var(--dk-font-display);text-decoration:none}.page-navigation a small{font-family:var(--dk-font-mono);font-size:.75rem;letter-spacing:.06em;text-transform:uppercase;color:var(--dk-muted)}.page-navigation a span{margin-top:.15rem;font-size:1rem;line-height:1.4}.page-navigation a:hover span{color:var(--dk-interactive)}.page-navigation .page-next{grid-column:2;margin-left:0;justify-self:end;text-align:right;align-items:flex-end}
.page-navigation a .page-nav-context{margin-top:.45rem;color:var(--dk-muted);font-family:var(--dk-font-ui);font-size:.75rem;line-height:1.4;overflow-wrap:anywhere}
.site-footer{display:flex;gap:1rem;flex-wrap:wrap;max-width:var(--dk-shell-width);margin:0 auto;padding:1.25rem clamp(1rem,3vw,2rem);border-top:1px solid var(--dk-border);color:var(--dk-muted);font-family:var(--dk-font-ui);font-size:.82rem}.site-footer a{color:var(--dk-interactive);font-weight:650;text-decoration:none}.site-footer a:hover{text-decoration:underline;text-decoration-thickness:.08em;text-underline-offset:.16em}
@media(max-width:1024px){.shell{grid-template-columns:13rem minmax(0,var(--dk-content-width));gap:2rem}.toc{display:none}.inline-toc{display:block;margin:1rem 0;padding:0 1rem;border:1px solid var(--dk-border);border-radius:var(--dk-radius);background:var(--dk-surface)}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{scroll-behavior:auto!important;transition-duration:.01ms!important;animation-duration:.01ms!important;animation-iteration-count:1!important}}
@media(forced-colors:active){button:focus-visible,a:focus-visible,input:focus-visible,select:focus-visible,summary:focus-visible{outline-color:Highlight}.reading-progress span{background:Highlight}}


.topbar{display:grid;grid-template-columns:auto minmax(12rem,30rem) max-content;grid-template-rows:auto var(--dk-control-height);gap:var(--dk-space-2) var(--dk-space-3);align-items:stretch;max-width:var(--dk-shell-width);margin:auto;padding:.65rem clamp(1rem,3vw,2rem)}
.brand{display:inline-flex;align-items:center;gap:.35rem;grid-row:1 / span 2;align-self:center;min-height:var(--dk-control-height);font-family:var(--dk-font-display);font-size:.95rem;font-weight:750;letter-spacing:-.025em;color:var(--dk-text);text-decoration:none;white-space:nowrap}
.brand-logo{display:block;width:2rem;height:2rem;flex:0 0 2rem;object-fit:contain}
.header-controls{grid-column:3;grid-row:1 / span 2;display:grid;grid-auto-flow:column;grid-auto-columns:minmax(5.2rem,max-content);align-items:stretch;gap:var(--dk-space-2)}
.header-control{display:grid;grid-template-rows:auto var(--dk-control-height);gap:.2rem;min-width:5.2rem}
.header-control>span{padding-left:.1rem;color:var(--dk-muted);font-size:.65rem;font-weight:700;letter-spacing:.08em;line-height:1;text-transform:uppercase}
.header-control select{width:100%;height:var(--dk-control-height);min-height:var(--dk-control-height);padding:.35rem .55rem;background:var(--dk-surface)}
.display-toggle{display:none}
select:hover,.topbar .search-control input:hover{border-color:color-mix(in srgb,var(--dk-accent) 52%,var(--dk-border))}
/* Shared surfaces and type; each style changes only its material and signature. */
.hero{position:relative;isolation:isolate;margin:0 0 2rem;padding:clamp(1.5rem,3vw,2.5rem);border:1px solid color-mix(in srgb,var(--dk-accent) 20%,var(--dk-border));border-radius:calc(var(--dk-radius)*2);background:var(--dk-surface);overflow:hidden}
.hero::before,.hero::after{content:"";position:absolute;inset:0;z-index:-1}
.hero::after{background-image:radial-gradient(color-mix(in srgb,var(--dk-accent) 14%,transparent) 1px,transparent 1px);background-size:1.15rem 1.15rem;-webkit-mask-image:linear-gradient(155deg,#000 8%,transparent 58%);mask-image:linear-gradient(155deg,#000 8%,transparent 58%)}
.hero h1{font-size:clamp(2.3rem,4vw,3.1rem);letter-spacing:-.04em;margin-bottom:1rem;overflow-wrap:break-word}
.hero-copy{min-width:0}
.hero .hero-copy>p{max-width:42rem;color:var(--dk-muted);font-size:1.16rem;line-height:1.62}
.hero .release-context{display:inline-flex;align-self:flex-start;margin:0 0 1.15rem}
.hero-actions{display:flex;flex-wrap:wrap;gap:.6rem;margin-top:1.6rem}
.prose .hero-actions a{display:inline-flex;align-items:center;justify-content:center;min-height:2.65rem;padding:.55rem 1.2rem;border-radius:var(--dk-radius);font-family:var(--dk-font-ui);font-size:.92rem;font-weight:700;text-decoration:none;transition:box-shadow .16s ease,border-color .16s ease}
.prose .hero-actions a:hover{text-decoration:none}
.prose .hero-primary{border:1px solid color-mix(in srgb,var(--dk-interactive) 72%,#000);background:var(--dk-interactive);color:var(--dk-on-interactive,#fff)}
.prose .hero-primary:hover{box-shadow:0 .45rem 1.1rem color-mix(in srgb,var(--dk-accent) 34%,transparent)}
.prose .hero-secondary{border:1px solid var(--dk-border);background:var(--dk-raised);color:var(--dk-interactive)}
.prose .hero-secondary:hover{border-color:color-mix(in srgb,var(--dk-accent) 44%,var(--dk-border))}
.hero.hero-art{display:flex;flex-direction:column;padding:0}
.hero.hero-art h1{font-size:clamp(2rem,3.5vw,3rem);letter-spacing:-.04em}
.hero.hero-art .hero-copy{padding:clamp(1.5rem,3vw,2rem)}
.hero-figure{overflow:hidden;border-bottom:1px solid var(--dk-border)}
.hero-figure .banner{display:block;width:100%;height:auto;max-height:10rem;margin:0;border:0;border-radius:0;object-fit:cover;object-position:center 68%}
.prose p{margin:1rem 0}
.prose li+li{margin-top:.35rem}
.prose li>ul,.prose li>ol{margin-top:.35rem;margin-bottom:.25rem}
.prose p,.prose li,.prose dd{text-wrap:pretty;orphans:3;widows:3}
.prose p,.prose li{overflow-wrap:break-word;hyphens:auto;-webkit-hyphens:auto;hyphenate-limit-chars:6 3 2}
.prose dl{margin:1.35rem 0}
.prose dt{margin-top:1rem;font-family:var(--dk-font-display);font-weight:750}
.prose dd{margin:.2rem 0 0 1.25rem;color:var(--dk-text)}
.prose :is(pre,.table-scroll,.admonition)+:is(h2,h3){margin-top:3.75rem}
.capability-strip[data-card-count="2"]{grid-template-columns:repeat(2,minmax(0,1fr))}
.capability-strip[data-card-count="3"]{grid-template-columns:repeat(3,minmax(0,1fr))}
.capability-strip[data-card-count="4"]{grid-template-columns:repeat(4,minmax(0,1fr))}
.prose[data-homepage="true"] .capability-strip{grid-template-columns:repeat(2,minmax(0,1fr))}
.card-icon{display:block;box-sizing:content-box;width:1.25rem;height:1.25rem;padding:.5rem;margin-bottom:1rem;border:1px solid var(--dk-border);border-radius:var(--dk-radius);background:var(--dk-surface);color:var(--dk-interactive)}
.capability-strip li+li{margin-top:0}
.prose pre code{display:block;min-width:max-content;font-size:.9rem;line-height:1.7;font-variant-ligatures:none}
.syntax-highlight .tok-keyword{font-weight:650}
.syntax-highlight .tok-function{font-weight:600}
.prose .code-line{display:inline-block;min-width:100%;vertical-align:top;padding-inline:.45rem;border-inline-start:3px solid transparent}
.prose [data-numbers] .code-line::before{content:attr(data-line);display:inline-block;min-width:3ch;margin-right:1.5ch;text-align:right;user-select:none;color:color-mix(in srgb,currentColor 78%,transparent)}
.prose .code-line.marked{background:color-mix(in srgb,currentColor 10%,transparent);border-color:currentColor}
.prose [data-file] .code-lang{text-transform:none;letter-spacing:normal;overflow-wrap:anywhere}
.prose pre:is(.language-bash,.language-sh,.language-shell,.language-zsh,.language-powershell,.language-ps1,.language-cmd) code,
.prose pre:has(.code-line) code{min-width:0;white-space:pre-wrap;overflow-wrap:anywhere}
@media print{
  .prose .syntax-highlight [class*="tok-"]{color:inherit!important}
  .prose .code-line{break-inside:avoid}
  .prose .code-line.marked{border-color:#000}
}
.prose tbody tr:hover{background:color-mix(in srgb,var(--dk-surface) 82%,transparent)}
.admonition>strong{grid-row:1;color:var(--admonition-accent);font-size:.76rem;letter-spacing:.07em;line-height:1.6;text-transform:uppercase}.admonition>strong::before{content:"";display:inline-block;width:.55em;height:.55em;margin-right:.45em;border-radius:50%;background:var(--admonition-accent);vertical-align:baseline}
.admonition>:not(strong){grid-column:2;min-width:0;margin:0;line-height:1.6}.admonition>:not(strong)+:not(strong){margin-top:.6rem}
.search-results a+a{margin-top:.15rem}
.search-results a:hover,.search-results a:focus-visible{background:var(--dk-surface);text-decoration:none}
.search-results a strong{display:block;font-family:var(--dk-font-display);font-size:.9rem;line-height:1.35}
.toc a.is-active{margin-left:-1.1rem;border-left-color:var(--dk-accent);color:var(--dk-interactive);font-weight:700;text-decoration:none}
.toc .toc-level-4{padding-left:1.5rem;font-size:.96em}
.toc .toc-level-5{padding-left:1.85rem;font-size:.92em}
.toc .toc-level-6{padding-left:2.2rem;font-size:.92em}
@media(hover:hover){.capability-strip li:hover{border-color:var(--dk-interactive)}html:not([data-visual-theme="e-ink"]) .capability-strip li:hover{transform:translateY(-2px);box-shadow:var(--dk-shadow)}html[data-visual-theme="glassmorphic"] .capability-strip li:hover{box-shadow:inset 0 1px 0 color-mix(in srgb,var(--dk-raised) 85%,transparent),0 .9rem 2.2rem -.6rem color-mix(in srgb,var(--dk-accent) 38%,transparent)}}
.prose :is(h2,h3)[id]{position:relative}.heading-anchor{margin-left:.5rem;color:var(--dk-muted);font-size:.75em;font-weight:400;text-decoration:none;opacity:0}.prose :is(h2,h3):hover .heading-anchor,.prose :is(h2,h3):focus-within .heading-anchor,.heading-anchor:focus-visible{opacity:1}.heading-anchor:hover{color:var(--dk-interactive)}
.site-footer .back-to-top{margin-left:auto;color:var(--dk-muted);font-weight:600;text-decoration:none}.site-footer .back-to-top:hover{color:var(--dk-interactive);text-decoration:underline}
/* Glass composites stay within palette.py contrast bounds; blur is optional. */
html[data-visual-theme="glassmorphic"] body{background:radial-gradient(46rem 32rem at 10% 12%,color-mix(in srgb,var(--dk-accent) var(--dk-mesh-1),transparent),transparent 58%),radial-gradient(38rem 30rem at 94% 8%,color-mix(in srgb,var(--dk-accent-secondary) var(--dk-mesh-2),transparent),transparent 55%),radial-gradient(42rem 34rem at 52% 118%,color-mix(in srgb,var(--dk-accent) var(--dk-mesh-3),transparent),transparent 60%),radial-gradient(28rem 24rem at 76% 74%,color-mix(in srgb,var(--dk-accent-secondary) var(--dk-mesh-4),transparent),transparent 55%),var(--dk-bg);background-attachment:fixed}
html[data-visual-theme="glassmorphic"] :is(.site-header,.hero,.capability-strip li,.release-context,.search-results,.mobile-nav){background:var(--dk-glass);border-color:color-mix(in srgb,var(--dk-raised) 30%,var(--dk-border));box-shadow:inset 0 1px 0 color-mix(in srgb,var(--dk-raised) 85%,transparent),inset 0 -1px 0 color-mix(in srgb,var(--dk-border) 45%,transparent),0 1.25rem 2.8rem -.55rem color-mix(in srgb,var(--dk-bg) 65%,transparent)}
html[data-visual-theme="glassmorphic"] .hero::before{background:radial-gradient(48rem 22rem at 12% -12%,color-mix(in srgb,var(--dk-accent) 34%,transparent),transparent 62%),radial-gradient(38rem 20rem at 96% 4%,color-mix(in srgb,var(--dk-accent-secondary) 30%,transparent),transparent 60%)}
html[data-visual-theme="glassmorphic"] .hero::after{background-image:radial-gradient(34rem 17rem at 88% 112%,color-mix(in srgb,var(--dk-accent-secondary) 26%,transparent),transparent 62%),radial-gradient(30rem 15rem at 6% -12%,color-mix(in srgb,var(--dk-accent) 24%,transparent),transparent 62%);background-size:auto;-webkit-mask-image:none;mask-image:none}
html[data-visual-theme="glassmorphic"][data-theme="dark"] .hero{border-color:color-mix(in srgb,var(--dk-accent) 38%,var(--dk-border))}
html[data-visual-theme="glassmorphic"] :is(.sidebar,.toc){padding:.5rem .75rem;border:1px solid var(--dk-border);border-radius:var(--dk-radius);background:var(--dk-glass)}
html[data-visual-theme="glassmorphic"] .sidebar h2:not(:first-child){margin-top:1.1rem}
html[data-visual-theme="glassmorphic"] .release-context{border-radius:.65rem}
html[data-visual-theme="glassmorphic"] .topbar :is(select,button,.search-control input){background:color-mix(in srgb,var(--dk-surface) 78%,transparent);border-color:color-mix(in srgb,var(--dk-raised) 30%,var(--dk-border));border-radius:var(--dk-radius);box-shadow:inset 0 1px 0 color-mix(in srgb,var(--dk-raised) 55%,transparent)}
@supports ((backdrop-filter:blur(2px)) or (-webkit-backdrop-filter:blur(2px))){
  html[data-visual-theme="glassmorphic"] .site-header{backdrop-filter:blur(28px) saturate(1.5);-webkit-backdrop-filter:blur(28px) saturate(1.5)}
  html[data-visual-theme="glassmorphic"] :is(.hero,.capability-strip li,.search-results,.sidebar,.toc,.mobile-nav,.topbar select,.topbar button,.topbar .search-control input){backdrop-filter:blur(20px) saturate(1.35);-webkit-backdrop-filter:blur(20px) saturate(1.35)}
}
/* Two features share a compact strip across themes. */
.prose .capability-strip[data-card-count="2"]{row-gap:0;border-block:1px solid var(--dk-border);margin-bottom:1.5rem}
.prose .capability-strip[data-card-count="2"]+h2{margin-top:1.5rem}
.prose ul.capability-strip[data-card-count="2"] li{display:grid;grid-template-columns:auto minmax(0,1fr);column-gap:.75rem;align-content:start;padding:1rem;background:none;border:0;border-radius:0;box-shadow:none;backdrop-filter:none;-webkit-backdrop-filter:none}
.prose .capability-strip[data-card-count="2"] .card-icon{grid-row:span 2;padding:0;margin:0;border:0;background:none}
.prose .capability-strip[data-card-count="2"] span{margin-top:.25rem}
.prose .capability-strip[data-card-count="2"] li:hover{transform:none;box-shadow:none}
html[data-visual-theme="paper"] .hero{background:var(--dk-raised);border-width:0 0 1px;border-radius:0}
html[data-visual-theme="paper"] .hero .hero-copy{padding:clamp(1rem,2vw,1.5rem) 0}
html[data-visual-theme="paper"] .hero .hero-copy>p{font-style:italic}
html[data-visual-theme="paper"] .prose[data-homepage="true"]>p:first-of-type::first-letter{float:left;margin:.06em .12em 0 0;font-family:var(--dk-font-display);font-size:3.1em;font-weight:700;line-height:1;color:var(--dk-interactive)}
html[data-visual-theme="e-ink"] .prose h1{border-bottom:3px double var(--dk-text);padding-bottom:.5rem}
@supports ((background-clip:text) or (-webkit-background-clip:text)){html[data-visual-theme="glassmorphic"] .hero h1{background:linear-gradient(135deg,var(--dk-interactive),var(--dk-text));-webkit-background-clip:text;background-clip:text;color:transparent}}
html[data-visual-theme="glassmorphic"] .hero-emoji h1{background:none;color:var(--dk-text)}
@supports not ((backdrop-filter:blur(2px)) or (-webkit-backdrop-filter:blur(2px))){html[data-visual-theme="glassmorphic"]{--dk-glass:var(--dk-surface)}}
.mobile-nav h2{font-size:.72rem;letter-spacing:.12em}
summary{cursor:pointer}
@media(max-width:768px){
  body{font-size:16px}
  .topbar{display:flex;flex-wrap:wrap;align-items:center}
  .brand-row{display:flex;align-items:center;gap:.5rem;flex:1 1 100%;min-width:0}
  .mobile-version{display:block;flex:none;max-width:40%;overflow-wrap:anywhere;color:var(--dk-muted);font:600 .8rem/1.4 var(--dk-font-mono)}
  .brand{flex:1 1 100%;min-width:0}
  .brand>span{min-width:0;overflow:hidden;text-overflow:ellipsis}
  .display-toggle{order:3;flex:none;display:inline-flex;align-items:center;gap:.45rem;min-height:2.75rem;padding:0 .85rem;font-family:var(--dk-font-ui);font-size:.875rem;font-weight:650}
  .display-toggle svg{flex:none;color:var(--dk-muted)}
  .display-toggle[aria-expanded="true"]{border-color:var(--dk-interactive);color:var(--dk-interactive)}
  .display-toggle[aria-expanded="true"] svg{color:currentColor}
  .header-controls{order:4;display:none;flex-basis:100%;min-width:0;flex-direction:column;gap:.5rem;padding:.25rem 0 .35rem}
  .site-header.is-display-open .header-controls{display:flex}
  .header-control{display:grid;grid-template-columns:5rem minmax(0,1fr);grid-template-rows:none;align-items:center;gap:.75rem}
  .header-control>span{font-size:.75rem}
  .topbar .header-control select{height:2.75rem;min-height:2.75rem;font-size:1rem}
  .search-control{order:2;flex:1 1 0;min-width:0;max-width:none}
  .topbar .search-control input{height:2.75rem;min-height:2.75rem;font-size:1rem}
  .shell{display:block;padding-top:1.5rem}
  .sidebar{display:none}
  .mobile-nav{display:block;margin:0;padding:0 1rem .75rem;border-bottom:1px solid var(--dk-border);background:var(--dk-surface)}
  .mobile-nav>summary{min-height:2.75rem;padding:.65rem 0;cursor:pointer;font-family:var(--dk-font-display);font-size:.86rem;font-weight:700;list-style-position:inside}
  .mobile-nav h2{margin:1rem 0 .35rem;padding-left:.25rem;color:var(--dk-muted);font-size:.75rem;letter-spacing:.1em;text-transform:uppercase}
  .mobile-nav .nav-group{margin:0 0 .2rem}
  .mobile-nav .nav-group summary{margin:0;padding:.55rem .25rem;color:var(--dk-text);font-size:.86rem;font-weight:650}
  .mobile-nav .nav-group-links{margin:.1rem 0 .3rem .25rem;padding-left:.5rem}
  .mobile-nav .nav-group-links a{display:block;padding:.55rem .25rem;color:var(--dk-muted);text-decoration:none}
  .mobile-nav nav>a{display:block;padding:.55rem .25rem;color:var(--dk-text);text-decoration:none}
  .mobile-nav a:hover{background:var(--dk-surface);color:var(--dk-text)}
  .mobile-nav a.active{color:var(--dk-interactive);font-weight:700}
  .toc{display:none}
  .prose h1{font-size:clamp(1.85rem,7vw,2.15rem);line-height:1.18;margin-bottom:1rem}
  .prose .inline-toc+p+h2{margin-top:1.75rem}
  .prose h2+pre{margin-top:1rem}
  .prose h2{font-size:1.5rem;margin-top:2.5rem}
  .prose h3{margin-top:1.8rem}
  .prose :is(pre,.table-scroll,.admonition)+:is(h2,h3){margin-top:2.5rem}
  .prose th,.prose td{padding:.6rem .7rem}
  .prose th{text-wrap:balance}
  .prose .code-bar .copy-code{min-height:2.75rem;opacity:1}
  html{scroll-padding-top:9rem}
  .prose{scroll-margin-top:9rem}
  .prose[data-homepage="false"] :is(h1,h2,h3,h4,h5,h6){scroll-margin-top:9rem}
  .copy-code{opacity:1}
  .capability-strip[data-card-count="4"],.capability-strip[data-card-count="3"]{grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media(max-width:600px){
  .prose .capability-strip[data-card-count="2"] li+li{border-top:1px solid var(--dk-border)}
  html[data-visual-theme="paper"] .prose{padding:0;border:0;box-shadow:none;background:transparent}
  .topbar{gap:.5rem}
  .site-header.is-compact .brand-row:not(:focus-within){display:contents}
  .site-header.is-compact .mobile-version{max-width:clamp(4rem,100% - 14rem,40%)}
  .site-header.is-compact .brand-row + .search-control kbd{display:none}
  .site-header.is-compact .brand-row + .search-control input{padding-right:.75rem}
  .site-header.is-compact .brand:not(:focus){position:absolute;width:1px;height:1px;min-height:0;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
  .site-header.is-compact .topbar{padding-block:.4rem}
  .header-controls{width:100%;gap:.35rem}
  .topbar select{width:100%;min-width:0}
  .prose .capability-strip,.prose[data-homepage="true"] .capability-strip{grid-template-columns:1fr}
  .page-navigation{grid-template-columns:1fr;margin-top:3rem}
  .page-navigation .page-next{grid-column:1;justify-self:start;text-align:left;align-items:flex-start}
}
@media(max-width:420px){
  .brand{font-size:.9rem}
  .topbar select,button{font-size:.78rem}
  .prose pre{padding:.75rem 1rem 1rem}
  .code-bar{left:1rem;margin-bottom:.65rem}
  .admonition{grid-template-columns:minmax(0,1fr);gap:.4rem;padding:.85rem 1rem}
  .admonition>:not(strong){grid-column:1}
}
@media screen and (max-width:420px){.prose pre{margin-inline:-.25rem}}
@media(hover:none){.search-control kbd{display:none}.topbar .search-control input{padding-right:.75rem}}
/* Classic: keep the page quiet and reserve the brand colour for wayfinding. */
@media screen {
  html[data-visual-theme="classic"] {
    --classic-hairline: 1px solid var(--dk-border);
    --classic-lift: 0 2px 4px #0f172a06, 0 10px 26px #0f172a08;
    --classic-selected: color-mix(in srgb,var(--dk-interactive) 10%,var(--dk-bg));
  }
  html[data-visual-theme="classic"][data-theme="dark"] { --classic-lift: none }
  @media (prefers-color-scheme:dark) {
    html[data-visual-theme="classic"]:not([data-theme]) { --classic-lift: none }
  }
  /* The full-height rail ends at the gutter, even on wide displays. */
  @media (min-width:769px) {
    html[data-visual-theme="classic"] .shell {
      position:relative; isolation:isolate; padding-block:2.5rem 4rem;
      min-height:calc(100vh - 9rem);
    }
    html[data-visual-theme="classic"] .shell:not(.shell-no-toc)::before {
      content:""; position:absolute; z-index:-1; grid-column:1 / 2;
      inset:0 -1rem 0 calc(-1 * clamp(1rem,3vw,2rem)); background:var(--dk-surface);
      border-right:var(--classic-hairline);
    }
    html[data-visual-theme="classic"] .topbar { grid-template-columns:minmax(0,1fr) minmax(12rem,1fr) max-content }
    html[data-visual-theme="classic"] .brand { min-width:0; font-size:1.05rem; gap:.6rem }
    html[data-visual-theme="classic"] .brand>span { overflow:hidden; text-overflow:ellipsis }
    html[data-visual-theme="classic"] .search-control { grid-row:1 / span 2; place-self:center end; width:100%; max-width:28rem }
  }
  html[data-visual-theme="classic"] .reading-progress { background:transparent; height:2px }
  html[data-visual-theme="classic"] .search-control::before,
  html[data-visual-theme="classic"] .search-control::after {
    content:""; position:absolute; pointer-events:none; color:var(--dk-muted);
  }
  html[data-visual-theme="classic"] .search-control::before {
    left:.9rem; top:calc(50% - .51rem); width:.67rem; height:.67rem;
    border:1.7px solid; border-radius:50%;
  }
  html[data-visual-theme="classic"] .search-control::after {
    left:1.47rem; top:calc(50% + .26rem); width:.44rem; height:2px;
    background:currentColor; transform:rotate(45deg); border-radius:2px;
  }
  html[data-visual-theme="classic"] .topbar .search-control input { padding-left:2.55rem }
  html[data-visual-theme="classic"] .search-control kbd { background:var(--dk-bg); padding:.08rem .35rem; border-radius:.3rem }
  html[data-visual-theme="classic"] .search-results { border-radius:.8rem; line-height:1.5 }
  html[data-visual-theme="classic"] .search-results small { font-size:.825rem }
  html[data-visual-theme="classic"] .search-results a:is(:hover,:focus-visible) { background:var(--classic-selected) }
  html[data-visual-theme="classic"] .sidebar h2,
  html[data-visual-theme="classic"] .mobile-nav h2,
  html[data-visual-theme="classic"] .toc-title {
    color:var(--dk-text); letter-spacing:-.01em; text-transform:none; font-size:.9rem; font-weight:700;
  }
  html[data-visual-theme="classic"] .sidebar h2 { margin-block:1.5rem .4rem }
  html[data-visual-theme="classic"] .sidebar h2:first-child { margin-top:0 }
  html[data-visual-theme="classic"] .sidebar a {
    color:var(--dk-muted); border:0; border-radius:.45rem; padding-block:.5rem;
  }
  html[data-visual-theme="classic"] .sidebar a:hover { color:var(--dk-text); background:var(--dk-raised) }
  html[data-visual-theme="classic"] :is(.sidebar,.mobile-nav) a.active,
  html[data-visual-theme="classic"] .prose .inline-toc a.is-active {
    background:var(--classic-selected); color:var(--dk-text); font-weight:650;
    box-shadow:inset 3px 0 var(--dk-interactive);
  }
  html[data-visual-theme="classic"] .toc { padding-left:0; font-size:.85rem; line-height:1.5 }
  html[data-visual-theme="classic"] .toc-title { padding-left:.9rem }
  html[data-visual-theme="classic"] .toc a { margin-left:-1px; padding-block:.38rem }
  html[data-visual-theme="classic"] .toc .toc-level-2 { padding-left:.85rem }
  html[data-visual-theme="classic"] .toc a.is-active { border-color:var(--dk-interactive) }

  html[data-visual-theme="classic"] .hero { border:var(--classic-hairline); box-shadow:var(--classic-lift) }
  html[data-visual-theme="classic"] .hero::after { content:none }
  html[data-visual-theme="classic"] .hero h1 { line-height:1.1; letter-spacing:-.04em; margin-bottom:.75rem }
  html[data-visual-theme="classic"] .hero .hero-copy>p { font-size:1.125rem; line-height:1.6; margin-block:.75rem }
  html[data-visual-theme="classic"] .hero-actions a { min-height:2.75rem; font-weight:600 }
  html[data-visual-theme="classic"] .hero-primary:hover { box-shadow:var(--classic-lift); text-decoration:underline }
  html[data-visual-theme="classic"] .capability-strip li { box-shadow:none; transform:none }
  html[data-visual-theme="classic"] .prose h2 { letter-spacing:-.025em; line-height:1.25 }
  html[data-visual-theme="classic"] .prose h3 { letter-spacing:-.015em }
  html[data-visual-theme="classic"] .prose :is(p,li,dd)>a {
    font-weight:550; text-decoration-thickness:1px; text-underline-offset:.2em;
  }
  html[data-visual-theme="classic"] .prose :is(p,li,dd)>a:hover { text-decoration-thickness:2px }
  html[data-visual-theme="classic"] .prose :not(pre)>code { font-weight:500; border-radius:.35rem }
  html[data-visual-theme="classic"] .prose pre {
    border:var(--classic-hairline); border-radius:.75rem; box-shadow:none; padding-top:.75rem;
  }
  html[data-visual-theme="classic"] .code-bar {
    border-bottom:1px solid color-mix(in srgb,var(--dk-code-text) 13%,transparent);
    padding-bottom:.65rem; margin-bottom:1rem;
  }
  html[data-visual-theme="classic"] .code-lang { font-size:.83rem; letter-spacing:0 }
  html[data-visual-theme="classic"] .code-bar .copy-code {
    border:var(--classic-hairline); border-radius:.4rem; padding-inline:.7rem;
    font:600 .8rem var(--dk-font-ui); opacity:1; cursor:pointer; background:var(--dk-raised); color:var(--dk-text);
  }
  html[data-visual-theme="classic"] .copy-code:hover { border-color:var(--dk-interactive); color:var(--dk-interactive) }
  html[data-visual-theme="classic"] .table-scroll { border-radius:.7rem }
  html[data-visual-theme="classic"] .prose th { font-size:.9rem; font-weight:650; letter-spacing:0 }
  html[data-visual-theme="classic"] .prose tbody tr:hover { background:var(--dk-surface) }
  html[data-visual-theme="classic"] .admonition {
    border:1px solid color-mix(in srgb,var(--admonition-accent) 28%,var(--dk-border));
    border-radius:.7rem; background:color-mix(in srgb,var(--admonition-accent) 5%,var(--dk-bg));
    max-width:none; align-items:baseline;
  }
  html[data-visual-theme="classic"] .admonition>strong { text-transform:none; font-size:.9rem; letter-spacing:0 }
  html[data-visual-theme="classic"] .admonition>strong::before {
    content:"i"; display:inline-grid; place-items:center; width:1.25em; height:1.25em;
    border:1.5px solid; background:none; font:700 .8rem var(--dk-font-ui); vertical-align:.04em;
  }
  html[data-visual-theme="classic"] .admonition:is(.warning,.important)>strong::before { content:"!" }
  html[data-visual-theme="classic"] .admonition.tip>strong::before { content:"\2713" }
  html[data-visual-theme="classic"] .site-footer { font-size:.8rem; padding-block:1.5rem; background:var(--dk-surface) }
  @media (max-width:768px) {
    html[data-visual-theme="classic"] .mobile-nav { padding-bottom:0 }
    html[data-visual-theme="classic"] .mobile-nav[open] { padding-bottom:1rem }
    html[data-visual-theme="classic"] .mobile-nav a { padding-inline:.75rem; min-height:2.75rem; border-radius:.4rem }
    html[data-visual-theme="classic"] .hero:not(.hero-art),
    html[data-visual-theme="classic"] .hero.hero-art .hero-copy { padding:1.25rem }
    html[data-visual-theme="classic"] .hero h1 { font-size:clamp(1.85rem,7vw,2.4rem) }
    html[data-visual-theme="classic"] .hero .hero-copy>p { font-size:1rem }
    html[data-visual-theme="classic"] .hero-actions { margin-top:1.25rem }
    html[data-visual-theme="classic"] .hero-actions a { padding-inline:.85rem; font-size:.875rem }
  }
}
/* Pre-color-mix fallback: solid surfaces where mixing is unsupported; decoration simply drops. */
@supports not (color:color-mix(in srgb,red 50%,blue)){
  ::selection{background:#bcd}
  .sidebar a.active{background:var(--dk-surface)}
  .prose .inline-toc a.is-active{background:var(--dk-surface)}
  .search-results mark{background:#fef08a}
  .prose tbody tr:nth-child(even){background:var(--dk-surface)}
  .prose tbody tr:hover{background:var(--dk-surface)}
  .hero{border-color:var(--dk-border)}
  .prose pre{border-color:var(--dk-border)}
}
/* Print: navigation chrome off, article and footer in ink. */
@media print{
  .skip-link,.reading-progress,.site-header,.sidebar,.mobile-nav,.toc,.inline-toc,.page-navigation,.hero-actions,.search-results,.copy-code{display:none}
  :root{color-scheme:light;--dk-text:#000!important;--dk-muted:#333!important;--dk-code-text:#000!important;--dk-code-bg:#fff!important;--dk-bg:#fff!important;--dk-raised:#fff!important;--dk-surface:#fff!important}
  .prose :is(h1,h2,h3,h4,h5,h6){break-after:avoid;line-height:1.2}
  .prose :is(p,li){orphans:3;widows:3;color:#000}
  .prose :is(figure,.figure-open,tr,.admonition){break-inside:avoid}
  .prose img{max-height:80vh;object-fit:contain}
  .prose :is(pre,pre code,code){white-space:pre-wrap;overflow-wrap:anywhere;color:#000!important;background:none!important}
  .prose pre code{min-width:0}
  .prose :is(pre,.table-scroll){overflow:visible;max-height:none}
  .prose table{table-layout:fixed;min-width:0}
  .prose th,.prose td{padding:.45rem .6rem;border-color:#888}
  .prose thead{display:table-header-group}
  .prose .code-bar{position:static;margin-bottom:.4rem;break-after:avoid}
  .prose .code-lang{color:#333;opacity:1}
  .prose .flow svg path{stroke:#222}
  .prose .flow svg polygon{fill:#222}
  .prose .flow svg rect{stroke:#555}
  .prose :is(h2,h3){margin-top:1.5rem}
  .prose :is(th,td){overflow-wrap:anywhere;white-space:normal}
  .site-footer,.site-footer a{color:#000}
  .hero::before,.hero::after{display:none}
  .hero{border-color:#999;background:none}
  html[data-visual-theme="glassmorphic"] .hero h1{background:none!important;color:#000!important;-webkit-text-fill-color:#000!important}
  body{background:#fff;color:#000;font-size:12pt;line-height:1.5}
  html[data-visual-theme="glassmorphic"] body{background:#fff}
  html[data-visual-theme="paper"] .prose{padding:0;border:0;background:none;box-shadow:none}
  html[data-visual-theme="glassmorphic"] :is(.hero,.capability-strip li){background:none;box-shadow:none}
  .prose p,.prose li{hyphens:none}
  .shell{display:block;max-width:none;padding:0}
  .prose,.prose p,.prose li,.prose dl,.prose blockquote,.admonition{max-width:none}
  .prose a{color:inherit;text-decoration:underline}
  .prose pre,.table-scroll,.admonition,.banner{border-color:#999;box-shadow:none}
  .copy-code{display:none}
  .nav-group summary::after{display:none}
  .nav-group:not([open]) .nav-group-links{display:block}
}
'''

SITE_JS = r'''
(()=>{
  function viewImage(source){
    const viewer=document.createElement('dialog');
    viewer.className='image-viewer';
    viewer.setAttribute('aria-label','Image viewer');
    viewer.innerHTML=`<nav aria-label="Image controls">
      <button aria-label="Zoom out">−</button><output>100%</output>
      <button aria-label="Zoom in">+</button><button>Fit</button><button>Close</button>
      </nav><figure><div class="canvas" tabindex="0"><img alt="" draggable="false"></div>
      <figcaption></figcaption></figure>`;
    const canvas=viewer.querySelector('.canvas');
    const vector=source instanceof SVGSVGElement;
    const image=vector?source.cloneNode(true):viewer.querySelector('img');
    const [minus,plus,fit,close]=viewer.querySelectorAll('button');
    if(vector)canvas.replaceChildren(image);
    else image.src=source.src;
    viewer.querySelector('figcaption').textContent=source.alt||source.getAttribute('aria-label');
    let scale=1;
    function zoom(value){
      scale=Math.min(5,Math.max(1,value));
      const box=source.viewBox?.baseVal;
      const ratio=box?box.width/box.height:source.naturalWidth/source.naturalHeight || 1;
      image.style.width=Math.min(canvas.clientWidth,canvas.clientHeight*ratio)*scale+'px';
      viewer.querySelector('output').textContent=scale*100+'%';
      minus.disabled=scale===1;
      plus.disabled=scale===5;
    }
    minus.onclick=()=>zoom(scale-.5);
    plus.onclick=()=>zoom(scale+.5);
    fit.onclick=()=>zoom(1);
    close.onclick=()=>viewer.close();
    viewer.onkeydown=event=>{
      event.stopPropagation();
      if(event.ctrlKey||event.metaKey||event.altKey)return;
      const key=event.key;
      if(key==='+'||key==='=')plus.click();
      else if(key==='-')minus.click();
      else if(key==='0')fit.click();
      else if(key.startsWith('Arrow')){
        event.preventDefault();
        canvas.scrollBy(({ArrowLeft:-64,ArrowRight:64})[key]||0,({ArrowUp:-64,ArrowDown:64})[key]||0);
      }
    };
    canvas.onpointerdown=event=>{
      if(event.pointerType==='mouse' && event.button===0)canvas.setPointerCapture(event.pointerId);
    };
    canvas.onpointermove=event=>{
      if(event.pointerType==='mouse' && canvas.hasPointerCapture(event.pointerId))
        canvas.scrollBy(-event.movementX,-event.movementY);
    };
    const resize=()=>zoom(scale);
    window.addEventListener('resize',resize);
    viewer.onclose=()=>{
      window.removeEventListener('resize',resize);
      viewer.remove();
      source.parentElement.focus({preventScroll:true});
    };
    document.body.append(viewer);
    viewer.showModal();
    zoom(1);
    close.focus();
  }
  if(window.HTMLDialogElement){
    for(const image of document.querySelectorAll('.prose p > img:only-child,.prose .flow > svg')){
      const label=image.alt||image.getAttribute('aria-label');
      if(!label?.trim() || (image.alt && image.parentElement.textContent.trim()) || image.closest('a'))continue;
      const button=document.createElement('button');
      button.className='figure-open';
      button.setAttribute('aria-label','Enlarge image: '+label);
      button.onclick=()=>viewImage(image);
      image.replaceWith(button);
      button.append(image);
    }
  }
  const root=document.documentElement,key='docsprout-theme',legacyKey='dockit-fp-theme',select=document.querySelector('#theme-select');
  function readStored(primary,legacy){try{const value=localStorage.getItem(primary);if(value!==null)return value;const previous=localStorage.getItem(legacy);if(previous!==null){localStorage.setItem(primary,previous);localStorage.removeItem(legacy);return previous}}catch(_){}return null}
  function setTheme(value){if(value==='system')delete root.dataset.theme;else root.dataset.theme=value;try{localStorage.setItem(key,value)}catch(_){}}
  try{const value=readStored(key,legacyKey);if(['light','dark','system'].includes(value)){select.value=value;setTheme(value)}}catch(_){}
  select?.addEventListener('change',()=>setTheme(select.value));
  const visual=document.querySelector('#visual-theme'),visualKey='docsprout-visual-theme',legacyVisualKey='dockit-fp-visual-theme';
  function setVisualTheme(value){root.dataset.visualTheme=value;try{localStorage.setItem(visualKey,value)}catch(_){}}
  try{const value=visual?readStored(visualKey,legacyVisualKey):null;if(['classic','paper','e-ink','glassmorphic'].includes(value)){visual.value=value;setVisualTheme(value)}else if(visual){visual.value=root.dataset.visualTheme||'classic'}}catch(_){ }
  visual?.addEventListener('change',()=>setVisualTheme(visual.value));
  const version=document.querySelector('#version-select');
  function readingAnchor(){
    const headings=[...document.querySelectorAll('main :is(h2,h3,h4,h5,h6)[id]')];
    const top=document.querySelector('.site-header')?.getBoundingClientRect().bottom||0;
    const target=document.querySelector('main :target');
    // A fragment is authoritative even while the browser is scrolling to it.
    if(target && headings.includes(target))return target.id;
    return scrollY>0 ? headings.filter(h=>h.getBoundingClientRect().top<=top+40).at(-1)?.id : '';
  }
  version?.addEventListener('change',()=>{
    const home=new URL(version.value,location.href);
    const anchor=readingAnchor();
    const script=document.createElement('script');
    version.disabled=true;
    script.src=new URL('assets/routes.js',home).href;
    function finish(destination){
      version.disabled=false;
      script.remove();
      location.assign(destination);
    }
    script.onerror=()=>finish(home);
    script.onload=()=>{
      const route=version.dataset.route;
      const ids=script.routes?.[route];
      if(!Array.isArray(ids)){
        home.searchParams.set('missing','page');
        return finish(home);
      }
      const destination=new URL(route.split('/').map(encodeURIComponent).join('/'),home);
      if(anchor && ids.includes(anchor))destination.hash=anchor;
      else if(anchor)destination.searchParams.set('missing','section');
      finish(destination);
    };
    document.head.append(script);
  });
  const missing=new URLSearchParams(location.search).get('missing');
  if(version && (missing==='page'||missing==='section')){
    const notice=document.createElement('p');
    notice.setAttribute('role','status');
    notice.className='admonition';
    notice.textContent=missing==='page'
      ? 'That page is unavailable in this version. Search this site or choose another version.'
      : 'That section is unavailable in this version. Here is the start of the page.';
    document.querySelector('main').prepend(notice);
  }
  window.addEventListener('pageshow',()=>{if(version)version.selectedIndex=[...version.options].findIndex(o=>o.defaultSelected)});
  const displayToggle=document.querySelector('.display-toggle'),displayHeader=document.querySelector('.site-header');
  function setDisplayOpen(open){displayHeader?.classList.toggle('is-display-open',open);displayToggle?.setAttribute('aria-expanded',String(open))}
  displayToggle?.addEventListener('click',()=>setDisplayOpen(displayToggle.getAttribute('aria-expanded')!=='true'));
  const displayOpen=()=>displayToggle?.getAttribute('aria-expanded')==='true',inDisplay=target=>target.closest?.('.header-controls,.display-toggle');
  document.addEventListener('pointerdown',event=>{if(displayOpen()&&!inDisplay(event.target))setDisplayOpen(false)});
  // Escape in search belongs to the results list.
  document.addEventListener('keydown',event=>{if(event.key!=='Escape'||!displayOpen()||event.target.closest?.('.search-control'))return;const inside=inDisplay(event.target);setDisplayOpen(false);if(inside)displayToggle.focus()});

  const input=document.querySelector('#search'),results=document.querySelector('#search-results');
  const searchIndexUrl=new URL(input?.dataset.searchIndex||'search-index.json',document.baseURI);
  let entries=[];
  let searchState='loading';
  function closeSearch(){if(!results)return;results.hidden=true;input?.setAttribute('aria-expanded','false')}
  function searchMessage(message){
    const paragraph=document.createElement('p');
    paragraph.className='search-empty';paragraph.textContent=message;
    results.replaceChildren(paragraph);
  }
  function appendHighlight(element,text,query){
    const haystack=text.toLowerCase();let offset=0,index=haystack.indexOf(query,offset);
    while(index!==-1){element.append(text.slice(offset,index));const mark=document.createElement('mark');mark.textContent=text.slice(index,index+query.length);element.append(mark);offset=index+query.length;index=haystack.indexOf(query,offset)}
    element.append(text.slice(offset));
  }
  function appendHighlights(element,text,terms){
    const lower=text.toLowerCase(),unique=[...new Set(terms.filter(Boolean))].sort((a,b)=>b.length-a.length);
    let offset=0;
    while(offset<text.length){
      let best=-1,bestTerm='';
      for(const term of unique){const idx=lower.indexOf(term,offset);if(idx!==-1&&(best===-1||idx<best||(idx===best&&term.length>bestTerm.length))){best=idx;bestTerm=term}}
      if(best===-1){element.append(text.slice(offset));break}
      if(best>offset)element.append(text.slice(offset,best));
      const mark=document.createElement('mark');mark.textContent=text.slice(best,best+bestTerm.length);element.append(mark);
      offset=best+bestTerm.length;
    }
  }
  function excerpt(text,query){const index=text.toLowerCase().indexOf(query);if(index<0)return text.slice(0,90);const start=Math.max(0,index-36),end=Math.min(text.length,index+query.length+54);return `${start?'…':''}${text.slice(start,end)}${end<text.length?'…':''}`}
  function rank(entry,terms){
    const title=entry.title.toLowerCase(),section=entry.section.toLowerCase(),text=entry.text.toLowerCase();
    if(!terms.every(term=>(title+' '+section+' '+text).includes(term)))return Number.POSITIVE_INFINITY;
    return terms.reduce((score,term)=>score+(title===term?0:title.startsWith(term)?1:title.includes(term)?2:section.startsWith(term)?3:section.includes(term)?4:text.indexOf(term)/Math.max(text.length,1)+5),0);
  }
  // Keep one result per page, preferring a precise destination when possible.
  function bestMatch(page,terms){
    const phrase=terms.join(' ');
    function score(entry){
      const title=entry.title.toLowerCase();
      if(title===phrase)return 0;
      if(title.startsWith(phrase))return 1;
      if(title.includes(phrase))return 2;
      if(entry.text.toLowerCase().includes(phrase))return 3;
      return 4+rank(entry,terms);
    }
    let best={entry:page,score:score(page)};
    for(const part of page.sections||[]){
      const entry={...part,section:page.section+' › '+page.title,url:page.url+'#'+part.anchor};
      const value=score(entry);
      if(value<best.score || (value===best.score && value===3 && !best.entry.anchor)){
        best={entry,score:value};
      }
    }
    return best;
  }
  function showSearch(){
    const query=input.value.trim().toLowerCase();
    if(!query){closeSearch();return}
    results.hidden=false;input.setAttribute('aria-expanded','true');
    if(searchState!=='ready'){
      searchMessage(searchState==='loading'?'Loading search…':'Search is unavailable. Reload to try again, or browse the navigation.');
      return;
    }
    const terms=query.split(/\s+/),matches=entries.map(entry=>bestMatch(entry,terms)).filter(match=>Number.isFinite(match.score)).sort((left,right)=>left.score-right.score||left.entry.title.localeCompare(right.entry.title)).slice(0,8);
    if(!matches.length)searchMessage(`No pages match “${input.value.trim()}”. Try a shorter search or browse the navigation.`);
    else{
      const count=document.createElement('p');count.className='search-count';count.textContent=`${matches.length} result${matches.length===1?'':'s'}`;
      results.replaceChildren(count,...matches.map(({entry})=>{
        const link=document.createElement('a');link.href=new URL(entry.url,searchIndexUrl).href;
        const title=document.createElement('strong');appendHighlights(title,entry.title,terms);
        const summary=document.createElement('small');summary.textContent=entry.section;
        const body=entry.text.toLowerCase();
        const match=body.includes(query)?query:terms.find(term=>body.includes(term));
        const excerptText=excerpt(entry.text,match||query);const span=document.createElement('span');appendHighlights(span,excerptText,terms);span.style.display='block';summary.append(span);
        link.append(title,summary);return link;
      }));
    }
  }
  if(input&&results){
    // Local pages cannot reliably fetch JSON. Load the sibling data script
    // only for file URLs, keeping the normal HTTP request and error handling.
    async function readIndex(){
      if(searchIndexUrl.protocol==='file:'){
        return new Promise((resolve,reject)=>{
          const script=document.createElement('script');
          script.src=new URL('assets/search-data.js',searchIndexUrl).href;
          script.onload=()=>{resolve(script.searchData);script.remove()};
          script.onerror=()=>{reject(new Error('Missing offline search data'));script.remove()};
          document.head.append(script);
        });
      }
      const response=await fetch(searchIndexUrl);
      if(!response.ok)throw new Error('Search index request failed');
      return response.json();
    }
    async function loadSearch(){
      try{
        const value=await readIndex(),index=Array.isArray(value)?value:value?.entries;
        if(!Array.isArray(index)||!index.every(entry=>entry&&['title','section','text','url'].every(field=>typeof entry[field]==='string'))){
          throw new Error('Invalid search index');
        }
        for(const entry of index){
          if(entry.sections!==undefined && (!Array.isArray(entry.sections) ||
            !entry.sections.every(part=>part && ['title','anchor','text'].every(key=>typeof part[key]==='string')))){
            throw new Error('Invalid search sections');
          }
        }
        entries=index;searchState='ready';
      }catch(_){searchState='error'}
      // Loading must not reopen results dismissed with Escape or a click away.
      if(!results.hidden)showSearch();
    }
    loadSearch();
    input.addEventListener('input',showSearch);
    input.addEventListener('focus',showSearch);
    input.addEventListener('keydown',event=>{
      if(event.isComposing)return;
      if(event.key==='Escape'){event.preventDefault();closeSearch();return}
      if(event.key==='ArrowDown'&&results.hidden)showSearch();
      if(results.hidden)return;
      const links=[...results.querySelectorAll('a')];const current=links.indexOf(document.activeElement);
      if(event.key==='ArrowDown'&&links.length){event.preventDefault();links[Math.min(current+1,links.length-1)].focus()}
      if(event.key==='ArrowUp'&&links.length){event.preventDefault();if(current>0)links[current-1].focus();else input.focus()}
      if(event.key==='End'&&links.length){event.preventDefault();links[links.length-1].focus()}
      if(event.key==='Enter'&&links.length){event.preventDefault();links[0].click()}
    });
    results.addEventListener('keydown',event=>{
      const links=[...results.querySelectorAll('a')],current=links.indexOf(document.activeElement);
      if(event.key==='ArrowDown'&&current>=0&&current+1<links.length){
        event.preventDefault();links[current+1].focus();
      }
      if(event.key==='ArrowUp'&&current>=0){
        event.preventDefault();
        if(current)links[current-1].focus();else input.focus();
      }
      if(event.key==='Home'&&links.length){event.preventDefault();links[0].focus()}
      if(event.key==='End'&&links.length){event.preventDefault();links[links.length-1].focus()}
      if(event.key==='Escape'){
        event.preventDefault();input.focus();closeSearch();
      }
    });
    document.addEventListener('pointerdown',event=>{if(!results.contains(event.target)&&event.target!==input)closeSearch()});
  }
  document.addEventListener('keydown',event=>{
    if(event.key==='/'&&document.activeElement!==input){event.preventDefault();input?.focus()}
    if(event.key==='Escape')closeSearch();
  });

  document.querySelectorAll('.prose pre').forEach(block=>{
    const code=block.querySelector('code');
    if(!code)return;
    const bar=document.createElement('div');bar.className='code-bar';
    const language=document.createElement('span');language.className='code-lang';
    const match=/language-([\w+-]+)/.exec(block.className||'');
    language.textContent=block.dataset.file || (match?match[1]:'text');
    const button=document.createElement('button');button.type='button';button.className='copy-code';
    const setCopyLabel=label=>{button.textContent=label;button.setAttribute('aria-label',label)};
    setCopyLabel('Copy code');
    button.addEventListener('click',async()=>{
      if(!navigator.clipboard?.writeText){setCopyLabel('Copy unavailable');return}
      try{await navigator.clipboard.writeText(code.textContent||'');setCopyLabel('Copied');window.setTimeout(()=>{setCopyLabel('Copy code')},1600)}catch(_){setCopyLabel('Copy unavailable')}
    });
    bar.append(language,button);block.prepend(bar);
  });

  // Avoid extra tab stops when the example already fits its frame.
  if(window.ResizeObserver){
    const scrolling=new ResizeObserver(entries=>{
      for(const {target} of entries){
        const frame=target.closest('pre,.table-scroll');
        if(frame.scrollWidth>frame.clientWidth){
          frame.tabIndex=0;
          frame.setAttribute('role','region');
          frame.setAttribute('aria-label',frame.matches('pre')?'Scrollable code':'Scrollable table');
        }else{
          for(const attribute of ['tabindex','role','aria-label'])frame.removeAttribute(attribute);
        }
      }
    });
    document.querySelectorAll('.prose pre,.prose .table-scroll').forEach(frame=>{
      scrolling.observe(frame);
      const content=frame.querySelector('code,table');
      if(content)scrolling.observe(content);
    });
  }

  const progress=document.querySelector('.reading-progress span'),header=document.querySelector('.site-header'),article=document.querySelector('main.prose');
  const pageNavigation=article?.querySelector('.page-navigation');
  let progressFrame;
  function updateProgress(){
    progressFrame=undefined;
    // Collapsing the brand row changes scrollY on browsers with anchoring.
    // Reopen closer to the top so the height change cannot toggle it back.
    const threshold=header.classList.contains('is-compact')?32:120;
    header.classList.toggle('is-compact',window.scrollY>threshold);
    const top=header.getBoundingClientRect().bottom,bounds=article.getBoundingClientRect();
    const bottom=pageNavigation?.getBoundingClientRect().top??bounds.bottom;
    const range=bottom-bounds.top-(window.innerHeight-top);
    const amount=range>0?Math.min(1,Math.max(0,(top-bounds.top)/range)):1;
    progress.style.transform=`scaleX(${amount})`;
  }
  function scheduleProgress(){
    if(progressFrame===undefined)progressFrame=requestAnimationFrame(updateProgress);
  }
  if(progress&&header&&article){
    window.addEventListener('scroll',scheduleProgress,{passive:true});
    window.addEventListener('resize',scheduleProgress);
    window.addEventListener('load',scheduleProgress,{once:true});
  }

  const tocLinks=[...document.querySelectorAll('.toc a[href^="#"],.inline-toc a[href^="#"]')];
  if(tocLinks.length&&'IntersectionObserver'in globalThis){
    const headingIds=new Set(tocLinks.map(link=>link.getAttribute('href').slice(1)));
    function activate(id){
      // Track location without changing the reader's disclosure choice.
      tocLinks.forEach(link=>{
        const current=link.getAttribute('href').slice(1)===id;
        link.classList.toggle('is-active',current);
        if(current)link.setAttribute('aria-current','location');
        else link.removeAttribute('aria-current');
      });
    }
    const observer=new IntersectionObserver(entries=>{const visible=entries.find(entry=>entry.isIntersecting);if(visible)activate(visible.target.id)},{rootMargin:'0px 0px -70% 0px'});
    headingIds.forEach(id=>{const heading=document.getElementById(id);if(heading)observer.observe(heading)});
  }
  document.querySelectorAll('main.prose :is(h2,h3)[id]').forEach(heading=>{
    if(heading.querySelector('.heading-anchor'))return;
    const anchor=document.createElement('a');anchor.className='heading-anchor';anchor.href=`#${heading.id}`;
    anchor.setAttribute('aria-label',`Link to ${heading.textContent.trim()}`);anchor.textContent='#';
    heading.append(anchor);
  });
})();
'''

MATH_JS = r'''
(()=>{function render(node,displayMode){if(!globalThis.katex){node.textContent=node.dataset.tex||'';return}try{globalThis.katex.render(node.dataset.tex||'',node,{displayMode,throwOnError:false,strict:'ignore'})}catch(_){node.textContent=node.dataset.tex||''}}document.querySelectorAll('.math-inline').forEach(node=>render(node,false));document.querySelectorAll('.math-display').forEach(node=>render(node,true))})();
'''


def _content_hash(value: str) -> str:
    """Short content hash for cache-busting generated asset URLs.

    Identical content keeps an identical URL (long-lived caches stay valid);
    any style or script change mints a new URL, so browsers and proxies can
    never serve a stale stylesheet or script after a rebuild.
    """
    return sha1(value.encode("utf-8")).hexdigest()[:12]


SITE_CSS_HASH = _content_hash(SITE_CSS)
SITE_JS_HASH = _content_hash(SITE_JS)
MATH_JS_HASH = _content_hash(MATH_JS)
