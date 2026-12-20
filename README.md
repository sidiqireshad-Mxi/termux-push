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
3. Create a GitHub token: [github.com/settings/tokens](https://github.com/settings/tokens) → *Generate new token (classic)* → set **Expiration: No expiration** → tick **all** the scope checkboxes → copy the `ghp_...` string, open `config.py` and paste it:
   ```python
   GITHUB_TOKEN = "ghp_xxxxxxxx"
   ```

> ⚠️ The `config.py` in this repo has an **empty** token on purpose. Put your token only in your own copy on your phone. Before re-downloading the ZIP, back up your `config.py`, or it will be overwritten.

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
| `UPDATE_CHECK` | `True` | Checks for a new version on every run. |
| `MENU_GITHUB_LIMIT` | `15` | How many GitHub-only repos the main menu lists (`0` = all). |
| `DEFAULT_REPO` | `""` | Always use this repo and skip the menu. |
| `AUTO_CLEAR_INPUT` | `True` | Clear `Input` after a successful push. |

## Updates

On every start the script checks this repo for a newer version. If there is one, it asks `Update now? [y/N]`. Only on `y` it replaces `termux_push.py` (the old one is kept as `termux_push.py.bak`). Your `config.py` and `Input` are never touched. Needs internet; silently skipped when offline (the check waits at most 3 seconds).

## Manage / delete repos

In the main menu pick **Manage / delete repos on GitHub** (not shown if `DEFAULT_REPO` is set or the token is empty). Your own repos are listed 20 per page, **oldest push first**.

| Input | Action |
|---|---|
| `5 12 20..30` | select / unselect (numbers separated by space, comma or `-`; ranges with `..`) |
| `n` / `p` | next / previous page |
| `s text` | search by name (`s` alone clears) |
| `f old` / `f empty` / `f all` | filter: no push for a year / empty repos / everything |
| `x` / `c` | show / clear the selection |
| `a` / `u` | archive / unarchive the selection (reversible) |
| `d` | **delete** the selection — you must type `DELETE` to confirm |
| `q` | back |

`!` in the list marks repos with stars, forks or a push in the last 30 days; the confirmation screen shows why. Deleting needs the `delete_repo` scope, which is included when you tick all scopes. Deleting is permanent — prefer **archive** when unsure.

## Troubleshooting

- **`Is a directory` / `No such file`** — run `cd ~/storage/shared/Download/"Termux push"` first, then `python3 termux_push.py`.
- **`Author identity unknown`** — handled automatically (a per-repo identity is set if missing).
- **Push or clone fails** — set `VERBOSE = True` in `config.py` and run again to see the full git output.

## License

MIT — see [LICENSE](LICENSE). Free to use, modify and share; provided "as is", without warranty.

---

# فارسی

**Termux Push** آپلود فایل و فولدر به گیت‌هاب را از گوشی (با Termux) ساده می‌کند. فایل‌ها را در پوشه‌ی `Input` می‌ریزید، ریپو را انتخاب می‌کنید و بقیه (ساخت ریپو، clone، کپی، commit، push) خودکار انجام می‌شود.

**توسعه‌دهنده:** Ahmad Reshad Sidiqi — **کانال تلگرام:** [t.me/digit_bazar](https://t.me/digit_bazar)

## نصب (یک بار)

1. Termux را نصب کنید و بزنید: `termux-setup-storage` و `pkg install python git`
2. از همین صفحه **Code → Download ZIP** را بزنید، فایل را extract کنید و پوشه را در `Download` گوشی بگذارید و اسمش را `Termux push` کنید.
3. در [github.com/settings/tokens](https://github.com/settings/tokens) یک توکن classic بسازید (Expiration را روی **No expiration** بگذارید و **همه‌ی** تیک‌ها را بزنید) و در `config.py` جلوی `GITHUB_TOKEN` بین `""` بگذارید.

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

اسکریپت هر بار که اجرا می‌شود نسخه‌ی جدید را چک می‌کند و فقط با تأیید شما (`y`) جایگزین می‌شود. `config.py` و `Input` تغییر نمی‌کنند.

## مدیریت و حذف ریپو

در منوی اصلی گزینه‌ی «Manage / delete repos» را بزنید. ریپوهای خودتان صفحه‌به‌صفحه و با **قدیمی‌ترین push اول** نشان داده می‌شوند. عدد = انتخاب/لغو (مثلاً `5 12 20..30`)، `d` = حذف (باید `DELETE` تایپ کنید)، `a` = آرشیو، `u` = خروج از آرشیو، `s متن` = جستجو، `f old|empty|all` = فیلتر، `q` = بازگشت. حذف دائمی است؛ اگر مطمئن نیستید آرشیو کنید.

## مشکل‌ها

- خطای `Is a directory` یا `No such file`: اول `cd` بزنید و بعد اسکریپت را اجرا کنید.
- اگر clone یا push خطا داد: در `config.py` مقدار `VERBOSE = True` بگذارید و دوباره اجرا کنید.

## مجوز

مجوز MIT — فایل [LICENSE](LICENSE) را ببینید. استفاده، تغییر و پخش آزاد است؛ بدون هیچ ضمانتی ارائه می‌شود.
