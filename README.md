# Termux Push

Upload files and folders to GitHub from your phone with Termux — no browser, no git commands.
You drop files in a folder, pick a repo, and the script does the rest (create repo, clone, copy, commit, push).

**Developer:** Ahmad Reshad Sidiqi · **Channel:** [t.me/digit_bazar](https://t.me/digit_bazar)

## Install (once)

1. Install [Termux](https://termux.dev) and run:
   ```
   termux-setup-storage
   pkg install python git
   ```
2. On this page tap **Code → Download ZIP**, extract it, and put the folder in your phone's `Download` folder. Rename it to `Termux push`.
3. Create a GitHub token: [github.com/settings/tokens](https://github.com/settings/tokens) → *Generate new token (classic)* → tick **repo** only → copy the `ghp_...` string, open `config.py` and paste it:
   ```python
   GITHUB_TOKEN = "ghp_xxxxxxxx"
   ```

> ⚠️ The `config.py` in this repo has an **empty** token on purpose. Put your token only in your own copy on your phone, and never upload that copy anywhere (not here, not to Telegram). Before re-downloading the ZIP, back up your `config.py`, or it will be overwritten.

## Use

1. Put the files/folders you want to upload in the `Input` folder (created on first run).
2. In Termux:
   ```
   cd ~/storage/shared/Download/"Termux push"
   python3 termux_push.py
   ```
3. Pick a repo from the menu (or create / clone one). Output is short:
   ```
   Repo: my-project
   ✔ Copied 8 item(s)
   ✔ Committed 17 file(s)
   ✔ Pushed to GitHub
   Repo: https://github.com/you/my-project
   ```

Files/folders with the same name in the repo are **replaced**; things not in `Input` are left alone. Empty folders are not tracked by git. `Input` is cleared after a successful push.

## Options (`config.py`)

| Option | Default | Meaning |
|---|---|---|
| `GITHUB_TOKEN` | `""` | Your token. Empty = the script asks for username/token when pushing. |
| `LANGUAGE` | `"en"` | `"fa"` or `"en"`. Termux often renders Persian badly, so `en` is recommended. |
| `VERBOSE` | `False` | `True` shows full git output (useful for debugging). |
| `UPDATE_CHECK` | `True` | Checks for a new version at most every 12 hours. |
| `DEFAULT_REPO` | `""` | Always use this repo and skip the menu. |
| `AUTO_CLEAR_INPUT` | `True` | Clear `Input` after a successful push. |

## Updates

On start (at most once every 12 hours) the script checks this repo for a newer version. If there is one, it asks `Update now? [y/N]`. Only on `y` it replaces `termux_push.py` (the old one is kept as `termux_push.py.bak`). Your `config.py` and `Input` are never touched. Needs internet; silently skipped when offline.

## Troubleshooting

- **`Is a directory` / `No such file`** — run `cd ~/storage/shared/Download/"Termux push"` first, then `python3 termux_push.py`.
- **`Author identity unknown`** — handled automatically (a per-repo identity is set if missing).
- **Push or clone fails** — set `VERBOSE = True` in `config.py` and run again to see the full git output.

---

# فارسی

**Termux Push** آپلود فایل و فولدر به گیت‌هاب را از گوشی (با Termux) ساده می‌کند. فایل‌ها را در پوشه‌ی `Input` می‌ریزید، ریپو را انتخاب می‌کنید و بقیه (ساخت ریپو، clone، کپی، commit، push) خودکار انجام می‌شود.

**توسعه‌دهنده:** Ahmad Reshad Sidiqi — **کانال تلگرام:** [t.me/digit_bazar](https://t.me/digit_bazar)

## نصب (یک بار)

1. Termux را نصب کنید و بزنید: `termux-setup-storage` و `pkg install python git`
2. از همین صفحه **Code → Download ZIP** را بزنید، فایل را extract کنید و پوشه را در `Download` گوشی بگذارید و اسمش را `Termux push` کنید.
3. در [github.com/settings/tokens](https://github.com/settings/tokens) یک توکن classic با تیک **repo** بسازید و در `config.py` جلوی `GITHUB_TOKEN` بین `""` بگذارید.

⚠️ فایل `config.py` داخل این ریپو عمداً توکن **خالی** دارد. توکن را فقط در نسخه‌ی خودتان روی گوشی بگذارید و آن نسخه را جایی آپلود نکنید. قبل از دانلود دوباره‌ی ZIP از `config.py` خودتان نسخه‌ی پشتیبان بگیرید، وگرنه رونویسی می‌شود.

## استفاده

1. فایل‌ها را در پوشه‌ی `Input` بریزید.
2. در Termux:
   ```
   cd ~/storage/shared/Download/"Termux push"
   python3 termux_push.py
   ```
3. ریپو را از منو انتخاب کنید (یا بسازید). در پایان لینک ریپو نشان داده می‌شود.

نکته: فایل یا پوشه‌ی هم‌نام در ریپو **جایگزین** می‌شود. پوشه‌ی خالی در git ثبت نمی‌شود.

## آپدیت

اسکریپت حداکثر هر ۱۲ ساعت یک بار نسخه‌ی جدید را چک می‌کند و فقط با تأیید شما (`y`) جایگزین می‌شود. `config.py` و `Input` تغییر نمی‌کنند.

## مشکل‌ها

- خطای `Is a directory` یا `No such file`: اول `cd` بزنید و بعد اسکریپت را اجرا کنید.
- اگر clone یا push خطا داد: در `config.py` مقدار `VERBOSE = True` بگذارید و دوباره اجرا کنید.
