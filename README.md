# ערכת פתיחה ל-Claude לעסק קטן

שמונה סקילים בעברית שהופכים את Claude לשותף לעסק: מכירים את העסק, בונים אתר, מעלים אותו לאינטרנט, כותבים תוכן לרשתות, עורכים סרטונים ומחדדים את המותג האישי.
נבנתה לבעלות עסקים של סדנאות, יצירה ועבודה פנימית, ומתאימה לכל עסק שירות קטן.

| סקיל              | מה הוא עושה                                                                           |
| ----------------- | ------------------------------------------------------------------------------------- |
| `onboarding`      | ראיון היכרות קצר, שאלה אחת בכל פעם. שומר "פרופיל מותג" שכל השאר קוראים ממנו.          |
| `design-interview` | ראיון עיצוב לפני בנייה: אווירה, מה מרגישים בכל שלב, הרגע שזוכרים. יוצא בריף עיצוב. |
| `website-builder` | אתר בעברית: סדנאות, וואטסאפ, טופס, נגישות, פרטיות, תקנון, SEO. תצוגה מקדימה ותיקונים. |
| `publish-site`    | העלאה ל-Vercel (דרך GitHub, או ישירות מהצ'אט), כולל כתובת משלך.                       |
| `app-builder` | אפליקציות קטנות: שאלון "איזו סדנה מתאימה לך", טופס הרשמה, כרטיסיות תרגול, שובר מתנה. |
| `video-editor` | עריכת סרטונים: מברר איך היא עורכת היום (CapCut וכו'), ואז מדריך באפליקציה שלה או עורך בעצמו על המחשב — חיתוך שתיקות, כתוביות עבריות, אנכי, סאונד. |
| `content-creator` | פוסטים, קרוסלות, רילס, סטוריז ולוח תוכן שבועי — בקול שלך.                             |
| `personal-brand`  | סיפור, ערכים, קהל, עמודי תוכן, ביו והצגה עצמית.                                       |

## התקנה

הכי פשוט: להדביק ל-Claude את הבקשה "תתקין לי את הערכה מהקישור הזה ותתחיל" יחד עם קישור לריפו. Claude יקרא את [INSTALL-FOR-CLAUDE.md](INSTALL-FOR-CLAUDE.md) וידריך.

ידנית:

- **Claude Code:** `/plugin marketplace add nitzandori2305/claude-business-kit` ואז `/plugin install business-kit@business-kit`
- **Claude Desktop / Cowork:** Plugins → Add marketplace → `nitzandori2305/claude-business-kit` → Install
- **claude.ai:** מעמוד ה-Releases להוריד את `business-kit-plugin.zip` → Plugins → Upload plugin. בגרסאות שיש בהן רק Skills: `business-kit-all-skills.zip` → להעלות כל אחד משמונת הקבצים ב-Skills → Upload a skill. צריך להפעיל Settings → Capabilities → Code execution and file creation.

## לפיתוח

- עורכים ידע משותף רק ב-`shared/`, ואז `scripts/sync_shared.sh`.
- `scripts/build_zips.sh` בונה את `dist/`.
- `python3 -m unittest discover tests`
- מבנה והחלטות: [ARCHITECTURE.md](ARCHITECTURE.md).

הגופנים בתבנית האתר (Frank Ruhl Libre, IBM Plex Sans Hebrew) ברישיון SIL Open Font License.
