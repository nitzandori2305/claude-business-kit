# בדיקות לפני סיום, פריסה ולקחים

> פנימי ל-Claude. לא להציג לה את המסמך — ליישם.

## 8. QA לפני "סיימתי"

### 8.1 צ׳קליסט ידני
- [ ] **טלפון 390×844** ו-**דסקטופ 1440×900**, בכל עמוד.
- [ ] בטלפון: h1 + משפט הצעה + **שני כפתורים** נראים בלי גלילה (bottom ≤ 844px).
- [ ] אין גלישה אופקית (בדיקה אחרי גלילה הדרגתית **וגם** אחרי קפיצה לתחתית).
- [ ] קונסול: **אפס שגיאות** (כולל 404 ל-favicon/גופן/תמונה).
- [ ] אין תמונות שבורות; כל הגופנים נטענו (`document.fonts.check('400 16px "שם הגופן"')`).
- [ ] כל אלמנט "מופיע בגלילה" אכן הופיע (אין אלמנט שנשאר ב-opacity נמוך).
- [ ] ניגודיות AA על כל טקסט.
- [ ] ניווט מקלדת עובר על הכל; פוקוס גלוי.
- [ ] reduced-motion: הכל גלוי, שום וידאו לא מתנגן לבד.
- [ ] כל קישורי וואטסאפ/טלפון/מייל נבדקו בלחיצה.
- [ ] כל קישור פנימי עובד (כולל עוגנים) ו-404 עובד על כתובת שגויה.
- [ ] Lighthouse (מובייל): Performance ≥ 90, Accessibility ≥ 95, Best Practices ≥ 95, SEO 100. CLS ≈ 0.
- [ ] שיתוף הקישור בוואטסאפ מציג תמונה, כותרת ותיאור.
- [ ] בדיקה על **האתר הפרוס** (URL חי), לא רק מקומית. מקומית: לשבור קאש (`?nocache=N`).

### 8.2 בדיקות לשחזור בסקריפט קטן (שני חלקים)

**חלק סטטי — קורא קבצים (Python/Node, בלי דפדפן). יוצא בקוד 1 על כל ממצא.**

ברמת אתר:
1. קיים `404.html`.
2. קיימים עמודי פרטיות / נגישות / תקנון (לפי שם קובץ: `privacy*`, `accessibility*`, `terms*`/`takanon*`).
3. תקנון: (`עוסק פטור|עוסק מורשה|ח\.פ|ע\.מ|בע"מ`) **וגם** רצף 8+ ספרות; `ביטול|החזר`; `mailto:|tel:`; אם עמוד אחר מזכיר `משלוח|לרכישה|עגלה|לסל` → `אספקה|משלוח|איסוף|מסירה`.
4. פרטיות: `מחיק|הסר|למחוק|להסיר` **וגם** `צד שלישי|צדדים שלישיים`.
5. נגישות: `5568|WCAG` **וגם** `רכז` + `tel:`/`mailto:`.

ברמת עמוד (על כל `*.html`, אחרי הסרת הערות):
6. יש `<meta name="viewport">`.
7. יש `href` שמכיל `privacy`, `accessibility`, `terms` (קישורי footer).
8. כל `<form>` (חוץ מחיפוש/לוגין): יש `<input type="checkbox" ... required>` ובטווח ~400 תווים אחריו `פרטיות|תנאי|תקנון`.
9. בטופס: כל שדה `required` ששמו לא ב-`name|phone|tel|email|message|consent` → "איסוף עודף".
10. `<script src>`, `<iframe src>`, `<link rel=stylesheet|preload href>` עם מארח חיצוני שלא ב-allowlist → "צד שלישי".
11. מעקב (`googletagmanager|gtag(|google-analytics|fbq(|connect.facebook|hotjar|clarity.ms|document.cookie`) בלי אלמנט עם `id/class` שמכיל `cookie|consent` → "מעקב בלי הסכמה".
12. `<img>` בלי `alt` (alt ריק מותר); אותו alt לא ריק על 3+ תמונות שונות.
13. `<button>` (או `<a class="btn">`) בלי טקסט, `aria-label` או `title`.
14. בלוק `cite|blockquote|figcaption` שמזכיר "גוגל" בלי קישור `maps.google|google.com/maps|maps.app.goo.gl|g.page`.
15. AI-tells ב-CSS (בתגי `<style>` + קבצי css מקומיים מקושרים):
    - `border-radius` שכל ערכיו ≥100px או `50%` על סלקטור שמכיל `btn|cta|button|chip|tag|badge|pill` (פטור: `whatsapp|wa-|float|fab|avatar|logo|dot`).
    - `box-shadow` לא `inset` על סלקטור אינטראקטיבי עם blur (ערך אורך שלישי) ≥ 24px.
    - `backdrop-filter` על סלקטור אינטראקטיבי שאינו `header|nav|footer|overlay|modal`.
    - `@keyframes (sparkle|twinkle|particle|float|glow|shimmer|orb)`.
    - יותר מ-6 `linear/radial-gradient` שאינם scrim (scrim = כל העצירות שקופות או כמעט-שחורות).
    - `mousemove` ב-JS + שינוי `transform/left/top` של אלמנט → אפקט סמן.
16. AI-tells בטקסט הגלוי: אמוג'י בטווח U+1F300–1FAFF / U+1F000–1F0FF או תו עם U+FE0F (לא ★☎✓); קלישאות מהרשימה ב-build-method.md, 2.3.
17. תנועה: `scroll-snap-type` על `html/body`, `snap:` ב-ScrollTrigger; `left/right: -NNNpx` (3+ ספרות) → מלכודת RTL; `height: Nvh` עם N > 250 לצד `position: sticky` → פין ארוך מדי.

**חלק דינמי — Playwright על ה-URL החי (Python/Node).**
לכל עמוד × שני רוחבים (1440×900, 390×844), כל פעם `browser.new_context()` נקי עם `locale="he-IL"`:
1. האזנה ל-`console` (type=error) ול-`pageerror`.
2. `goto(url, wait_until="networkidle")`, לכבות `scrollBehavior`, לגלול בצעדים של 200px עד הסוף וחזרה.
3. `scrollWidth - innerWidth > 0` → כישלון. שוב אחרי קפיצה לתחתית.
4. תמונות שבורות: `[...document.images].filter(i => i.complete && i.naturalWidth === 0)`.
5. reveal תקוע: אלמנטים `.rv/[data-reveal]` עם `opacity < 0.9` אחרי הגלילה וגם אחרי קפיצה.
6. גופנים: `document.fonts.check(...)` לכל גופן שהוצהר.
7. ניגודיות: TreeWalker על צמתי טקסט גלויים; צבע רקע אפקטיבי = טיפוס במעלה ההורים ומיזוג שכבות שקופות (לדלג אם יש `background-image` — למדוד ידנית בצילום); נוסחת luminance של WCAG; סף 4.5 / 3 לטקסט גדול.
8. קפל בטלפון (דף הבית): `getBoundingClientRect().bottom` של h1, משפט ההצעה ושני הכפתורים הראשונים ב-hero ≤ 844.
9. מסכים כהים רצופים: בכל מסך לדגום 3 נקודות (25/50/75% גובה) ב-`elementFromPoint`, לטפס עד רקע לא-שקוף, luminance < 90 = כהה; רוב הנקודות כהות = מסך כהה; רצף > 1–2 → אזהרה.
10. וידאו: יש `poster`, `preload="none"`, אין `autoplay`.
11. צילום מסך מלא (`full_page=True`) לכל עמוד × רוחב — **ולהסתכל עליהם**.
12. ריצה נוספת עם `reduced_motion="reduce"`: אין reveal מוסתר, אין וידאו מתנגן.

> ⚠️ מלכודות מדידה: `localStorage` שורד בין ריצות ומשנה איזה קוד רץ (העדפת נגישות/reduced-motion מסשן קודם) → קונטקסט נקי + `localStorage.clear()`. `addInitScript` מצטבר על אותו page. מספר חשוד — לשאול קודם אם הוא של האתר או של הבודק.

### 8.3 Lighthouse מהטרמינל
```bash
npx lighthouse https://example.co.il --form-factor=mobile --only-categories=performance,accessibility,best-practices,seo --output=html --output-path=./lh.html
```
(או PageSpeed Insights בדפדפן — אותו מנוע, על האתר החי.)

---

## 9. פריסה ל-Vercel (סטטי, דרך GitHub)

### 9.1 מבנה ריפו מומלץ
```
/ (שורש הריפו = שורש האתר)
├── index.html  workshops.html  contact.html
├── privacy.html  accessibility.html  terms.html  404.html
├── robots.txt  sitemap.xml  favicon.svg
├── css/style.css
├── js/main.js  js/contact-form.js
├── fonts/*.woff2
├── img/
└── vercel.json
```
- **אתר סטטי טהור: אין `package.json`, אין build.** ב-Vercel: Framework Preset = "Other", Build Command ריק, Output Directory = `.` (או שם התיקייה אם האתר בתת-תיקייה).
- לא להעלות לריפו: מקורות כבדים (RAW, PSD, וידאו גולמי), `.env`, סיסמאות, צילומי QA. `.gitignore` מתאים.
- תמונות מותאמות **לפני** commit (Vercel Hobby לא מקטין תמונות באתר סטטי).

### 9.2 `vercel.json` בסיסי
```json
{
  "cleanUrls": true,
  "trailingSlash": false,
  "headers": [
    { "source": "/(.*)", "headers": [
      { "key": "X-Content-Type-Options", "value": "nosniff" },
      { "key": "Referrer-Policy", "value": "strict-origin-when-cross-origin" },
      { "key": "Permissions-Policy", "value": "camera=(), microphone=(), geolocation=()" }
    ]},
    { "source": "/(fonts|img)/(.*)", "headers": [
      { "key": "Cache-Control", "value": "public, max-age=31536000, immutable" }
    ]}
  ],
  "redirects": [
    { "source": "/old-page", "destination": "/workshops", "permanent": true }
  ]
}
```
- `cleanUrls: true` → `/workshops` מגיש `workshops.html`; הקישורים הפנימיים, canonical ו-sitemap בפורמט הזה.
- `immutable` רק לקבצים ששמם משתנה כשהתוכן משתנה (או שלא משתנים). לשנות תמונה? שם קובץ חדש.
- **Content-Security-Policy — רק אם מבינים אותו.** CSP חוסם בשקט: סקריפט אנליטיקס צריך את המארח גם ב-`script-src` וגם ב-`connect-src`; טופס חיצוני ב-`form-action`. אחרי הוספת CSP — לבדוק קונסול וטופס באתר החי.
- אתר שעבר מפלטפורמה קודמת (Wix וכו') — redirects 301 מהכתובות הישנות (כולל כתובות בעברית, גם בצורה מקודדת `%D7...`).

### 9.3 זרימה
1. ריפו ב-GitHub (פרטי או ציבורי).
2. Vercel → Add New Project → Import מהריפו → Preset "Other" → Deploy.
3. כל push ל-`main` = פרודקשן; כל branch/PR = preview עם URL משלו — לבדוק שם לפני מיזוג.
4. דומיין: Settings → Domains → הוספה; ב-registrar להגדיר את רשומות ה-DNS ש-Vercel מציג (A/CNAME) או להעביר nameservers. לבחור `www` או בלי ולהגדיר את השני כ-redirect.
5. אחרי עלייה: QA (סעיף 8) על הכתובת החיה.

### 9.4 לקחי פריסה שנשברו בשקט
- **פריסה ב-CLI מתיקייה עם `.git` לפרויקט של צוות נחסמת** ("Git author must have access to team"). פתרון שעבד: להעתיק לתיקייה זמנית נקייה בלי `.git` ולפרוס משם עם `vercel deploy --yes --archive=tgz` (+ `--prod` לפרודקשן). **בזרימת GitHub-integration על חשבון אישי זה לא רלוונטי.**
- בהעלאת CLI של הרבה קבצים בלי `--archive=tgz` — ההעלאה נתקעת (ETIMEDOUT).
- לא לפרוס קבצי עבודה (תיקיות QA, צילומים, `.playwright-mcp`, RAW) — להוסיף ל-`.gitignore` / `.vercelignore`.
- `vercel.json` חייב להיות JSON תקין — שגיאה בו מפילה את הפריסה כולה.
- preview deployments עשויים להיות מוגנים בסיסמה/SSO — לבדיקה אוטומטית לבדוק על הדומיין הציבורי.

---

## 10. כללים שנשברים בשקט — שורה לכל כלל

- **IO לבד להופעת תוכן** → בקפיצה לעוגן התוכן נשאר שקוף לתמיד. סריקת rAF (build-method.md, 2.6).
- **`left:-9999px` ב-RTL** → כל הדף נדחף הצידה; `overflow-x:hidden` לא עוזר. `clip-path: inset(50%)`.
- **כותרת ב-15vw** → גלישה אופקית שב-RTL נראית כפס ריק, לא כסרגל.
- **טווח שעות/טלפון בלי `dir="ltr"`** → מתהפך.
- **CSS כפול (מוטמע + קובץ)** → עדכון באחד = הבהוב בין שני מצבים.
- **Google Fonts בלינק + פרטיות שאומרת "אין צד שלישי"** → המסמך המשפטי שקרי.
- **CSP** → חוסם אנליטיקס/טופס בלי שום הודעה גלויה.
- **צל בצבע `var(--ink)` בפלטה בהירה** → הילה לבנה סביב תמונות; נראה רק בדף החי.
- **localStorage מסשן קודם** → הבדיקה רצה על מסלול קוד אחר (למשל reduced-motion) ומחזירה תוצאה מזויפת.
- **בדיקה על קובץ מקומי מקאשש** (`style.css?v=`) → "התיקון לא עבד" כשהוא כן. לשבור קאש.
- **שער שסורק רק HTML** מפספס CSS חיצוני → לסרוק גם קבצי `.css`/`.js` מקושרים.
- **"נקי" מבדיקה שלא הצליחה למדוד** ≠ עבר.
- **favicon חסר** → שגיאת קונסול שמורידה Best Practices.
- **ביקורות "מגוגל" בלי קישור** → חשיפה משפטית.
- **צ׳קבוקס הסכמה מסומן מראש / לניוזלטר מאוחד עם הסכמה לפרטיות** → לא הסכמה תקפה.
- **אירוע (Event schema) שעבר ולא הוסר** → מידע מטעה בגוגל.
