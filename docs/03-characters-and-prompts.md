# ویکو — شخصیت‌ها و پرامپت‌های ثابت

هدف این سند: **همه‌ی قسمت‌ها از همین شخصیت‌ها و همین سبک استفاده کنند و هیچ قسمتی ظاهر متفاوتی نداشته باشد.**

## ۱. قواعد یکدستی (برای تمام فصل)

1. برای هر شخصیت یک **تصویر مرجع اصلی** (character sheet) ساخته می‌شود و در ریپو، پوشه‌ی `assets/characters/`، ذخیره می‌شود. از آن به بعد، هر نما با همان تصویر مرجع ساخته می‌شود، نه فقط با متن.
2. **پرامپت سبک** (بخش ۲) عیناً در ابتدای تمام پرامپت‌ها می‌آید و هیچ‌وقت تغییر نمی‌کند.
3. **پرامپت هر شخصیت** (بخش ۳) عیناً کپی می‌شود. رنگ‌ها، نسبت بدن و لوازم ثابت‌اند.
4. در هر نما فقط عمل و صحنه تغییر می‌کند، نه طراحی.
5. هر شخصیت جدید قبل از استفاده یک character sheet و یک پرامپت ثابت می‌گیرد و به همین سند اضافه می‌شود.
6. اگر خروجی یک نما با تصویر مرجع نخواند، آن نما دوباره ساخته می‌شود، نه اینکه طراحی عوض شود.
7. هر نما از دید «همان ویکو» بررسی می‌شود: قد، شنل، کلاه و شمشیر چوبی.

## ۲. پرامپت سبک پایه (ثابت)

```
flat 2D cut-out animation style, hand-made paper-cutout look, bold saturated flat colors, simple geometric shapes, naive thin stick-like limbs, minimal shading, slightly uneven hand-cut edges, textured paper and cloth backgrounds, warm limited palette per scene, children's animated storybook feel, no photorealism, no 3D, no gradients, no glossy effects
```

**پرامپت منفی (ثابت):**
```
3D render, photorealistic, anime, glossy, soft gradients, detailed shading, complex background clutter, text, watermark, logo, extra fingers, inconsistent outfit
```

## ۳. شخصیت‌های اصلی

### ویکو
**توضیح:** جوان ۱۹ ساله، خیلی قدبلند و لاغر، دست‌وپای باریک و خطی، شنل بلند پرچین نارنجی-زعفرانی با آستر سبزآبی، کلاه لبه‌پهن بزرگ سرمه‌ای که معمولاً کمی روی چشمش می‌افتد، شلوار قهوه‌ای تیره، چکمه‌ی کاراملی، شمشیر چوبی با رگه‌های روشن چوب. صورت ساده: دو چشم نقطه‌ای بزرگ، بینی کوچک، دهان خطی. حالت‌های اصلی: ذوق، ترس، غرور، شرمندگی.

**پرامپت:**
```
Viko: a very tall, very thin young adventurer, about 19, extremely long thin stick-like arms and legs, small head, long saffron-orange pleated cape with teal lining, oversized wide-brimmed indigo hat that slightly covers his eyes, dark brown trousers, caramel boots, a simple wooden toy sword with visible light wood grain, simple face with two big dot eyes, tiny nose and a thin line mouth, expressive posture, full body, front view, neutral pose on plain background
```

### زاگو
**توضیح:** رقیب ثابت. کوتاه‌تر و پهن‌تر از ویکو، کلاه سیاه نوک‌دار لبه‌پهن، شنل زغالی با آستر سرخابی، چکمه‌ی مشکی، لبخند کج، چشم‌های کشیده. زرنگ و بی‌صبر.

**پرامپت:**
```
Zago: a short, broad-shouldered rival adventurer, about 25, shorter and wider than the hero, black wide-brimmed pointed hat, charcoal cape with magenta lining, black boots, crooked smirk, narrow sly eyes, small mustache line, short thick limbs, simple flat design, full body, front view, neutral pose on plain background
```

## ۴. شخصیت‌های فرعی قسمت ۱

### خانم نانوا
```
The baker woman: a round, short, kind middle-aged woman in a cream apron and rolled sleeves, a bun hairstyle, rosy cheeks, holding a long loaf of bread, simple flat design
```

### سلمانی
```
The barber: a thin, tall middle-aged man with a curly mustache, striped vest, holding scissors and a comb, simple flat design
```

### بچه‌های شهر
```
Town kids: a group of four small children in simple patched clothes with different colored scarves, big round heads, tiny bodies, curious faces, simple flat design
```

## ۵. محیط‌ها

### شهر ساکن (قسمت ۱)
```
A quiet small town, identical beige and faded orange houses, a tall clock tower with a stopped clock, dusty square, long still shadows, desaturated warm palette with a hint of grey, textured paper background
```
وقتی ویکو از دروازه خارج می‌شود، همان پرامپت سبک اجرا می‌شود ولی با پالت رنگی اشباع (سبز تند، آبی روشن، قرمز و زرد).

## ۶. نمای مرجع لازم برای هر شخصیت

برای هر شخصیت اصلی، قبل از تولید قسمت‌ها این تصاویر ساخته و در `assets/characters/<name>/` ذخیره شود:
1. نمای روبه‌رو، ایستاده
2. نمای نیم‌رخ
3. نمای پشت
4. شش حالت چهره: شاد، ترسیده، عصبانی، شرمنده، متعجب، مصمم
5. چند ژست: دویدن، پریدن، افتادن، نشستن، شمشیر در دست

## ۷. طراحی SVG ثابت

شخصیت‌ها به‌صورت وکتور (SVG) در `assets/characters/` ساخته شده‌اند و در تمام قسمت‌ها از همین فایل‌ها استفاده می‌شود:

- `viko.svg`، `viko-raise-sword.svg` و هفت حالت چهره (`viko-face-*.svg`)
- `zago.svg`
- `baker.svg`، `barber.svg`، `town-kids.svg`
- `character-sheet.svg` و `lineup.svg` برای مقایسه‌ی قد و ظاهر

همه با اسکریپت `tools/make_characters.py` ساخته می‌شوند و رنگ‌ها یک‌جا در بالای آن ثابت‌اند. اگر طراحی باید عوض شود، فقط همان اسکریپت عوض می‌شود و همه‌ی فایل‌ها دوباره ساخته می‌شوند.

پرامپت‌های متنی بالا برای وقتی است که بخواهید همین شخصیت‌ها را در ابزار تصویرساز یا ویدئوساز بسازید. در آن صورت، فایل‌های SVG را به‌عنوان تصویر مرجع به ابزار بدهید.
