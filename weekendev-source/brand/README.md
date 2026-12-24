# Brand images

`icon.html` and `og.html` are the templates for the Weekendev icon and the social share image. To regenerate after a change, from the `Client Websites` folder:

```bash
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
BR="file://$PWD/weekendev-source/brand"
"$CH" --headless=new --hide-scrollbars --default-background-color=00000000 --virtual-time-budget=5000 --window-size=512,512 --screenshot=icon-rounded.png "$BR/icon.html?shape=rounded"
"$CH" --headless=new --hide-scrollbars --virtual-time-budget=5000 --window-size=512,512 --screenshot=icon-square.png "$BR/icon.html?shape=square"
"$CH" --headless=new --hide-scrollbars --virtual-time-budget=5000 --window-size=1200,630 --screenshot=og.png "$BR/og.html"
```

Then copy them into `weekendev/assets/img/`:

- `icon-square.png` → `icon-512.png`, and resized to 180×180 → `apple-touch-icon.png`
- `icon-rounded.png` resized to 48×48 → `favicon-48.png` and 192×192 → `favicon-192.png`
- `og.png` saved as JPEG → `og-image.jpg`
