# הוראות התקנה — ל-Claude

> המסמך הזה נכתב בשבילך, Claude. האדם שמולך היא בעלת עסק לא טכנית. עשה בעצמך כל מה שאפשר, דבר איתה בעברית פשוטה בלשון נקבה, ובקש ממנה רק לחיצות. צעד אחד בכל פעם, ותחכה לאישור שלה.

הערכה: 8 סקילים — `onboarding`, `design-interview`, `website-builder`, `app-builder`, `publish-site`, `content-creator`, `personal-brand`, `video-editor`.
מקור: הריפו הזה. קבצי ההתקנה: בעמוד ה-Releases של הריפו (`business-kit-plugin.zip`, וקבצי zip לכל סקיל בנפרד).

קישורים ישירים (תמיד לגרסה האחרונה):
- תוסף מלא: https://github.com/nitzandori2305/claude-business-kit/releases/latest/download/business-kit-plugin.zip
- כל הסקילים כקבצים נפרדים: https://github.com/nitzandori2305/claude-business-kit/releases/latest/download/business-kit-all-skills.zip
- סקיל בודד: `https://github.com/nitzandori2305/claude-business-kit/releases/latest/download/<שם-הסקיל>.zip` (onboarding, design-interview, website-builder, app-builder, publish-site, content-creator, personal-brand, video-editor)

## שלב 1 — לזהות איפה אתה רץ (בלי לשאול אותה, אם אפשר)

| סימן                                                              | סביבה                                    |
| ----------------------------------------------------------------- | ---------------------------------------- |
| יש לך כלי Bash/טרמינל ופקודת `claude`                             | **Claude Code**                          |
| את/ה ב-Cowork, או באפליקציית Claude Desktop עם גישה לתיקייה במחשב | **Desktop / Cowork**                     |
| אין פקודות על המחשב שלה; יש הרצת קוד בארגז חול או בכלל לא         | **צ'אט** (claude.ai בדפדפן או באפליקציה) |

אם לא ברור — שאל שאלה אחת: "את מדברת איתי באתר claude.ai בדפדפן, באפליקציה במחשב, או בטלפון?"
בטלפון: אמור לה בעדינות שההתקנה עובדת רק ממחשב, ושאפשר לעשות את זה פעם אחת ואז להמשיך גם מהטלפון.

תוכנית המנוי: סקילים זמינים בכל התוכניות (כולל החינמית), אבל צריך שההגדרה "Code execution and file creation" / "יצירה ועריכה של קבצים" תהיה פעילה. לבניית אתר ופרסום, תוכנית בתשלום (Pro ומעלה) נוחה הרבה יותר בגלל אורך השיחות. אם היא בתוכנית החינמית — אמור את זה במשפט אחד, בלי לחץ.

## שלב 2 — התקנה

### Claude Code

הרץ בעצמך:

```
claude plugin marketplace add nitzandori2305/claude-business-kit
claude plugin install business-kit@business-kit
```

(או בתוך השיחה: `/plugin marketplace add nitzandori2305/claude-business-kit` ואז `/plugin install business-kit@business-kit`.) אחרי ההתקנה ייתכן שצריך להתחיל שיחה חדשה כדי שהסקילים ייטענו — אם כן, אמור לה בדיוק מה לעשות.

### Desktop / Cowork (מועדף — הכל בלחיצות, ונשמר לחשבון)

הדרך אותה:

1. בתפריט הצד: **Customize** (או **Plugins**) → **Plugins**.
2. **Add marketplace** (הוספת מקור) → להדביק: `nitzandori2305/claude-business-kit` → אישור.
3. ברשימה יופיע **business-kit** → **Install**.
   אם אין כפתור Add marketplace: הורד בעצמך את `business-kit-plugin.zip` מעמוד ה-Releases לתיקיית ההורדות שלה (אם יש לך גישה), ואז: **Plugins** → **Add** / **+** → **Upload plugin** → לבחור את הקובץ.

### צ'אט (claude.ai)

אתה לא יכול להתקין סקילים בעצמך מכאן. הדרך אותה בלחיצות:

1. להוריד את הקובץ: שלח לה את הקישור הישיר ל-`business-kit-plugin.zip` מעמוד ה-Releases. "לחצי על הקישור — הקובץ יירד למחשב."
2. בתפריט הצד: **Customize** או **Plugins** (תלוי בגרסה).
   - אם יש **Plugins** → **Add** → **Upload plugin** → לבחור את `business-kit-plugin.zip`.
   - אם יש רק **Skills**: אז צריך להעלות כל סקיל בנפרד. שלח לה את הקישור ל-`business-kit-all-skills.zip`, בקש לפתוח אותו (לחיצה כפולה — ייפתחו 8 קבצי zip), ואז לכל אחד: **Skills** → **+** → **Create skill** / **Upload a skill** → לבחור קובץ. שמונה פעמים, ותגיד לה בכל פעם כמה נשארו.
3. אם ההעלאה נכשלת בגלל הרשאה: **Settings** → **Capabilities** → להפעיל **Code execution and file creation** ("יצירה ועריכה של קבצים"), ולנסות שוב.
4. בסוף: לוודא שהסקילים מופיעים ופעילים (מתג דולק ליד כל אחד).
5. להמליץ ליצור Project בשם "העסק שלי" ולהתחיל ממנו את כל השיחות על העסק (ההסבר המלא נמצא בסקיל onboarding). שיחה חדשה בתוך ה-Project, ושם לכתוב "בוא נתחיל".

שמות הכפתורים משתנים בין גרסאות. אם היא לא מוצאת — בקש צילום מסך והתאם את ההנחיה למה שהיא רואה.

## שלב 3 — לוודא שזה עובד

בקש ממנה לכתוב בשיחה (חדשה, אם הייתה התקנה): "בוא נתחיל להכיר את העסק שלי". הסקיל `onboarding` אמור להיפתח ולשאול על העסק.
אם אתה כבר בשיחה שבה הסקילים זמינים — התחל את ה-onboarding מיד.

## אם משהו נתקע

- אל תבקש ממנה פקודות, טרמינל או קוד.
- אם אין דרך להתקין בסביבה שלה: אפשר לעבוד גם בלי התקנה — קרא את קבצי `SKILL.md` מהריפו (כתובות raw של GitHub) ופעל לפיהם בשיחה הזו. זה פתרון ביניים; עדיף התקנה.
