# ویکو — شخصیت‌ها و پرامپت‌های ثابت

هدف: **همه‌ی قسمت‌ها از همین شخصیت‌ها و همین سبک استفاده کنند.** شخصیت‌ها در این سریال مهم نیستند. داستان مهم است. به همین دلیل طراحی عمداً بسیار ساده است.

## ۱. قواعد قفل‌شده

1. **هیچ‌کس چهره ندارد.** نه انسان، نه حیوان. سر فقط یک بیضی سفید خالی است.
2. **شناسایی با نماد است:** کلاه، رنگ و شکل بدن، و یک وسیله. اگر نمادها را پوشاندید، شخصیت باید همچنان قابل‌شناخت باشد.
3. **احساس با علامت نشان داده می‌شود:** اشک، قطره‌ی عرق، جرقه، علامت تعجب، علامت سؤال، خط‌های لرزش و حرکت، و حالت بدن (خمیدن، پریدن، افتادن). همچنین صدا.
4. بدن‌ها بیضی یا شکل‌های ساده‌اند، دست‌وپا فقط خط نازک‌اند.
5. خط قهوه‌ای تیره، نازک و کمی لرزان. رنگ تخت و کمی بیرون از خط، بدون سایه و گرادیان.
6. برای هر شخصیت یک تصویر مرجع در `assets/characters/` هست و تمام نماها از همان ساخته می‌شوند.
7. هر شخصیت جدید قبل از استفاده یک نماد یا ترکیب نماد، یک رنگ و یک ساز موسیقی می‌گیرد و به این سند اضافه می‌شود.

## ۲. پرامپت سبک پایه (ثابت)

```
minimalist 2D line-and-color animation, thin wobbly dark-brown ink outlines, faceless characters with blank white oval heads, simple ellipse bodies, thin stick limbs, big flat saturated color fields, flat color fill slightly offset from the outline, very little detail, occasional newspaper or dotted pattern backgrounds, no faces, no eyes, no mouth, no shading, no gradients, no 3D, no photorealism
```

**پرامپت منفی (ثابت):**
```
face, eyes, mouth, nose, facial expression, 3D render, photorealistic, anime, glossy, soft gradients, detailed shading, rich textures on characters, complex background clutter, text, watermark, logo, inconsistent outfit
```

## ۳. شخصیت‌ها و نمادها

| شخصیت | نمادها | ساز موسیقی (بخش `04`) |
|---|---|---|
| ویکو | کلاه لبه‌پهن آبی با نوار زرد، بدن بیضی بلند خردلی، شمشیر چوبی | ترومپت |
| زاگو | کلاه سیاه نوک‌دار با نوار سرخابی، بدن مخروطی سرخابی | توبا |
| خانم نانوا | بدن گرد قرمز با پیش‌بند سفید، گره‌ی موی قهوه‌ای، نان | آکاردئون |
| سلمانی | بدن بیضی بلند سبز با راه‌راه سفید، قیچی | کلارینت |
| بچه‌های شهر | بدن بیضی کوچک و رنگی بدون کلاه | سوت و زنگوله |

### ویکو
```
Viko: a faceless adventurer. A tall thin mustard-yellow oval body, thin brown ink lines for arms and legs, a blank white oval head with no face, an oversized wide-brimmed blue hat with a yellow band, a simple pale wooden toy sword, small orange boots. Flat colors slightly offset from the outline, no shading, minimal detail, full body, front view, plain background
```

### زاگو
```
Zago: a faceless rival adventurer. A cone-shaped magenta body, thin brown ink lines for limbs, a blank white oval head with no face, a black wide-brimmed hat with a bent pointed crown and a magenta band, black boots. Shorter and wider than the hero. Flat colors slightly offset from the outline, no shading, minimal detail, full body, front view, plain background
```

### خانم نانوا
```
The baker: a faceless round character. A round brick-red body with a white apron panel, a small brown bun on a blank white oval head, thin brown ink limbs, holding a loaf of bread. Flat colors, minimal detail, no face
```

### سلمانی
```
The barber: a faceless tall thin character. A tall green oval body with white stripes, a blank white oval head with a small curved line above it, thin brown ink limbs, holding scissors. Flat colors, minimal detail, no face
```

### بچه‌های شهر
```
Town kids: four small faceless children, each a small colored oval body (green, blue, purple, red), blank white oval heads, thin brown ink limbs. Flat colors, minimal detail, no face
```

## ۴. علامت‌های احساس

| احساس | علامت |
|---|---|
| هیجان | جرقه‌های کوتاه دور سر و علامت تعجب |
| ترس | قطره‌های عرق آبی و خط‌های لرزش |
| گریه | قطره‌های اشک آبی که از دو طرف سر می‌پرند |
| تعجب | یک علامت تعجب بالای سر |
| غرور | یک جرقه‌ی کوچک کنار سر |
| شرم | دو خط قرمز کنار سر و خمیدن بدن |
| مصمم | خط‌های حرکت پشت سر |
| سؤال | علامت سؤال بالای سر |

در ریپو برای هر احساس یک فایل `viko-mark-<emotion>.svg` وجود دارد.

## ۵. محیط‌ها

### شهر ساکن (قسمت ۱)
```
A quiet small town, flat dull orange and beige background, identical simple houses drawn with a thin brown line, a tall clock tower with a stopped clock, a long flat horizon, minimal detail, no characters with faces
```
وقتی ویکو از دروازه خارج می‌شود، همان سبک ولی با رنگ‌های بسیار اشباع می‌آید: آبی، سبز، قرمز و زرد، با الگوهای ساده‌ی موج، نقطه و راه‌راه.

## ۶. تصاویر مرجع لازم

برای هر شخصیت اصلی در `assets/characters/<name>/`:
1. نمای روبه‌رو و نیم‌رخ
2. نمای پشت
3. هفت تا نه علامت احساس
4. ژست‌ها: دویدن، پریدن، افتادن، نشستن، شمشیر در دست

## ۷. فایل‌ها

در `assets/characters/`:
- `viko.svg`، `viko-raise-sword.svg` و نه نسخه‌ی علامت احساس (`viko-mark-*.svg`)
- `zago.svg`، `baker.svg`، `barber.svg`، `town-kids.svg`
- `character-sheet.svg` و `lineup.svg`

همه با `tools/make_characters.py` ساخته می‌شوند و رنگ‌ها یک‌جا ثابت‌اند. اگر نمادی عوض شود، فقط همان اسکریپت عوض می‌شود.

**نکته:** این طراحی از خط و رنگ کلیپ مرجع الهام گرفته است، ولی شخصیت‌ها طراحی اصیل خودمان‌اند و کپی شخصیت‌های آن اثر نیستند.
