---
path: en/noremamo/ec-cube-system-error/index.html
kind: article
schema: TechArticle
lang: en
product: noremamo
yomimono: EC-CUBE
title: EC-CUBE "System Error" (システムエラーが発生しました。): How to Find the Cause and Fix It
crumb: EC-CUBE system error
head_title: EC-CUBE System Error (システムエラーが発生しました。): Finding the Cause and Fixing It (2.x, 3.0, 4.x) | Umiushi Lab
og_title: EC-CUBE System Error: Finding the Cause and Fixing It (2.x, 3.0, 4.x)
headline: EC-CUBE system error (システムエラーが発生しました。): how to find the cause and fix it
description: What to do when EC-CUBE shows "システムエラーが発生しました。" (a system error has occurred). The screen does not show the cause; the log on the server does. Where the logs are in EC-CUBE 2.x, 3.0 and 4.x, how to read them, and how to fix common causes.
search: EC-CUBE system error
image: noremamo/og.png
published: 2027-01-01
modified: 2027-01-01
ja: noremamo/ec-cube-system-error/
---

The screen that says "システムエラーが発生しました。大変お手数ですが、サイト管理者までご連絡ください。" ("A system error has occurred. Please contact the site administrator.") does not show the cause. The cause is recorded in a log on the server. Try opening the admin screen, then go to the section that matches.

- [When you can get into the admin screen](#admin-ok): a shop page or part of the admin screen shows the error
- [When you can't get into the admin screen either](#admin-ng): the login screen is also blank or shows an error

This page is a translation of our Japanese article. We checked the facts on December 31, 2026, against the source code of EC-CUBE 2.x, 3.0 and 4.x and on a test shop (EC-CUBE 4.3.1-p1, PHP 8.3). EC-CUBE's admin screen is in Japanese, so menu names are given in Japanese with an English gloss.

## When you can get into the admin screen {#admin-ok}

### 1. Open the log in the admin screen

| EC-CUBE | Where to open | File to choose |
|---|---|---|
| 4.x | 設定 → システム設定 → ログ表示 (Settings → System → Log viewer) | `site-2026-12-31.log` (the day of the error) |
| 3.0 | 設定 → システム情報設定 → EC-CUBE ログ表示 (Settings → System information → EC-CUBE log viewer) | `site_2026-12-31.log` (the day of the error) |
| 2.x | システム設定 → EC-CUBE ログ表示 (System → EC-CUBE log viewer) | The error log file |

In 4.x, the log viewer stays empty when you first open it. Choose a file and press 読み込む (Load), and the lines appear from the newest.

### 2. Read the error line

In 4.x, look for "システムエラーが発生しました。" near the time the error appeared.

```
[2026-12-31T07:20:19.714992+09:00] front.ERROR … システムエラーが発生しました。
["Call to a member function getName() on null",
"/(path to the shop)/app/Customize/Controller/BadController.php",8, …
```

Read three things. The first quoted text is what happened, the next is the file path, and the number after it is the line number. In the example above, a customization stopped at line 8.

The file path tells you whom to ask.

- `app/Customize/` or `app/template/`: the shop's own customization. Ask the agency that built it.
- `app/Plugin/(name)/`: the plugin with that name. Ask the plugin's author.
- `src/` or `vendor/`: EC-CUBE itself or a library. The cause may be elsewhere, so look further along the same line for `app/Plugin/` or `app/Customize/`.

### 3. Decide the fix from the words in the log (4.x)

| Words in the log | Cause | Fix |
|---|---|---|
| `Class "Plugin\…" not found` | A plugin's files are gone but an old cache remains | Clear the cache (step 4 below) |
| `Unknown column`<br>`no such column` | The database lacks a column the program uses. This happens partway through a version upgrade or a plugin update | For an upgrade, check that the schema update and the migration were both run. Official [upgrade steps for 4.3 (Japanese)](https://doc4.ec-cube.net/update43x) |
| `….twig` and<br>`Unexpected token` | A mistake in a Twig template | Put the line named in the log back to what it was before the edit |
| `Call to a member function … on null` | The program went on without data it expected. A bug in a customization or plugin | From the file path, tell the author, including the line number |

### 4. Right after installing a plugin, clear the cache

Clear the cache under コンテンツ管理 → キャッシュ管理 (Content → Cache) in 4.x and 3.0. If the error remains, disable the plugin you installed in the plugin list.

Next time, switch on maintenance mode under コンテンツ管理 → メンテナンス管理 (Content → Maintenance) before installing (4.x).

## When you can't get into the admin screen either {#admin-ng}

This is when the login screen is blank, shows "システムエラーが発生しました。", or the server returns a 500 error. From here you need your hosting company's file manager, or FTP. If you have never used them, ask your agency with the [message you can send as it is](#send) below.

### 1. Open the log on the server

| EC-CUBE | Log file |
|---|---|
| 4.x | `var/log/prod/site-2026-12-31.log` (one per day) |
| 3.0 | `app/log/site_2026-12-31.log` (one per day) |
| 2.x | `data/logs/error.log` |

In 4.x, look for a line with "システムエラーが発生しました。" or "CRITICAL". Read it the same way as in step 2 of [When you can get into the admin screen](#admin-ok).

If there is no such line, EC-CUBE may be stopping before it starts. Look at the error log in your hosting company's control panel.

### 2. Decide the fix from the words in the log (4.x)

| Words in the log | Cause | Fix |
|---|---|---|
| `Parse error` | A mistake in the code. This happens right after a customization or plugin file was replaced | Put the file named in the log back to the previous one |
| `Unable to create the` … `directory` | `var/cache` is not writable | Fix the owner and write permission of `var`. Official [permission settings (Japanese)](https://doc4.ec-cube.net/quickstart/permission) |
| `Connection refused`<br>`Access denied` | The database cannot be reached | Check your hosting company's incident notices. Then check `DATABASE_URL` in `.env` |

### 3. Right after installing a plugin, clear the cache (4.x)

Delete the folders inside `var/cache/`. They are rebuilt the next time a page is opened. Do not delete `var` as a whole.

If the shop still does not open, disable the plugin you installed. Log in to the server over SSH and run this command in the EC-CUBE directory.

```
bin/console eccube:plugin:disable --code=(plugin code)
```

Source: [EC-CUBE 4 developer documentation, plugin errors (Japanese)](https://doc4.ec-cube.net/plugin_error)

## What not to do on a live shop

- **Setting `APP_DEBUG=1` in `.env`.** The screen shows the cause in detail, but visitors see it too. The official documentation also says to always turn it off on a public site.
- **Pasting the log as it is somewhere public.** It contains visitors' IP addresses and more. When you ask a question, copy only what happened, the file path and the line number.

If the error appeared during checkout, compare the order list with your payment provider's dashboard, and check for orders where only the payment went through.

Source: [EC-CUBE 4 developer documentation, debug mode (Japanese)](https://doc4.ec-cube.net/debug_mode)

## A message you can send as it is to your agency or the plugin author {#send}

```
EC-CUBE shows "システムエラーが発生しました。" (system error). Please find the cause.
Page where it appears: (URL)
Admin screen: (can log in / blank or error, cannot log in)
First noticed: (date and time)
When it appears: (always / only when logged in / only at checkout)
Changed just before: (plugin, template, PHP version, server / nothing)
EC-CUBE and PHP versions: (if known)
Log line: (what happened, file path, line number, if known)
```

If you changed the PHP version just before the error, first check [EC-CUBE and PHP version compatibility](/en/noremamo/ec-cube-php/) to see whether your EC-CUBE runs on that PHP.

## FAQ

:::faq
Q: Where is the EC-CUBE system error log?
A: In EC-CUBE 4.x it is site-(date).log in var/log/prod/, in 3.0 it is site_(date).log in app/log/, and in 2.x it is data/logs/error.log. In the admin screen, you can read it in the log viewer under the system settings.

Q: Is it safe to delete the cache?
A: In 4.x, the contents of var/cache are rebuilt the next time a page is opened. They hold no product or order data. Delete only what is inside var/cache, and do not delete var as a whole. Logs and sessions are also inside var.

Q: Is "システムエラーが発生しました。" different from "ページがみつかりません。"?
A: Yes. "ページがみつかりません。" (page not found) appears for a wrong URL or a missing page (404), and "アクセスできません。" (access denied) appears when you lack permission (403). "システムエラーが発生しました。" appears when the program stopped partway (500).
:::

## When the log doesn't tell you the cause

Umiushi Lab's "Noremamo" is a plugin you use from the EC-CUBE admin screen (3.0 and 4.0 to 4.3). In the paid check, an AI reads the system error log and looks for the cause. If the cause is in a customization, it prepares a fix and applies it after you approve. The free quick check does not read logs. The plugin and its pages are in Japanese.

It cannot be used while the admin screen itself is blank or showing the system error.

[See Noremamo for EC-CUBE (Japanese)](/noremamo/){.btn}
