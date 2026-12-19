# SEO בסיסי

> פנימי ל-Claude. לא להציג לה את המסמך — ליישם.

## 6. SEO בסיסי

### 6.1 בכל עמוד
- `<title>` ייחודי, 50–60 תווים: מה + מי + איפה (`סדנת ציור אינטואיטיבי · סטודיו לדוגמה — כפר סבא`).
- `<meta name="description">` ייחודי, 140–160 תווים, משפט אנושי.
- `<link rel="canonical" href="https://example.co.il/workshops">`.
- h1 אחד שתואם לכוונת החיפוש.
- Open Graph (לשיתוף בוואטסאפ/פייסבוק — קריטי לעסק שמשווק בוואטסאפ):
  ```html
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://example.co.il/">
  <meta property="og:title" content="סטודיו לדוגמה — סדנאות יצירה ועבודה פנימית">
  <meta property="og:description" content="...">
  <meta property="og:image" content="https://example.co.il/img/og.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:locale" content="he_IL">
  <meta property="og:site_name" content="סטודיו לדוגמה">
  <meta name="twitter:card" content="summary_large_image">
  ```
  תמונת OG: 1200×630, JPEG, URL **מוחלט**, בלי טקסט קטן.

### 6.2 JSON-LD
עסק (בדף הבית):
```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "LocalBusiness",
  "name": "סטודיו לדוגמה",
  "description": "סדנאות יצירה ועבודה פנימית בקבוצות קטנות",
  "url": "https://example.co.il/",
  "image": "https://example.co.il/img/og.jpg",
  "telephone": "+972500000000",
  "email": "hello@example.co.il",
  "address": { "@type": "PostalAddress", "addressLocality": "עיר לדוגמה", "addressCountry": "IL" },
  "areaServed": "אזור לדוגמה",
  "sameAs": ["https://www.instagram.com/example", "https://www.facebook.com/example"]
}
</script>
```
סדנה עם מועד (בעמוד הסדנאות — מועמד לתוצאה עשירה בגוגל):
```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Event",
  "name": "סדנת ציור אינטואיטיבי",
  "startDate": "2027-01-15T18:00+02:00",
  "endDate": "2027-01-15T21:00+02:00",
  "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
  "eventStatus": "https://schema.org/EventScheduled",
  "location": { "@type": "Place", "name": "סטודיו לדוגמה",
    "address": { "@type": "PostalAddress", "addressLocality": "עיר לדוגמה", "addressCountry": "IL" } },
  "organizer": { "@type": "Organization", "name": "סטודיו לדוגמה", "url": "https://example.co.il/" },
  "offers": { "@type": "Offer", "price": "0", "priceCurrency": "ILS",
    "availability": "https://schema.org/InStock", "url": "https://example.co.il/workshops#painting" },
  "image": "https://example.co.il/img/workshop-painting.jpg",
  "description": "..."
}
</script>
```
- סדנה **בלי** מועד קבוע → `Service` עם `provider: LocalBusiness`, לא `Event`.
- לעדכן/להסיר Event שעבר — אירועים ישנים פוגעים באמינות.
- מחירים ב-schema רק אם הם גם בטקסט הגלוי ומדויקים.
- FAQ: `FAQPage` מותר אבל גוגל כבר כמעט לא מציג אותו לאתרים רגילים — לא חובה.
- אימות: Rich Results Test של גוגל + validator.schema.org.

### 6.3 robots.txt + sitemap.xml
```
User-agent: *
Allow: /

Sitemap: https://example.co.il/sitemap.xml
```
```xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://example.co.il/</loc><lastmod>2027-01-01</lastmod></url>
  <url><loc>https://example.co.il/workshops</loc><lastmod>2027-01-01</lastmod></url>
  <url><loc>https://example.co.il/contact</loc><lastmod>2027-01-01</lastmod></url>
</urlset>
```
- URLs ב-sitemap ו-canonical חייבים להתאים לפורמט שהאתר מגיש בפועל (עם/בלי `.html`, עם/בלי `/` בסוף, `www` או לא) — להחליט פעם אחת ב-`vercel.json`.
- עמודי אדמין/טיוטה: `Disallow` + `<meta name="robots" content="noindex">`.
- דומיין preview של Vercel (`*.vercel.app`) לא צריך להיות מאונדקס כשיש דומיין אמיתי — להגדיר את הדומיין הראשי כ-primary ב-Vercel (מפנה אוטומטית).
- אחרי עלייה: Google Search Console → אימות דומיין → הגשת sitemap. Google Business Profile לעסק מקומי — חשוב יותר מכל SEO באתר.

---
