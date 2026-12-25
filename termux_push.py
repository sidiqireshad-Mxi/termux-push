#!/usr/bin/env python3
"""
Termux Push Script
-------------------
این اسکریپت برای این ساخته شده که آپلود کردن فایل و فولدر به گیت‌هاب
از توی گوشی (با Termux) راحت‌تر بشه.
(This script makes uploading files/folders to GitHub from Termux easier.)

برای توضیحات کامل، فایل README.txt رو بخون.
For full instructions, read README.txt.
"""

import ast
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SOURCE_DIR = SCRIPT_DIR / "Input"
REPOS_STORE_PATH = Path.home() / ".termux_push_repos.json"

sys.path.insert(0, str(SCRIPT_DIR))
try:
    import config as user_config  # config.py
except ImportError:
    user_config = None

LANG = "en"  # با resolve_language() در ابتدای main() تعیین می‌شه

VERSION = "1.1.3"
UPDATE_URL = "https://raw.githubusercontent.com/sidiqireshad-Mxi/termux-push/main/termux_push.py"
DEV_NAME = "Ahmad Reshad Sidiqi"
CHANNEL_URL = "https://t.me/digit_bazar"


# ---------------- پیام‌های دو زبانه ----------------

MESSAGES = {
    "input_created": {
        "fa": "فولدر Input ساخته شد: {path}",
        "en": "Input folder created: {path}",
    },
    "input_created_hint": {
        "fa": "فایل‌ها/فولدرهایی که می‌خوای آپلود کنی رو بریز اونجا و دوباره اسکریپت رو اجرا کن.",
        "en": "Put whatever you want to upload in there, then run the script again.",
    },
    "input_empty": {
        "fa": "فولدر Input خالیه — چیزی برای آپلود نیست.",
        "en": "The Input folder is empty — nothing to upload.",
    },
    "copied": {
        "fa": "  کپی شد: {name}",
        "en": "  copied: {name}",
    },
    "copy_error": {
        "fa": "  خطا در کپی کردن {name}: {error}",
        "en": "  error copying {name}: {error}",
    },
    "clear_error": {
        "fa": "  نتونستم {name} رو از فولدر Input پاک کنم: {error}",
        "en": "  couldn't remove {name} from the Input folder: {error}",
    },
    "no_remote": {
        "fa": "نتونستم آدرس remote (origin) این ریپو رو پیدا کنم.",
        "en": "Couldn't find this repo's remote (origin) URL.",
    },
    "remote_not_https": {
        "fa": "این remote از نوع https نیست؛ push خودکار با توکن پشتیبانی نمی‌شه.",
        "en": "This remote isn't https; automatic token push isn't supported.",
    },
    "enter_token": {
        "fa": "توکن گیت‌هابت رو وارد کن (برای ساختن ریپو لازمه): ",
        "en": "Enter your GitHub token (needed to create a repo): ",
    },
    "enter_token_find": {
        "fa": "توکن گیت‌هابت رو وارد کن: ",
        "en": "Enter your GitHub token: ",
    },
    "no_token_create": {
        "fa": "بدون توکن نمی‌شه ریپو ساخت. متوقف شد.",
        "en": "Can't create a repo without a token. Stopped.",
    },
    "no_token_find": {
        "fa": "بدون توکن نمی‌شه ریپو رو پیدا کرد. متوقف شد.",
        "en": "Can't look up the repo without a token. Stopped.",
    },
    "enter_new_repo_name": {
        "fa": "اسم ریپوی جدید رو بنویس (بدون فاصله، مثلاً: my-project): ",
        "en": "Enter the new repo's name (no spaces, e.g. my-project): ",
    },
    "name_empty_retry": {
        "fa": "اسم نباید خالی باشه. دوباره بنویس: ",
        "en": "Name can't be empty. Try again: ",
    },
    "private_or_public": {
        "fa": "Private باشه یا Public؟ [P]rivate (پیش‌فرض) / [U]blic: ",
        "en": "Private or Public? [P]rivate (default) / [U]blic: ",
    },
    "creating_repo": {
        "fa": "\nدر حال ساختن ریپو '{name}' روی گیت‌هاب...",
        "en": "\nCreating repo '{name}' on GitHub...",
    },
    "create_repo_error": {
        "fa": "خطا در ساختن ریپو: {result}",
        "en": "Error creating the repo: {result}",
    },
    "cloning_new_repo": {
        "fa": "در حال دانلود (clone) ریپوی تازه‌ساز...",
        "en": "Cloning the newly created repo...",
    },
    "clone_error": {
        "fa": "خطا در clone کردن ریپو.",
        "en": "Error cloning the repo.",
    },
    "new_repo_ready": {
        "fa": "✅ ریپوی جدید ساخته و آماده شد: {dest}",
        "en": "✅ New repo created and ready: {dest}",
    },
    "cant_find_username": {
        "fa": "نتونستم یوزرنیم گیت‌هابت رو با این توکن پیدا کنم.",
        "en": "Couldn't determine your GitHub username with this token.",
    },
    "enter_existing_repo_name": {
        "fa": "اسم ریپویی که توی گیت‌هاب ساختی رو بنویس: ",
        "en": "Enter the name of the repo you already created on GitHub: ",
    },
    "finding_repo": {
        "fa": "\nدر حال پیدا کردن ریپو '{name}'...",
        "en": "\nLooking up repo '{name}'...",
    },
    "generic_error": {
        "fa": "خطا: {result}",
        "en": "Error: {result}",
    },
    "cloning_repo": {
        "fa": "در حال دانلود (clone) ریپو...",
        "en": "Cloning the repo...",
    },
    "enter_nickname": {
        "fa": "اسم دلخواه برای این ریپو رو بذار (اگه خالی بذاری، همون '{name}' استفاده می‌شه): ",
        "en": "Give this repo a nickname (leave empty to just use '{name}'): ",
    },
    "repo_cloned_ready": {
        "fa": "✅ ریپو clone شد و آماده‌ست: {dest}",
        "en": "✅ Repo cloned and ready: {dest}",
    },
    "enter_local_path_prompt": {
        "fa": "\nمسیر پوشه‌ی ریپویی که قبلاً git clone کردی رو وارد کن.",
        "en": "\nEnter the path of a repo folder you've already git-cloned.",
    },
    "example_path": {
        "fa": "مثال: {example}",
        "en": "Example: {example}",
    },
    "enter_repo_path": {
        "fa": "مسیر ریپو: ",
        "en": "Repo path: ",
    },
    "enter_nickname_link": {
        "fa": "یک اسم دلخواه برای این ریپو بذار (مثلاً: bas): ",
        "en": "Give this repo a nickname (e.g. bas): ",
    },
    "invalid_git_path": {
        "fa": "این مسیر معتبر نیست یا یک ریپوی git نیست. دوباره امتحان کن.",
        "en": "That path isn't valid or isn't a git repo. Try again.",
    },
    "repos_menu_title": {
        "fa": "\nریپوها:",
        "en": "\nRepos:",
    },
    "repos_github_section": {
        "fa": "\n(ریپوهای دیگه‌ای که توی حساب گیت‌هابت هست ولی هنوز روی این گوشی نیست:)",
        "en": "\n(Other repos in your GitHub account, not yet on this phone:)",
    },
    "menu_create_new": {
        "fa": "  {n}. + ساختن ریپوی جدید در گیت‌هاب (هنوز وجود نداره)",
        "en": "  {n}. + Create a new repo on GitHub (doesn't exist yet)",
    },
    "menu_clone_by_name": {
        "fa": "  {n}. + کلون کردن ریپویی که قبلاً توی گیت‌هاب ساختم (فقط اسمشو بگو)",
        "en": "  {n}. + Clone a repo I already created on GitHub (just give its name)",
    },
    "menu_link_local": {
        "fa": "  {n}. + معرفی یک ریپوی محلی که قبلاً clone کردم (با دادن مسیر)",
        "en": "  {n}. + Link a local repo I already cloned (give its path)",
    },
    "menu_sync_all": {
        "fa": "  {n}. + sync کردن همه‌ی ریپوها با گیت‌هاب (بدون آپلود چیزی)",
        "en": "  {n}. + Sync all repos with GitHub (no upload, just pull latest)",
    },
    "sync_no_repos": {
        "fa": "هنوز هیچ ریپویی روی این گوشی نیست که بشه sync کرد.",
        "en": "There are no repos on this phone yet to sync.",
    },
    "sync_start": {
        "fa": "\nدر حال sync کردن همه‌ی ریپوها...",
        "en": "\nSyncing all repos...",
    },
    "sync_repo_start": {
        "fa": "\n--- {name} ---",
        "en": "\n--- {name} ---",
    },
    "sync_repo_done": {
        "fa": "✅ {name} به‌روزه.",
        "en": "✅ {name} is up to date.",
    },
    "sync_repo_failed": {
        "fa": "⚠️ {name} sync نشد (بالاتر رو بخون چرا).",
        "en": "⚠️ {name} couldn't be synced (see above for why).",
    },
    "sync_finished": {
        "fa": "\nتمام! ✅",
        "en": "\nAll done! ✅",
    },
    "choose_prompt": {
        "fa": "انتخابت: ",
        "en": "Your choice: ",
    },
    "enter_number": {
        "fa": "یک عدد وارد کن.",
        "en": "Enter a number.",
    },
    "path_no_longer_valid": {
        "fa": "این مسیر دیگه معتبر نیست. یکی دیگه انتخاب کن.",
        "en": "That path is no longer valid. Pick another one.",
    },
    "invalid_number": {
        "fa": "عدد نامعتبره. دوباره امتحان کن.",
        "en": "Invalid number. Try again.",
    },
    "default_repo_invalid": {
        "fa": "مسیر ریپوی پیش‌فرض '{name}' دیگه معتبر نیست؛ می‌ریم سراغ انتخاب دستی.",
        "en": "The default repo path for '{name}' is no longer valid; switching to manual selection.",
    },
    "selected_repo": {
        "fa": "\nریپوی انتخاب‌شده: {name}  ({path})",
        "en": "\nSelected repo: {name}  ({path})",
    },
    "source_folder": {
        "fa": "فولدر منبع: {path}\n",
        "en": "Source folder: {path}\n",
    },
    "enter_commit_msg": {
        "fa": "\nپیام کامیت رو بنویس (اگه خالی بذاری، پیام پیش‌فرض استفاده می‌شه): ",
        "en": "\nEnter a commit message (leave empty for a default one): ",
    },
    "default_commit_msg": {
        "fa": "آپلود {n} مورد با termux_push.py — {time}",
        "en": "Push {n} item(s) via termux_push.py — {time}",
    },
    "git_add_error": {
        "fa": "خطا در git add. متوقف شد.",
        "en": "git add failed. Stopped.",
    },
    "nothing_to_commit": {
        "fa": "\nهیچ تغییر جدیدی برای کامیت وجود نداره.",
        "en": "\nNo new changes to commit.",
    },
    "git_commit_error": {
        "fa": "خطا در git commit. متوقف شد.",
        "en": "git commit failed. Stopped.",
    },
    "push_error": {
        "fa": "\nخطا در push. توکن یا مسیر ریپو رو چک کن.",
        "en": "\nPush failed. Check your token or the repo path.",
    },
    "pull_conflict": {
        "fa": "\nگیت‌هاب تغییراتی داره که با فایل‌های محلی تو تداخل داره (مثلاً یه فایل هم اینجا هم اونجا فرق کرده). نتونستم خودکار حلش کنم؛ باید دستی بررسی کنی.",
        "en": "\nGitHub has changes that conflict with your local files (e.g. the same file was changed both places). Couldn't resolve this automatically; needs manual review.",
    },
    "push_success": {
        "fa": "\n✅ با موفقیت push شد!",
        "en": "\n✅ Pushed successfully!",
    },
    "input_auto_cleared": {
        "fa": "فولدر Input خودکار پاکسازی شد.",
        "en": "Input folder cleared automatically.",
    },
    "clear_input_prompt": {
        "fa": "\nآیا فایل‌های آپلودشده از فولدر Input پاک بشن؟ (y/n): ",
        "en": "\nClear the uploaded files from the Input folder? (y/n): ",
    },
    "input_cleared": {
        "fa": "فولدر Input پاکسازی شد.",
        "en": "Input folder cleared.",
    },
    "all_done": {
        "fa": "\nتمام! ✅",
        "en": "\nAll done! ✅",
    },
    "repo_not_found_404": {
        "fa": "ریپویی با این اسم توی حساب گیت‌هابت پیدا نشد.",
        "en": "No repo with that name was found on your GitHub account.",
    },
    "no_token_warning": {
        "fa": "\n⚠️ توی config.py توکن گیت‌هاب نیست. هر بار موقع push Username/Token می‌پرسه و لیست ریپوها، ساخت و حذف ریپو کار نمی‌کنه. (README ← Install)",
        "en": "\n⚠️ No GitHub token in config.py. You'll be asked for username/token on every push, and the repo list, creating and deleting repos won't work. (README → Install)",
    },
    "selected_repo_short": {
        "fa": "\nریپو: {name}",
        "en": "\nRepo: {name}",
    },
    "step_copied": {
        "fa": "✔ {n} مورد کپی شد",
        "en": "✔ Copied {n} item(s)",
    },
    "step_committed": {
        "fa": "✔ {n} فایل کامیت شد",
        "en": "✔ Committed {n} file(s)",
    },
    "step_pushed": {
        "fa": "✔ روی گیت‌هاب push شد",
        "en": "✔ Pushed to GitHub",
    },
    "repo_link": {
        "fa": "Repo: {url}",
        "en": "Repo: {url}",
    },
    "empty_repo_nothing": {
        "fa": "ریپو خالیه و چیزی برای آپلود توی Input نیست.",
        "en": "The repo is empty and there is nothing in Input to upload.",
    },
    "update_available": {
        "fa": "\n🔔 نسخه‌ی جدید موجوده: v{new} (نسخه‌ی تو: v{cur}).",
        "en": "\n🔔 Update available: v{new} (you have v{cur}).",
    },
    "update_prompt": {
        "fa": "الان آپدیت بشه؟ [y/N]: ",
        "en": "Update now? [y/N]: ",
    },
    "update_done": {
        "fa": "✅ به v{new} آپدیت شد. اسکریپت رو دوباره اجرا کن.",
        "en": "✅ Updated to v{new}. Run the script again.",
    },
    "update_failed": {
        "fa": "⚠️ آپدیت انجام نشد: {error}\nنسخه‌ی فعلی تغییری نکرد.",
        "en": "⚠️ Update failed: {error}\nYour current version was not changed.",
    },
}


MESSAGES.update({
    "menu_manage": {
        "fa": "  {n}. + مدیریت / حذف ریپوهای گیت‌هاب",
        "en": "  {n}. + Manage / delete repos on GitHub",
    },
    "menu_github_more": {
        "fa": "  ... {shown} از {total} ریپو نشون داده شد (بقیه: گزینه‌ی clone با اسم)",
        "en": "  ... showing {shown} of {total} (others: use clone-by-name)",
    },
    "mg_loading": {
        "fa": "\nدر حال گرفتن لیست ریپوها...",
        "en": "\nLoading your repos...",
    },
    "mg_load_failed": {
        "fa": "لیست ریپوها گرفته نشد: {error}",
        "en": "Couldn't load repos: {error}",
    },
    "mg_no_repos": {
        "fa": "ریپویی پیدا نشد.",
        "en": "No repos found.",
    },
    "mg_header": {
        "fa": "\nمدیریت ریپوها — {shown}/{total} | صفحه {page}/{pages} | انتخاب‌شده: {sel}",
        "en": "\nManage repos — {shown}/{total} | page {page}/{pages} | selected: {sel}",
    },
    "mg_help": {
        "fa": "P/U=خصوصی/عمومی  !=ستاره/fork/push اخیر  A=آرشیو\nعدد = انتخاب/لغو (مثلاً 5 12 20..30)\nn/p صفحه | s متن=جستجو | f old|empty|all\nx انتخاب‌ها | c پاک | d حذف | a آرشیو | u خروج از آرشیو | q بازگشت",
        "en": "P/U=private/public  !=stars/forks/recent push  A=archived\nnumbers = select/unselect (e.g. 5 12 20..30)\nn/p page | s <text> search | f old|empty|all\nx selected | c clear | d delete | a archive | u unarchive | q back",
    },
    "mg_hint": {
        "fa": "(? راهنما | n/p صفحه | d حذف | q بازگشت)",
        "en": "(? help | n/p page | d delete | q back)",
    },
    "mg_prompt": {
        "fa": "> ",
        "en": "> ",
    },
    "mg_bad_input": {
        "fa": "ورودی نامعتبر: {bad}",
        "en": "Invalid input: {bad}",
    },
    "mg_nothing_selected": {
        "fa": "هیچ ریپویی انتخاب نشده.",
        "en": "Nothing is selected.",
    },
    "mg_selected_title": {
        "fa": "\nانتخاب‌شده ({n}):",
        "en": "\nSelected ({n}):",
    },
    "mg_confirm_delete": {
        "fa": "\n⚠️ حذف دائمی {n} ریپو. برای تأیید دقیقاً DELETE تایپ کن (غیر از این = لغو): ",
        "en": "\n⚠️ PERMANENTLY delete {n} repo(s). Type DELETE to confirm (anything else cancels): ",
    },
    "mg_confirm_archive": {
        "fa": "\n{n} ریپو آرشیو بشه؟ [y/N]: ",
        "en": "\nArchive {n} repo(s)? [y/N]: ",
    },
    "mg_confirm_unarchive": {
        "fa": "\n{n} ریپو از آرشیو دربیاد؟ [y/N]: ",
        "en": "\nUnarchive {n} repo(s)? [y/N]: ",
    },
    "mg_cancelled": {
        "fa": "لغو شد.",
        "en": "Cancelled.",
    },
    "mg_ok_item": {
        "fa": "  ✔ {name}",
        "en": "  ✔ {name}",
    },
    "mg_fail_item": {
        "fa": "  ✘ {name}: {error}",
        "en": "  ✘ {name}: {error}",
    },
    "mg_gone_item": {
        "fa": "  ✔ {name} (از قبل وجود نداشت)",
        "en": "  ✔ {name} (was already gone)",
    },
    "mg_need_scope": {
        "fa": "⚠️ توکن اجازه‌ی حذف نداره. توی github.com/settings/tokens تیک delete_repo رو بزن (یا توکن جدید با همه‌ی اجازه‌ها بساز).",
        "en": "⚠️ Your token isn't allowed to delete. In github.com/settings/tokens tick delete_repo (or create a new token with all scopes).",
    },
    "mg_done": {
        "fa": "تمام: {ok} موفق، {fail} ناموفق.",
        "en": "Done: {ok} succeeded, {fail} failed.",
    },
    "mg_delete_local_prompt": {
        "fa": "{n} کپی از این ریپوها روی گوشی هست. پوشه‌هاشون هم پاک بشن؟ [y/N]: ",
        "en": "{n} of these repos also exist on this phone. Delete the local folders too? [y/N]: ",
    },
    "mg_local_deleted": {
        "fa": "پوشه‌های محلی پاک شدن.",
        "en": "Local folders deleted.",
    },
})


def t(key, **kwargs):
    text = MESSAGES[key][LANG]
    return text.format(**kwargs) if kwargs else text


def resolve_language():
    """
    تعیین زبان: از config.py می‌خونه (fa/en)؛ اگه تعیین نشده بود،
    همین اول با پرسیدن ۱ یا ۲ از کاربر می‌پرسه.
    """
    global LANG
    configured = ""
    if user_config is not None:
        configured = getattr(user_config, "LANGUAGE", "").strip().lower()

    if configured in ("fa", "en"):
        LANG = configured
        return

    print("زبان رو انتخاب کن / Choose your language:")
    print("  1. فارسی")
    print("  2. English")
    while True:
        choice = input("انتخاب / Choice: ").strip()
        if choice == "1":
            LANG = "fa"
            return
        elif choice == "2":
            LANG = "en"
            return
        print("لطفاً 1 یا 2 رو بزن. / Please enter 1 or 2.")


# ---------------- تنظیمات کمکی ----------------

def get_token_from_config():
    if user_config is None:
        return ""
    return getattr(user_config, "GITHUB_TOKEN", "").strip()


def get_repos_base_dir():
    if user_config is not None:
        custom = getattr(user_config, "REPOS_BASE_DIR", "").strip()
        if custom:
            return Path(custom).expanduser()
    # حافظه‌ی مشترک گوشی (storage/shared، یعنی جایی مثل Download) گاهی
    # باعث خراب شدن فایل‌های داخلی گیت می‌شه؛ برای همین ریپوها رو پیش‌فرض
    # توی حافظه‌ی داخلی خود Termux نگه می‌داریم که برای گیت امنه.
    return Path.home() / "termux_push_repos"


# ---------------- توابع عمومی ----------------

def is_verbose():
    if user_config is None:
        return False
    return bool(getattr(user_config, "VERBOSE", False))


def _mask_text(text, masks):
    for m in masks:
        if m:
            text = text.replace(m, "****")
    return text


def run(cmd, cwd=None, mask=None, env=None, quiet=None, show_fail=True):
    """
    quiet=None  -> طبق VERBOSE در config.py (پیش‌فرض: ساکت).
    حالت ساکت: خروجی git نشون داده نمی‌شه، مگر اینکه دستور شکست بخوره
    (و show_fail=True باشه) که اون‌وقت دستور و خروجی کامل چاپ می‌شه.
    quiet=False برای دستورهایی که ممکنه از کاربر چیزی بپرسن (مثل Username).
    """
    if quiet is None:
        quiet = not is_verbose()
    masks = []
    if mask:
        masks = list(mask) if isinstance(mask, (list, tuple)) else [mask]
    display_cmd = _mask_text(" ".join(cmd), masks)

    if not quiet:
        print(f"\n$ {display_cmd}")
        result = subprocess.run(cmd, cwd=cwd, env=env)
        return result.returncode == 0

    result = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True)
    if result.returncode != 0 and show_fail:
        print(f"\n$ {display_cmd}")
        out = _mask_text((result.stdout or "") + (result.stderr or ""), masks).strip()
        if out:
            print(out)
    return result.returncode == 0


def git_auth(token):
    """
    توکن رو به‌جای قرار دادن داخل آدرس، به‌صورت هدر Authorization به git
    می‌دیم. هدر روی ریدایرکت‌های گیت‌هاب هم فرستاده می‌شه (برعکس
    https://TOKEN@...) و توکن توی .git/config هم ذخیره نمی‌شه.
    برمی‌گردونه: (آرگومان‌های git, لیست رشته‌هایی که باید ماسک بشن)
    """
    if not token:
        return [], []
    b64 = base64.b64encode(f"x-access-token:{token}".encode()).decode()
    return ["-c", f"http.extraHeader=Authorization: Basic {b64}"], [token, b64]


def clean_remote_url(url):
    """حذف هر توکن/یوزرنیمی که قبلاً داخل آدرس https گذاشته شده."""
    return re.sub(r"^(https://)[^@/]*@", r"\1", url)


def ensure_source_dir():
    if not SOURCE_DIR.exists():
        SOURCE_DIR.mkdir(parents=True, exist_ok=True)
        print(t("input_created", path=SOURCE_DIR))
        print(t("input_created_hint"))
        sys.exit(0)


def copy_contents(source: Path, dest: Path):
    items = [p for p in source.iterdir() if p.name != ".gitkeep"]
    if not items:
        print(t("input_empty"))
        return []
    copied = []
    for item in items:
        target = dest / item.name
        try:
            if item.is_dir():
                if target.exists():
                    shutil.rmtree(target)
                shutil.copytree(item, target)
            else:
                shutil.copy2(item, target)
            copied.append(item.name)
            if is_verbose():
                print(t("copied", name=item.name))
        except Exception as e:
            print(t("copy_error", name=item.name, error=e))
    return copied


def clear_source(source: Path, copied_names):
    for name in copied_names:
        target = source / name
        try:
            if target.is_dir():
                shutil.rmtree(target)
            else:
                target.unlink()
        except Exception as e:
            print(t("clear_error", name=name, error=e))


def get_current_branch(repo_path: Path):
    result = subprocess.run(
        ["git", "rev-parse", "--abbrev-ref", "HEAD"],
        cwd=repo_path, capture_output=True, text=True,
    )
    return result.stdout.strip() or "main"


def build_token_url(remote_url: str, token: str):
    match = re.match(r"https://(.*)", remote_url)
    if not match:
        return None
    rest = match.group(1)
    rest = re.sub(r"^[^@]*@", "", rest)
    return f"https://{token}@{rest}"


def sync_before_push(repo_path: Path, token: str, branch: str):
    """
    قبل از push، اگه گیت‌هاب تغییری داشته باشه که محلی نداریمش
    (مثلاً از یک گوشی دیگه یا مستقیم توی سایت push شده)، این تابع
    خودکار اون تغییرات رو می‌گیره و روی commit جدیدمون rebase
    می‌کنه، تا push بدون خطای "fetch first" انجام بشه.
    """
    remote_url_result = subprocess.run(
        ["git", "remote", "get-url", "origin"],
        cwd=repo_path, capture_output=True, text=True,
    )
    remote_url = remote_url_result.stdout.strip()
    if not remote_url:
        return True  # اگه remote نداره، push خودش با خطای روشن fail می‌شه

    if token:
        auth_args, masks = git_auth(token)
        fetched = run(["git", *auth_args, "fetch", clean_remote_url(remote_url), branch],
                      cwd=repo_path, mask=masks, show_fail=False)
    else:
        fetched = run(["git", "fetch", "origin", branch], cwd=repo_path,
                      quiet=False)

    if not fetched:
        return True  # نتونستیم fetch کنیم؛ بذار push خودش تلاش کنه و اگه لازم بود خطا بده

    # در تداخل، نسخه‌ی فایل‌های Input (commit محلی) برنده است.
    # (در rebase، "theirs" یعنی commit محلی که روی GitHub بازپخش می‌شه)
    rebased = run(["git", "rebase", "-X", "theirs", "FETCH_HEAD"],
                  cwd=repo_path, show_fail=False)
    if rebased:
        return True
    run(["git", "rebase", "--abort"], cwd=repo_path, show_fail=False)

    # حالت‌های سخت‌تر (مثلاً فایل روی GitHub حذف شده): merge با اولویت محلی
    merged = run(["git", "merge", "-X", "ours", "--no-edit", "FETCH_HEAD"],
                 cwd=repo_path, show_fail=False)
    if merged:
        return True
    unmerged = subprocess.run(
        ["git", "diff", "--name-only", "--diff-filter=U"],
        cwd=repo_path, capture_output=True, text=True,
    ).stdout.split("\n")
    for path in [x for x in unmerged if x.strip()]:
        if run(["git", "checkout", "--ours", "--", path], cwd=repo_path, show_fail=False):
            run(["git", "add", "--", path], cwd=repo_path, show_fail=False)
        else:
            run(["git", "rm", "-f", "--", path], cwd=repo_path, show_fail=False)
    if run(["git", "commit", "--no-edit"], cwd=repo_path, show_fail=False):
        return True
    run(["git", "merge", "--abort"], cwd=repo_path, show_fail=False)
    print(t("pull_conflict"))
    return False


def push_with_token(repo_path: Path, token: str):
    remote_url_result = subprocess.run(
        ["git", "remote", "get-url", "origin"],
        cwd=repo_path, capture_output=True, text=True,
    )
    remote_url = remote_url_result.stdout.strip()
    if not remote_url:
        print(t("no_remote"))
        return False
    token_url = build_token_url(remote_url, token)
    if not token_url:
        print(t("remote_not_https"))
        return False
    branch = get_current_branch(repo_path)
    if not sync_before_push(repo_path, token, branch):
        return False
    auth_args, masks = git_auth(token)
    return run(["git", *auth_args, "push", clean_remote_url(remote_url), f"{branch}:{branch}"],
               cwd=repo_path, mask=masks)


# ---------------- مدیریت لیست ریپوهای شناخته‌شده ----------------

def get_repos_store():
    if REPOS_STORE_PATH.exists():
        try:
            return json.loads(REPOS_STORE_PATH.read_text())
        except Exception:
            return {}
    return {}


def save_repos_store(store):
    REPOS_STORE_PATH.write_text(json.dumps(store, indent=2, ensure_ascii=False))


def merged_repos():
    store = get_repos_store()
    if user_config is not None:
        for k, v in getattr(user_config, "REPOS", {}).items():
            store.setdefault(k, v)
    return store


# ---------------- ساختن/پیدا کردن ریپو در گیت‌هاب ----------------

def create_github_repo(token, name, private=True):
    url = "https://api.github.com/user/repos"
    data = json.dumps({"name": name, "private": private}).encode()
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Authorization", f"token {token}")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req) as resp:
            body = json.loads(resp.read().decode())
            return True, body.get("clone_url")
    except urllib.error.HTTPError as e:
        try:
            err_body = json.loads(e.read().decode())
            msg = err_body.get("message", str(e))
        except Exception:
            msg = str(e)
        return False, msg
    except Exception as e:
        return False, str(e)


def clone_repo(clone_url, token, dest_parent: Path, name: str):
    dest_parent.mkdir(parents=True, exist_ok=True)
    dest = dest_parent / name
    if dest.exists():
        return dest if (dest / ".git").exists() else None
    auth_args, masks = git_auth(token)
    clean_url = clean_remote_url(clone_url)
    attempts = 4
    for i in range(1, attempts + 1):
        # توی تلاش‌های اول، اگه احراز هویت خراب بود، git نباید منتظر تایپ بمونه
        env = dict(os.environ)
        if i < attempts:
            env["GIT_TERMINAL_PROMPT"] = "0"
        ok = run(["git", *auth_args, "clone", clean_url, str(dest)],
                 mask=masks, env=env, show_fail=(i == attempts))
        if ok:
            return dest
        if dest.exists() and not (dest / ".git").exists():
            shutil.rmtree(dest, ignore_errors=True)
        if i < attempts:
            print(f"Clone failed, retrying in 3s ({i}/{attempts - 1})...")
            time.sleep(3)  # ریپوی تازه‌ساز گاهی چند ثانیه طول می‌کشه آماده بشه
    return None


def get_authenticated_username(token):
    req = urllib.request.Request("https://api.github.com/user")
    req.add_header("Authorization", f"token {token}")
    req.add_header("Accept", "application/vnd.github+json")
    try:
        with urllib.request.urlopen(req) as resp:
            body = json.loads(resp.read().decode())
            return body.get("login")
    except Exception:
        return None


def list_github_repos(token):
    """
    اسم همه‌ی ریپوهای حساب گیت‌هاب کاربر رو برمی‌گردونه (برای نشون دادن
    توی منو، حتی اونایی که هنوز روی این گوشی clone نشدن).
    اگه خطایی پیش بیاد، فقط یک لیست خالی برمی‌گردونه (منو بدون این
    بخش کار می‌کنه، مشکلی پیش نمیاد).
    """
    names = []
    page = 1
    try:
        while True:
            url = f"https://api.github.com/user/repos?per_page=100&page={page}&sort=updated"
            req = urllib.request.Request(url)
            req.add_header("Authorization", f"token {token}")
            req.add_header("Accept", "application/vnd.github+json")
            with urllib.request.urlopen(req) as resp:
                body = json.loads(resp.read().decode())
            if not body:
                break
            names.extend(r.get("name") for r in body if r.get("name"))
            if len(body) < 100:
                break
            page += 1
    except Exception:
        return []
    return names


def find_repo_clone_url(token, owner, name):
    url = f"https://api.github.com/repos/{owner}/{name}"
    req = urllib.request.Request(url)
    req.add_header("Authorization", f"token {token}")
    req.add_header("Accept", "application/vnd.github+json")
    try:
        with urllib.request.urlopen(req) as resp:
            body = json.loads(resp.read().decode())
            return True, body.get("clone_url")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False, t("repo_not_found_404")
        try:
            err_body = json.loads(e.read().decode())
            msg = err_body.get("message", str(e))
        except Exception:
            msg = str(e)
        return False, msg
    except Exception as e:
        return False, str(e)


def create_new_repo_flow(token):
    if not token:
        token = input(t("enter_token")).strip()
        if not token:
            print(t("no_token_create"))
            sys.exit(1)

    raw_name = input(t("enter_new_repo_name")).strip()
    while not raw_name:
        raw_name = input(t("name_empty_retry")).strip()
    name = re.sub(r"\s+", "-", raw_name)

    vis = input(t("private_or_public")).strip().lower()
    private = not vis.startswith("u")

    print(t("creating_repo", name=name))
    ok, result = create_github_repo(token, name, private)
    if not ok:
        print(t("create_repo_error", result=result))
        sys.exit(1)
    clone_url = result

    base_dir = get_repos_base_dir()
    print(t("cloning_new_repo"))
    dest = clone_repo(clone_url, token, base_dir, name)
    if not dest:
        print(t("clone_error"))
        sys.exit(1)

    store = get_repos_store()
    store[name] = str(dest)
    save_repos_store(store)
    print(t("new_repo_ready", dest=dest))
    return name, dest


def clone_by_name_flow(token, preset_name=None):
    if not token:
        token = input(t("enter_token_find")).strip()
        if not token:
            print(t("no_token_find"))
            sys.exit(1)

    username = get_authenticated_username(token)
    if not username:
        print(t("cant_find_username"))
        sys.exit(1)

    if preset_name:
        name = preset_name
    else:
        raw_name = input(t("enter_existing_repo_name")).strip()
        while not raw_name:
            raw_name = input(t("name_empty_retry")).strip()
        name = re.sub(r"\s+", "-", raw_name)

    print(t("finding_repo", name=name))
    ok, result = find_repo_clone_url(token, username, name)
    if not ok:
        print(t("generic_error", result=result))
        sys.exit(1)
    clone_url = result

    base_dir = get_repos_base_dir()
    print(t("cloning_repo"))
    dest = clone_repo(clone_url, token, base_dir, name)
    if not dest:
        print(t("clone_error"))
        sys.exit(1)

    nickname = input(t("enter_nickname", name=name)).strip() or name

    store = get_repos_store()
    store[nickname] = str(dest)
    save_repos_store(store)
    print(t("repo_cloned_ready", dest=dest))
    return nickname, dest


def link_existing_repo_flow():
    print(t("enter_local_path_prompt"))
    print(t("example_path", example=f"{Path.home()}/Bas"))
    while True:
        entered = input(t("enter_repo_path")).strip()
        p = Path(entered).expanduser()
        if p.exists() and (p / ".git").exists():
            name = input(t("enter_nickname_link")).strip()
            while not name:
                name = input(t("name_empty_retry")).strip()
            store = get_repos_store()
            store[name] = str(p)
            save_repos_store(store)
            return name, p
        print(t("invalid_git_path"))


def ensure_safe_directory(repo_path: Path):
    result = subprocess.run(
        ["git", "config", "--global", "--get-all", "safe.directory"],
        capture_output=True, text=True,
    )
    existing = result.stdout.splitlines()
    path_str = str(repo_path)
    if path_str not in existing:
        subprocess.run(["git", "config", "--global", "--add", "safe.directory", path_str])


def sync_all_repos(token):
    """
    فقط همه‌ی ریپوهای شناخته‌شده رو با گیت‌هاب هماهنگ (pull) می‌کنه،
    بدون اینکه چیزی از Input آپلود بشه. برای وقتیه که می‌خوای مطمئن
    بشی نسخه‌های محلی‌ت عقب نمونده باشن (مثلاً بعد از ویرایش مستقیم
    توی خود سایت گیت‌هاب یا از یک گوشی دیگه).
    """
    store = merged_repos()
    valid_items = [(n, p) for n, p in store.items() if Path(p).exists() and (Path(p) / ".git").exists()]

    if not valid_items:
        print(t("sync_no_repos"))
        sys.exit(0)

    print(t("sync_start"))
    for name, path_str in valid_items:
        path = Path(path_str)
        print(t("sync_repo_start", name=name))
        ensure_safe_directory(path)
        branch = get_current_branch(path)
        ok = sync_before_push(path, token, branch)
        print(t("sync_repo_done", name=name) if ok else t("sync_repo_failed", name=name))

    print(t("sync_finished"))
    sys.exit(0)


# ---------------- مدیریت / حذف ریپوها ----------------

PAGE_SIZE = 20


def _api(method, url, token, data=None):
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=body, method=method)
    req.add_header("Authorization", f"token {token}")
    req.add_header("Accept", "application/vnd.github+json")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read().decode()
            return resp.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode())
        except Exception:
            return e.code, {}
    except Exception as e:
        return 0, {"message": str(e)}


def fetch_owned_repos(token):
    """ریپوهای شخصیِ خود کاربر (نه سازمان‌ها). برمی‌گردونه (login, repos) یا (None, error)."""
    login = get_authenticated_username(token)
    if not login:
        return None, "token rejected or no network"
    repos = []
    for page in range(1, 31):
        status, body = _api(
            "GET",
            f"https://api.github.com/user/repos?affiliation=owner&per_page=100&page={page}",
            token)
        if status != 200 or not isinstance(body, list):
            return None, (body.get("message") if isinstance(body, dict) else None) or f"HTTP {status}"
        repos.extend(r for r in body if (r.get("owner") or {}).get("login") == login)
        if len(body) < 100:
            break
    repos.sort(key=lambda r: r.get("pushed_at") or "")  # قدیمی‌ترین push اول؛ هرگز push‌نشده‌ها اول
    return login, repos


def parse_selection(text, max_n):
    """'5 12, 20..30 65-89' -> (set(اعداد), [ورودی‌های نامعتبر]). خط‌تیره و ویرگول جداکننده‌ان؛ بازه با .. """
    nums, bad = set(), []
    for tok in text.replace(",", " ").replace("-", " ").split():
        try:
            if ".." in tok:
                a, b = tok.split("..", 1)
                a, b = int(a), int(b)
                if a > b:
                    raise ValueError
                rng = list(range(a, b + 1))
            else:
                rng = [int(tok)]
        except ValueError:
            bad.append(tok)
            continue
        if any(n < 1 or n > max_n for n in rng):
            bad.append(tok)
            continue
        nums.update(rng)
    return nums, bad


def _days_since(iso):
    if not iso:
        return None
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        return (datetime.now(timezone.utc) - dt).days
    except Exception:
        return None


def _is_risky(r):
    d = _days_since(r.get("pushed_at"))
    return (r.get("stargazers_count", 0) > 0 or r.get("forks_count", 0) > 0
            or (d is not None and d < 30))


def _size_text(kb):
    if not kb:
        return "empty"
    return f"{kb / 1024:.1f}M" if kb >= 1024 else f"{kb}K"


def _repo_line(n, r, selected):
    tag = ("P" if r.get("private") else "U") + ("!" if _is_risky(r) else "") + ("A" if r.get("archived") else "")
    date = (r.get("pushed_at") or "never")[:10]
    mark = "*" if r["full_name"] in selected else " "
    return f"{n:>3}{mark}{r['name']:<20.20} {tag:<3} {date:<10} {_size_text(r.get('size', 0)):>6}"


def _describe_risk(r):
    parts = []
    if r.get("stargazers_count", 0):
        parts.append(f"stars {r['stargazers_count']}")
    if r.get("forks_count", 0):
        parts.append(f"forks {r['forks_count']}")
    d = _days_since(r.get("pushed_at"))
    if d is not None and d < 30:
        parts.append(f"pushed {d}d ago")
    return ("  ⚠ " + ", ".join(parts)) if parts else ""


def _print_selection(chosen):
    print(t("mg_selected_title", n=len(chosen)))
    for r in chosen:
        vis = "private" if r.get("private") else "public"
        print(f"  - {r['full_name']} ({vis}){_describe_risk(r)}")


def _apply_action(token, chosen, action):
    """action: delete | archive | unarchive. برمی‌گردونه لیست full_name های موفق."""
    ok_names, fail = [], 0
    for r in chosen:
        full = r["full_name"]
        if action == "delete":
            status, body = _api("DELETE", f"https://api.github.com/repos/{full}", token)
            good = status == 204
        else:
            status, body = _api("PATCH", f"https://api.github.com/repos/{full}", token,
                                {"archived": action == "archive"})
            good = status == 200
        if good:
            ok_names.append(full)
            print(t("mg_ok_item", name=full))
            time.sleep(0.4)
        elif action == "delete" and status == 404:
            ok_names.append(full)
            print(t("mg_gone_item", name=full))
        else:
            fail += 1
            print(t("mg_fail_item", name=full, error=(body or {}).get("message", f"HTTP {status}")))
            if status == 403 and action == "delete":
                print(t("mg_need_scope"))
                break
    print(t("mg_done", ok=len(ok_names), fail=fail))
    return ok_names


def _cleanup_local_store(deleted_full_names):
    """ریپوهای حذف‌شده رو از لیست این گوشی در میاره؛ پوشه‌ی محلی فقط با تأیید و فقط داخل پوشه‌ی ریپوهای خود اسکریپت پاک می‌شه."""
    names = {fn.split("/", 1)[1] for fn in deleted_full_names}
    store = get_repos_store()
    hit = {k: v for k, v in store.items() if k in names}
    if not hit:
        return
    for k in hit:
        store.pop(k, None)
    save_repos_store(store)
    base = get_repos_base_dir().resolve()
    inside = []
    for p in hit.values():
        try:
            pp = Path(p).resolve()
            if pp.exists() and base in pp.parents:
                inside.append(pp)
        except Exception:
            pass
    if inside and input(t("mg_delete_local_prompt", n=len(inside))).strip().lower() == "y":
        for pp in inside:
            shutil.rmtree(pp, ignore_errors=True)
        print(t("mg_local_deleted"))


def manage_repos_flow(token):
    print(t("mg_loading"))
    login, repos = fetch_owned_repos(token)
    if login is None:
        print(t("mg_load_failed", error=repos))
        return
    if not repos:
        print(t("mg_no_repos"))
        return

    selected = set()
    page, query, mode = 1, "", "all"
    show_help = True

    def current_view():
        out = []
        for r in repos:
            if query and query not in r["name"].lower():
                continue
            if mode == "empty" and r.get("size", 0) != 0:
                continue
            if mode == "old":
                d = _days_since(r.get("pushed_at"))
                if d is not None and d < 365:
                    continue
            out.append(r)
        return out

    while True:
        view = current_view()
        pages = max(1, -(-len(view) // PAGE_SIZE))
        page = min(max(page, 1), pages)
        print(t("mg_header", shown=len(view), total=len(repos), page=page, pages=pages, sel=len(selected)))
        start = (page - 1) * PAGE_SIZE
        for i, r in enumerate(view[start:start + PAGE_SIZE], start + 1):
            print(_repo_line(i, r, selected))
        print(t("mg_help") if show_help else t("mg_hint"))
        show_help = False

        line = input(t("mg_prompt")).strip()
        low = line.lower()
        if low in ("q", "quit", "back"):
            return
        if low == "":
            continue
        if low == "?":
            show_help = True
        elif low == "n":
            page += 1
        elif low == "p":
            page -= 1
        elif low == "s" or low.startswith("s "):
            query, page = low[1:].strip(), 1
        elif low.startswith("f"):
            arg = low[1:].strip()
            if arg in ("old", "empty", "all"):
                mode, page = arg, 1
            else:
                print(t("mg_bad_input", bad=line))
        elif low == "c":
            selected.clear()
        elif low == "x":
            chosen = [r for r in repos if r["full_name"] in selected]
            if chosen:
                _print_selection(chosen)
            else:
                print(t("mg_nothing_selected"))
        elif low in ("d", "a", "u"):
            chosen = [r for r in repos if r["full_name"] in selected]
            if low == "a":
                chosen = [r for r in chosen if not r.get("archived")]
            if low == "u":
                chosen = [r for r in chosen if r.get("archived")]
            if not chosen:
                print(t("mg_nothing_selected"))
                continue
            _print_selection(chosen)
            if low == "d":
                if input(t("mg_confirm_delete", n=len(chosen))).strip() != "DELETE":
                    print(t("mg_cancelled"))
                    continue
                done = _apply_action(token, chosen, "delete")
                repos[:] = [r for r in repos if r["full_name"] not in done]
                selected.difference_update(done)
                if done:
                    _cleanup_local_store(done)
            else:
                key = "mg_confirm_archive" if low == "a" else "mg_confirm_unarchive"
                if input(t(key, n=len(chosen))).strip().lower() != "y":
                    print(t("mg_cancelled"))
                    continue
                done = _apply_action(token, chosen, "archive" if low == "a" else "unarchive")
                for r in repos:
                    if r["full_name"] in done:
                        r["archived"] = (low == "a")
                selected.difference_update(done)
        else:
            nums, bad = parse_selection(line, len(view))
            if bad:
                print(t("mg_bad_input", bad=" ".join(bad)))
                continue
            for n in nums:
                fn = view[n - 1]["full_name"]
                if fn in selected:
                    selected.discard(fn)
                else:
                    selected.add(fn)
            if not repos:
                return


def choose_or_create_repo(token):
    store = merged_repos()
    local_names = list(store.keys())

    github_only_names = []
    if token:
        gh_names = list_github_repos(token)
        github_only_names = [n for n in gh_names if n not in store]

    menu_limit = 15
    if user_config is not None:
        menu_limit = int(getattr(user_config, "MENU_GITHUB_LIMIT", 15) or 0)
    total_github_only = len(github_only_names)
    if menu_limit > 0:
        github_only_names = github_only_names[:menu_limit]

    print(t("repos_menu_title"))
    idx = 0
    for name in local_names:
        idx += 1
        print(f"  {idx}. {name}")

    if github_only_names:
        print(t("repos_github_section"))
        for name in github_only_names:
            idx += 1
            print(f"  {idx}. {name}")
        if total_github_only > len(github_only_names):
            print(t("menu_github_more", shown=len(github_only_names), total=total_github_only))

    combined = local_names + github_only_names
    print(t("menu_sync_all", n=len(combined) + 1))
    print(t("menu_create_new", n=len(combined) + 2))
    print(t("menu_clone_by_name", n=len(combined) + 3))
    print(t("menu_link_local", n=len(combined) + 4))
    if token:
        print(t("menu_manage", n=len(combined) + 5))

    while True:
        choice = input(t("choose_prompt")).strip()
        if not choice.isdigit():
            print(t("enter_number"))
            continue
        num = int(choice)
        if 1 <= num <= len(local_names):
            name = local_names[num - 1]
            path = Path(store[name])
            if path.exists() and (path / ".git").exists():
                return name, path
            print(t("path_no_longer_valid"))
            continue
        elif len(local_names) < num <= len(combined):
            name = github_only_names[num - len(local_names) - 1]
            return clone_by_name_flow(token, preset_name=name)
        elif num == len(combined) + 1:
            sync_all_repos(token)
            return choose_or_create_repo(token)
        elif num == len(combined) + 2:
            return create_new_repo_flow(token)
        elif num == len(combined) + 3:
            return clone_by_name_flow(token)
        elif num == len(combined) + 4:
            return link_existing_repo_flow()
        elif token and num == len(combined) + 5:
            manage_repos_flow(token)
            return choose_or_create_repo(token)
        print(t("invalid_number"))


def resolve_repo(token):
    default_repo = ""
    if user_config is not None:
        default_repo = getattr(user_config, "DEFAULT_REPO", "").strip()

    store = merged_repos()
    if default_repo and default_repo in store:
        path = Path(store[default_repo])
        if path.exists() and (path / ".git").exists():
            return default_repo, path
        print(t("default_repo_invalid", name=default_repo))

    return choose_or_create_repo(token)


# ---------------- اجرای اصلی ----------------

def get_repo_web_url(repo_path: Path):
    r = subprocess.run(["git", "remote", "get-url", "origin"], cwd=repo_path,
                       capture_output=True, text=True)
    url = clean_remote_url(r.stdout.strip())
    if not url.startswith("https://github.com/"):
        return None
    return url[:-4] if url.endswith(".git") else url.rstrip("/")


def print_credits():
    print("\n" + "-" * 32)
    print(f"Developer: {DEV_NAME}")
    print(f"Channel:   {CHANNEL_URL}")
    print(f"Version:   {VERSION}")


def _version_tuple(v):
    return tuple(int(x) for x in re.findall(r"\d+", v))


def check_for_update():
    """
    هر بار که اسکریپت اجرا می‌شه نسخه‌ی روی گیت‌هاب رو چک می‌کنه (timeout ۳ ثانیه).
    اگه نسخه‌ی جدیدتر بود می‌پرسه؛ فقط با y جایگزین می‌شه. config.py و Input
    هیچ‌وقت دست نمی‌خورن. اگه اینترنت نبود، بی‌صدا رد می‌شه.
    """
    if user_config is not None and getattr(user_config, "UPDATE_CHECK", True) is False:
        return
    try:
        req = urllib.request.Request(UPDATE_URL, headers={"User-Agent": "termux-push"})
        with urllib.request.urlopen(req, timeout=3) as resp:
            remote_src = resp.read().decode("utf-8")
    except Exception:
        return
    m = re.search(r'^VERSION\s*=\s*"([^"]+)"', remote_src, re.M)
    if not m or _version_tuple(m.group(1)) <= _version_tuple(VERSION):
        return
    new_version = m.group(1)
    print(t("update_available", new=new_version, cur=VERSION))
    if input(t("update_prompt")).strip().lower() != "y":
        return
    try:
        ast.parse(remote_src)
        if "def main(" not in remote_src or "VERSION" not in remote_src:
            raise ValueError("downloaded file looks wrong")
        me = Path(__file__).resolve()
        shutil.copy2(me, me.with_name(me.name + ".bak"))
        tmp = me.with_name(me.name + ".new")
        tmp.write_text(remote_src, encoding="utf-8")
        os.replace(tmp, me)
    except Exception as e:
        print(t("update_failed", error=e))
        return
    print(t("update_done", new=new_version))
    sys.exit(0)


def ensure_git_identity(repo_path: Path, token):
    """
    اگه git هویت (user.name / user.email) نداشته باشه، commit خطا می‌ده.
    این تابع فقط برای همین ریپو (نه global) هویت می‌ذاره.
    """
    def _get(key):
        r = subprocess.run(["git", "config", key], cwd=repo_path,
                           capture_output=True, text=True)
        return r.stdout.strip()

    if _get("user.name") and _get("user.email"):
        return
    login = get_authenticated_username(token) if token else None
    name = _get("user.name") or login or "Termux Push"
    email = _get("user.email") or (
        f"{login}@users.noreply.github.com" if login else "termux-push@localhost"
    )
    subprocess.run(["git", "config", "user.name", name], cwd=repo_path)
    subprocess.run(["git", "config", "user.email", email], cwd=repo_path)


def main():
    resolve_language()
    check_for_update()
    ensure_source_dir()

    token = get_token_from_config()
    if not token:
        print(t("no_token_warning"))
    repo_name, repo_path = resolve_repo(token)
    ensure_safe_directory(repo_path)

    if is_verbose():
        print(t("selected_repo", name=repo_name, path=repo_path))
        print(t("source_folder", path=SOURCE_DIR))
    else:
        print(t("selected_repo_short", name=repo_name))

    copied = copy_contents(SOURCE_DIR, repo_path)
    if copied and not is_verbose():
        print(t("step_copied", n=len(copied)))

    default_commit = ""
    auto_clear = False
    if user_config is not None:
        default_commit = getattr(user_config, "DEFAULT_COMMIT_MESSAGE", "").strip()
        auto_clear = getattr(user_config, "AUTO_CLEAR_INPUT", False)

    if copied:
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
        if default_commit:
            commit_message = f"{default_commit} — {now_str}"
        else:
            typed = input(t("enter_commit_msg")).strip()
            commit_message = typed or t("default_commit_msg", n=len(copied), time=now_str)

        ensure_git_identity(repo_path, token)

        if not run(["git", "add", "."], cwd=repo_path):
            print(t("git_add_error"))
            sys.exit(1)

        diff_check = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=repo_path)
        if diff_check.returncode == 0:
            print(t("nothing_to_commit"))
        else:
            staged = subprocess.run(["git", "diff", "--cached", "--name-only"],
                                    cwd=repo_path, capture_output=True, text=True)
            n_files = len([x for x in staged.stdout.split("\n") if x.strip()])
            if not run(["git", "commit", "-m", commit_message], cwd=repo_path):
                print(t("git_commit_error"))
                sys.exit(1)
            if not is_verbose():
                print(t("step_committed", n=n_files))

    # همیشه push رو امتحان می‌کنیم، حتی اگه این بار چیزی commit نشده باشه —
    # چون ممکنه از یک اجرای قبلی، یک commit مونده باشه که push نشده بود
    # (مثلاً به‌خاطر قطعی اینترنت یا خطای موقت). این کار خطرناک نیست؛
    # اگه واقعاً چیزی برای فرستادن نباشه، گیت فقط می‌گه "up to date".
    has_commits = subprocess.run(["git", "rev-parse", "--verify", "-q", "HEAD"],
                                 cwd=repo_path, capture_output=True).returncode == 0
    if not has_commits:
        print(t("empty_repo_nothing"))
        print_credits()
        return

    branch = get_current_branch(repo_path)
    if token:
        pushed = push_with_token(repo_path, token)
    else:
        pushed = sync_before_push(repo_path, "", branch) and run(["git", "push"], cwd=repo_path, quiet=False)

    if not pushed:
        print(t("push_error"))
        sys.exit(1)

    if is_verbose():
        print(t("push_success"))
    else:
        print(t("step_pushed"))
    web_url = get_repo_web_url(repo_path)
    if web_url:
        print(t("repo_link", url=web_url))

    if copied:
        if auto_clear:
            clear_source(SOURCE_DIR, copied)
            print(t("input_auto_cleared"))
        else:
            answer = input(t("clear_input_prompt")).strip().lower()
            if answer == "y":
                clear_source(SOURCE_DIR, copied)
                print(t("input_cleared"))

    print(t("all_done"))
    print_credits()


if __name__ == "__main__":
    main()
