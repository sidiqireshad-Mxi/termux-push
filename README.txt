====================================================
   Termux Push — راهنما / README
====================================================
     cd ~/storage/shared/Download/"Termux push"
python3 termux_push.py
------------------------------
فارسی
------------------------------

این اسکریپت چیه؟
-----------------
این ابزار (termux_push.py) برای این ساخته شده که آپلود کردن فایل‌ها
و فولدرها به گیت‌هاب از توی گوشی (با Termux) راحت‌تر و سریع‌تر بشه.

تنها کاری که خودت تصمیم می‌گیری: می‌خوای یک ریپوی جدید بسازی یا یک
ریپوی قبلی رو آپدیت کنی. بقیه‌ی کارها (ساختن ریپو در گیت‌هاب،
دانلود/clone کردنش، کپی فایل‌ها، commit، push) رو خود اسکریپت
انجام می‌ده — دیگه نیازی به باز کردن مرورگر یا تایپ دستورهای git
نیست.

ساختار فولدر:
-----------------
    Termux push/
        termux_push.py   <- خود اسکریپت
        config.py         <- فایل تنظیمات (توکن) — یک بار پر کن
        Input/             <- هرچی می‌خوای آپلود بشه رو اینجا بریز
        README.txt         <- همین فایل

نکته: خود ریپوهای گیت دیگه داخل این فولدر نگه داشته نمی‌شن (به دلیل
مشکل امنیت فایل روی حافظه‌ی مشترک گوشی — توضیح کامل در بخش ۱.۶)؛
توی حافظه‌ی داخلی Termux ذخیره می‌شن، ولی خودت هیچ‌وقت لازم نیست
مستقیم بهشون دسترسی داشته باشی چون همه‌چیز از طریق همین اسکریپت
مدیریت می‌شه.


بخش ۱: راه‌اندازی اولیه (یک بار)
-----------------
۱. کل فولدر "Termux push" رو بذار داخل Download گوشیت.
۲. مطمئن شو که Termux و دسترسی storage
   (دستور termux-setup-storage) رو تنظیم کردی و git نصبه.


بخش ۱.۵: زبان اسکریپت و مشکل نمایش فارسی توی Termux
-----------------
این اسکریپت هم فارسی رو پشتیبانی می‌کنه، هم انگلیسی.

⚠️ نکته مهم: بعضی وقت‌ها Termux متن فارسی رو درست نمایش نمی‌ده
(حروف به‌هم‌چسبیده یا برعکس دیده می‌شن). این یک محدودیت خود
ترمینال Termux هست (اکثر ترمینال‌ها این مشکل رو با متن فارسی/عربی
دارن) و ربطی به این اسکریپت نداره؛ متأسفانه راه‌حل قطعی‌ای نداره.

اگه فارسی درست نمایش داده نمی‌شه، بهتره زبان رو روی انگلیسی بذاری:
توی config.py مقدار زیر رو تنظیم کن:
    LANGUAGE = "en"

اگه می‌خوای فارسی بمونه (یا از طریق یک اپ/ترمینال دیگه که فارسی رو
درست نشون می‌ده وصل می‌شی)، بذار:
    LANGUAGE = "fa"

اگه LANGUAGE رو خالی بذاری، هر بار که اسکریپت رو اجرا کنی، اول ازت
می‌پرسه (با زدن 1 برای فارسی یا 2 برای انگلیسی).


بخش ۱.۶: چرا ریپوها دیگه توی Download ذخیره نمی‌شن؟
-----------------
نسخه‌های قبلی این ابزار خود ریپوهای گیت رو داخل همین فولدر (توی
Download) نگه می‌داشتن. مشکل این بود که گیت به فایل‌های داخلی‌ش
(داخل .git) خیلی حساسه، و حافظه‌ی مشترک گوشی (storage/shared، یعنی
همون‌جایی که Download هست) گاهی موقع نوشتن این فایل‌ها دچار خرابی
می‌شه — نتیجه‌ش خطاهایی مثل "object file ... is empty" است.

برای همین، از این نسخه به بعد، خود ریپوها توی حافظه‌ی داخلی خود
Termux ذخیره می‌شن (جایی که گیت مشکلی باهاش نداره)، و فقط فولدر
Input و config.py همچنان توی Download می‌مونن — یعنی تنها جایی که
خودت باهاش کار داری (ریختن فایل برای آپلود) دست‌نخورده می‌مونه.

نیازی نیست نگران "پس ریپوها کجان" باشی؛ همه‌چیز از طریق همین منوی
اسکریپت مدیریت می‌شه و خودت هیچ‌وقت لازم نیست مستقیم بری سراغشون.


بخش ۲: ساختن توکن گیت‌هاب (یک بار)
-----------------
گیت‌هاب دیگه پسورد معمولی رو قبول نمی‌کنه؛ به‌جاش یک "Personal
Access Token" لازم داری — یک رشته‌ی طولانی شبیه ghp_xxxxxxxxxxxx.
این توکن هم برای push کردن لازمه، هم برای ساختن ریپوی جدید (چون
اسکریپت از طریق همین توکن با گیت‌هاب صحبت می‌کنه).

ساختنش:
  ۱. برو به github.com/settings/tokens
  ۲. Generate new token → Generate new token (classic)
  ۳. یک اسم بذار (مثلاً termux)
  ۴. فقط تیک "repo" رو بزن
  ۵. Generate token بزن و رشته‌ی ghp_... رو کپی کن
     (همون لحظه کپی کن، چون بعداً دیگه نشونش نمی‌ده)

حالا فایل config.py رو باز کن و همین رشته رو بین "" جلوی
GITHUB_TOKEN بذار. همین یک خط کافیه؛ بقیه‌ی موارد config.py
اختیاری‌ان (توضیحشون داخل خود فایل نوشته شده).

⚠️ نکات امنیتی مهم درباره‌ی config.py:
  - این فایل کلید دسترسی به حساب گیت‌هابته. هرکسی بهش دسترسی پیدا
    کنه می‌تونه به‌جای تو ریپو بسازه یا push کنه.
  - این فایل رو برای کسی نفرست، جایی آپلود نکن، و توی هیچ ریپویی
    commit نکن.
  - config.py کنار اسکریپت (بیرون از خود ریپوها) قرار داره، پس
    خودش هیچ‌وقت به گیت‌هاب push نمی‌شه — ولی مراقب باش خودت کپی‌ش
    رو جای دیگه (تلگرام، ایمیل و ...) نفرستی.
  - اگه گوشی مشترک با بقیه‌ست یا نگران امنیتی، config.py رو خالی
    بذار. اسکریپت در این حالت هر بار موقع push، Username/Token رو
    از خود گیت می‌پرسه (مثل روش دستی قبلی)، و برای ساختن ریپوی
    جدید هم توکن رو فقط همون یک لحظه ازت می‌پرسه (ذخیره نمی‌شه).


بخش ۳: استفاده‌ی روزمره
-----------------
۱. هر فایل یا فولدری که می‌خوای به گیت‌هاب اضافه/آپدیت بشه رو
   بریز داخل فولدر Input.
۲. Termux رو باز کن و برو داخل فولدر:
       cd ~/storage/shared/Download/"Termux push"
۳. اجرا کن:
       python3 termux_push.py
۴. یک منو می‌بینی که هم ریپوهایی که قبلاً از همین اسکریپت استفاده
   کردی رو نشون می‌ده، هم (اگه توکن داشته باشی) هر ریپوی دیگه‌ای که
   توی حساب گیت‌هابت هست ولی هنوز روی این گوشی clone نشده:

       ریپوها:
         1. bas

       (ریپوهای دیگه‌ای که توی حساب گیت‌هابت هست ولی هنوز روی این
        گوشی نیست:)
         2. Conf
         3. smart-currency-exchange
         4. + sync کردن همه‌ی ریپوها با گیت‌هاب (بدون آپلود چیزی)
         5. + ساختن ریپوی جدید در گیت‌هاب (هنوز وجود نداره)
         6. + کلون کردن ریپویی که قبلاً توی گیت‌هاب ساختم (فقط اسمشو بگو)
         7. + معرفی یک ریپوی محلی که قبلاً clone کردم (با دادن مسیر)

   - اگه ریپوت قبلاً یک بار از همین اسکریپت استفاده شده، شماره‌ش رو
     بزن (مثلاً 1) — تمام.
   - اگه ریپو توی گیت‌هابت هست ولی هنوز روی این گوشی clone نشده
     (مثل مثال بالا، "Conf")، فقط شماره‌شو بزن — نه اسمشو تایپ کنی،
     نه چیز دیگه‌ای؛ اسکریپت خودش clone می‌کنه.
   - گزینه‌ی "sync کردن همه‌ی ریپوها" چیزی آپلود نمی‌کنه؛ فقط همه‌ی
     ریپوهایی که روی این گوشی داری رو با آخرین نسخه‌ی گیت‌هاب
     هماهنگ می‌کنه (pull می‌کنه). مفیده برای وقتی که مثلاً یه فایل
     رو مستقیم توی خود سایت گیت‌هاب یا از یه گوشی دیگه عوض کردی و
     می‌خوای نسخه‌ی این گوشی هم عقب نمونه.
   - اگه ریپو اصلاً هنوز توی گیت‌هاب وجود نداره، گزینه‌ی "ساختن
     ریپوی جدید" رو بزن، فقط یک اسم بده (و Private/Public رو
     انتخاب کن) — خود اسکریپت می‌سازتش، clone می‌کنه، و از این به
     بعد توی لیست می‌مونه.
   - گزینه‌ی "کلون کردن... فقط اسمشو بگو" برای وقتیه که به هر دلیلی
     (مثلاً تعداد ریپوهات خیلی زیاده یا توکن نداری) لیست خودکار
     نشون داده نشده و می‌خوای دستی اسم دقیق ریپو رو تایپ کنی.
   - اگه یک ریپو داری که قبلاً خودت دستی با git clone گرفتی و
     می‌خوای مسیرش رو مستقیم بدی، گزینه‌ی "معرفی یک ریپوی محلی" رو
     بزن — از این به بعد دیگه لازم نیست دوباره بدی، توی لیست
     می‌مونه.

۵. اگه توی config.py مقدار DEFAULT_REPO رو پر کرده باشی، این منو
   اصلاً نشون داده نمی‌شه و مستقیم همون ریپو استفاده می‌شه — مناسب
   وقتی همیشه فقط یک ریپوی مشخص رو آپدیت می‌کنی. اگه می‌خوای گزینه‌ی
   "sync کردن همه" رو ببینی، باید موقتاً DEFAULT_REPO رو خالی کنی.

نکته: قبلاً اینجا نوشته بودیم که چون Input و ریپوها هر دو توی
حافظه‌ی مشترک هستن، گیت خطای "dubious ownership" می‌ده. الان که
ریپوها به حافظه‌ی داخلی Termux منتقل شدن (بخش ۱.۶ رو بخون)، این
مشکل هم عملاً از بین رفته؛ ولی اگه به هر دلیلی بازم پیش اومد، ابزار
خودش خودکار حلش می‌کنه، پس لازم نیست نگرانش باشی.


بخش ۴: استفاده توسط بقیه اعضای خانواده
-----------------
این ابزار مخصوص یک نفر نیست. هرکسی می‌تونه:
  - همین فولدر "Termux push" رو کپی کنه روی گوشی خودش،
  - config.py خودش رو با توکن خودش پر کنه (یا خالی بذاره و حالت
    تعاملی استفاده کنه)،
  - و کاملاً مستقل از بقیه کار کنه؛ ریپوهایی که هرکس می‌سازه یا
    معرفی می‌کنه، فقط روی گوشی خودش ذخیره می‌شه.

⚠️ قبل از فرستادن این فولدر به کسی، حتماً GITHUB_TOKEN داخل
config.py رو خالی کن؛ هرکس باید توکن خودش رو جدا بذاره.


------------------------------
English
------------------------------

What is this script?
-----------------
This tool (termux_push.py) makes it faster and easier to upload
files and folders to GitHub from your phone using Termux.

The only decision you make yourself: whether you want to create a
new repo or update an existing one. Everything else — creating the
repo on GitHub, cloning it, copying files, committing, pushing — is
handled automatically by the script. No browser or manual git
commands needed.

Folder structure:
-----------------
    Termux push/
        termux_push.py   <- the script itself
        config.py         <- settings file (token) — fill in once
        Input/             <- put anything you want to upload here
        README.txt         <- this file

Note: the actual git repos are no longer kept inside this folder
(due to a file-safety issue on shared phone storage — full
explanation in Part 1.6); they live in Termux's internal storage
instead, but you never need to access them directly since
everything is managed through this script's menu.


Part 1: One-time setup
-----------------
1. Put the whole "Termux push" folder inside your phone's Download
   folder.
2. Make sure Termux storage access (termux-setup-storage) is set up
   and git is installed.


Part 1.5: Script language and the Persian text issue in Termux
-----------------
This script supports both Persian and English.

⚠️ Important: Termux sometimes fails to render Persian text
correctly (letters appear disconnected or in the wrong order).
This is a limitation of the Termux terminal itself (most terminals
struggle with Persian/Arabic script) and has nothing to do with
this script — unfortunately there's no perfect fix for it.

If Persian isn't displaying correctly, it's best to switch to
English in config.py:
    LANGUAGE = "en"

If you want to keep Persian (e.g. you're connecting through another
app/terminal that renders it correctly), set:
    LANGUAGE = "fa"

If you leave LANGUAGE empty, the script will ask you each time it
runs (press 1 for Persian or 2 for English).


Part 1.6: Why repos are no longer stored in Download
-----------------
Earlier versions of this tool kept the actual git repos inside this
same folder (in Download). The problem: git is very sensitive to its
internal files (inside .git), and shared phone storage
(storage/shared, i.e. where Download lives) sometimes corrupts these
files while writing — resulting in errors like "object file ... is
empty".

So from this version on, the repos themselves are stored in Termux's
internal storage (where git has no such issues), while the Input
folder and config.py still stay in Download — the only place you
actually interact with (dropping files to upload) stays unchanged.

You don't need to worry about "where did my repos go" — everything
is managed through this script's menu, and you never need to reach
them directly.


Part 2: Creating a GitHub token (one time)
-----------------
GitHub no longer accepts your regular password; instead you need a
"Personal Access Token" — a long string like ghp_xxxxxxxxxxxx. This
token is used both for pushing and for creating new repos (since
the script talks to GitHub through it).

Creating one:
  1. Go to github.com/settings/tokens
  2. Generate new token → Generate new token (classic)
  3. Give it a name (e.g. termux)
  4. Check only the "repo" box
  5. Click Generate token and copy the ghp_... string
     (copy it immediately — GitHub won't show it again later)

Now open config.py and paste that string between the quotes next to
GITHUB_TOKEN. That one line is enough; everything else in config.py
is optional (explained inside the file itself).

⚠️ Important security notes about config.py:
  - This file is the key to your GitHub account. Anyone who gets it
    can create repos or push on your behalf.
  - Never send this file to anyone, upload it anywhere, or commit
    it into any repo.
  - config.py lives next to the script (outside any actual repo), so
    it never gets pushed to GitHub by accident — but be careful not
    to share a copy of it yourself (Telegram, email, etc).
  - If the phone is shared or you're security-conscious, leave
    config.py empty. In that case the script will ask git itself for
    Username/Token each time you push (like the old manual way), and
    for creating a new repo it will ask for the token just once per
    run (not stored).


Part 3: Everyday use
-----------------
1. Drop any files/folders you want to upload/update on GitHub into
   the Input folder.
2. Open Termux and go into the folder:
       cd ~/storage/shared/Download/"Termux push"
3. Run:
       python3 termux_push.py
4. You'll see a menu that shows both repos you've already used through
   this script, and (if you have a token set) any other repo in your
   GitHub account that hasn't been cloned to this phone yet:

       Repos:
         1. bas

       (Other repos in your GitHub account, not yet on this phone:)
         2. Conf
         3. smart-currency-exchange
         4. + Sync all repos with GitHub (no upload, just pull latest)
         5. + Create a new repo on GitHub (doesn't exist yet)
         6. + Clone a repo I already created on GitHub (just give its name)
         7. + Link a local repo I already cloned (give its path)

   - If your repo has been used through this script before, just pick
     its number (e.g. 1) — done.
   - If the repo is on GitHub but hasn't been cloned to this phone yet
     (like "Conf" above), just pick its number — no need to type the
     name; the script clones it automatically.
   - "Sync all repos" doesn't upload anything; it just pulls the
     latest version from GitHub into every repo you have on this
     phone. Useful if you edited a file directly on GitHub's website,
     or from another phone, and want this phone's copies to catch up.
   - If the repo doesn't exist on GitHub yet, pick "Create a new
     repo", give it a name (and choose Private/Public) — the script
     creates it, clones it, and remembers it for next time.
   - "Clone a repo... just give its name" is there for cases where the
     automatic list isn't shown (e.g. too many repos, or no token) and
     you want to type the exact name manually.
   - If you have a repo you already cloned manually before and want to
     point to its path directly, pick "Link a local repo" — it'll be
     remembered after that.

5. If you fill in DEFAULT_REPO in config.py, this menu won't show up
   at all — the script goes straight to that repo. Good if you
   always update the same one. To see the "Sync all" option, you'd
   need to temporarily clear DEFAULT_REPO.

Note: this used to affect both Input and the repos folder when they
were both on shared storage ("dubious ownership" errors). Now that
repos live in Termux's internal storage (see Part 1.6), this is
largely a non-issue — but if it ever comes up, the tool handles it
automatically, so you don't need to worry about it.


Part 4: Sharing this with family members
-----------------
This tool isn't tied to one person. Anyone can:
  - Copy this same "Termux push" folder onto their own phone,
  - Fill in their own config.py with their own token (or leave it
    empty and use interactive mode),
  - And use it completely independently; repos they create or link
    are only remembered on their own phone.

⚠️ Before sending this folder to someone, make sure to clear
GITHUB_TOKEN in config.py — everyone should use their own token.
