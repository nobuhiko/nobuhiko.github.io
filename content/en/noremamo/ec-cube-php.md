---
path: en/noremamo/ec-cube-php/index.html
kind: article
schema: TechArticle
lang: en
product: noremamo
yomimono: EC-CUBE
title: EC-CUBE and PHP Version Compatibility
crumb: EC-CUBE and PHP versions
head_title: EC-CUBE and PHP Version Compatibility (3.0, 4.0 to 4.3) | Checking for the PHP2Shell Fix | Umiushi Lab
og_title: EC-CUBE and PHP Version Compatibility (3.0, 4.0 to 4.3)
headline: EC-CUBE and PHP version compatibility (3.0, 4.0 to 4.3), and how to check for the PHP2Shell fix
description: Which PHP versions each EC-CUBE release runs on. EC-CUBE 4.3 runs on PHP 8.1 to 8.3, 4.2 on 7.4 to 8.1, and 3.0 on 5.3.9 to 7.1. Also how to check whether the fix for the PHP vulnerability PHP2Shell has reached your shop's server.
search: EC-CUBE PHP version compatibility
image: noremamo/og.png
published: 2027-01-01
modified: 2027-01-01
ja: noremamo/ec-cube-php/
---

Each EC-CUBE release runs on a fixed range of PHP versions. Find your shop's row in the table below. The same table shows how to check whether the fix for the PHP vulnerability "PHP2Shell" is in place.

This page is a translation of our Japanese article. The facts were checked against the sources below on November 15, 2026, and the 3.0 row was added on December 30, 2026. Most sources, and the hosting companies named here, are Japanese.

## PHP versions for each EC-CUBE release

| EC-CUBE | PHP it runs on | How to check for PHP2Shell |
|---|---|---|
| 4.3 | 8.1 to 8.3 | If the version is 8.2.35 or 8.3.36 or later, the fix is in. For earlier numbers, same as the rows below |
| 4.2 | 7.4 to 8.1 | Check whether your hosting company applied the fix |
| 4.1 and 4.0 | 7.3 to 7.4<br>(4.0.0 to 4.0.1: 7.1 to 7.2; 4.0.2 to 4.0.3: 7.1 to 7.3; from 4.0.4: 7.1 to 7.4) | Check whether your hosting company applied the fix |
| 3.0 | 5.3.9 to 7.1 | Check whether your hosting company applied the fix |

Sources: [EC-CUBE 4 developer documentation, system requirements (Japanese)](https://doc4.ec-cube.net/quickstart/requirement), [EC-CUBE 3.0 developer documentation, system requirements (Japanese)](https://doc.ec-cube.net/quickstart_requirement)

## Fixed versions of PHP for PHP2Shell

The PHP vulnerability "PHP2Shell" was handled as a special case. Fixes were also made for old versions back to PHP 5, whose support has ended, and most Japanese shared hosting companies have finished applying them. Whether the fix reached the PHP used by a shop on EC-CUBE 4.2, 4.1, 4.0 or 3.0 depends on the server. Read your hosting company's announcements to find out.

This applies to PHP2Shell only. PHP versions whose support has ended do not normally receive new fixes. This page explains how to check whether the PHP2Shell fix has reached your shop, and how to move to a newer PHP afterward.

PHP2Shell (CVE-2026-109618 / CVE-2026-109619) is a vulnerability in PHP itself, published on October 21, 2026. It can let someone outside run programs on the server without logging in.

| PHP | Version with the fix | Notes |
|---|---|---|
| 8.5 | 8.5.12 or later |  |
| 8.4 | 8.4.27 or later |  |
| 8.3 | 8.3.36 or later | EC-CUBE 4.3 runs on it |
| 8.2 | 8.2.35 or later | EC-CUBE 4.3 runs on it. Support for PHP 8.2 ends on December 31, 2026 |
| 8.1, 8.0, 7.4 | Fixed (the version number does not change) | Support has ended. As a special case, the PHP development team provides the source of the fix on GitHub, and hosting companies and OS distributors apply it. EC-CUBE 4.2, 4.1 and 4.0 run on these |
| 7.3 down to 5 | Fixed (the version number does not change) | Support has ended. This time, shared hosting companies applied fixes themselves. For example, Xserver announced that it applied the fix to PHP 5.1 to 8.1. EC-CUBE 3.0 (5.3.9 to 7.1) and part of 4.1 and 4.0 run on these |

The numbers in the table are the fixed versions released by the PHP development team. Even with an earlier number, a hosting company or OS distributor may have applied the fix without changing the number.

According to IPA (Japan's Information-technology Promotion Agency), this vulnerability was added to the US CISA list of known exploited vulnerabilities on October 26, 2026. IPA says it knows of no cases of damage in Japan (as of its update on November 2, 2026).

Sources: [PHP news archive (2026)](https://www.php.net/archive/2026.php), [IPA security alert (Japanese)](https://www.ipa.go.jp/security/security-alert/2026/alert20261022.html)

## Putting the two tables together

- **EC-CUBE 4.3 on PHP 8.2 or 8.3**: If PHP is 8.2.35 or 8.3.36 or later, the fix is in. Even with an earlier number, the hosting company may have applied the fix without changing the number. In that case, follow steps 1 to 5 below.
- **EC-CUBE 4.3 on PHP 8.1**: You can switch PHP to 8.2 or 8.3. Before switching, check that your installed plugins run on that PHP.
- **EC-CUBE 4.2, 4.1, 4.0 or 3.0**: Whether the fix reached PHP 5.3 to 8.1 depends on the server. Read your hosting company's announcements, following steps 1 to 5 below.

## What to check when your number is earlier than the fixed version

**1. Don't decide by the PHP version number.** A fix applied by a hosting company may not show in the number. This is true for supported versions (8.2 and later) as well. For example, PHP on ConoHa WING stayed at 7.4.33, 8.0.30, 8.1.34, 8.2.34 and 8.3.35. All of them had been rebuilt on the night of October 21, 2026 (we checked this on a server we rent, on November 15, 2026). Xserver announced that it applied the fix to PHP 5.1 to 8.1 and did not change the version shown.

You can see when PHP was built under "Build Date" in phpinfo. If the date is before the publication date (October 21, 2026), PHP has not been rebuilt yet. If it is later, PHP has been rebuilt, but that alone does not prove the fix is in, so confirm with step 2 or 3.

**2. On shared hosting, read the hosting company's announcements.** An announcement about the PHP vulnerability says which versions received the fix. Many Japanese companies announced, between October 22 and 26, 2026, that they had finished applying fixes back to PHP 5. See whether the PHP your shop uses is included.

**3. On a VPS or cloud server, update it yourself.** Updating PHP is the customer's job. You, or the company that manages the server for you, install the update from the OS distributor (Ubuntu, AlmaLinux and so on).

**4. If you can't find an announcement, ask.** Here is a message you can send as it is.

```
I have a question about the PHP vulnerability CVE-2026-109618 / CVE-2026-109619 (PHP2Shell).
The PHP version on my server is (version).
Have the fixes for these two CVEs been applied to this PHP?
If yes, when were they applied?
If no, when do you plan to apply them?
```

**5. What to do until the fix arrives.** The official PHP announcement lists settings such as `session.upload_progress.enabled=0` followed by a PHP restart. It says these go in php.ini or the server configuration, and do not work through `ini_set()` or `.user.ini`. It also says they reduce the risk and do not replace the fix.

Sources: [Xserver, about the PHP vulnerability (Japanese)](https://www.xserver.ne.jp/php_vulnerability.php), [PHP news archive (2026)](https://www.php.net/archive/2026.php)

## After PHP2Shell: what to do about unsupported PHP

Support for PHP 8.1 and earlier has ended. PHP2Shell received fixes as a special case, but the next vulnerability may not. To move to a supported PHP (8.2 or later), upgrade EC-CUBE to 4.3.

An upgrade across release lines, such as 4.2 to 4.3, means checking one by one that your customizations and installed plugins run on the new line.

First, use steps 1 to 5 above to confirm that your current PHP is safe. Next, update to the latest patch release in the same line (for example, 4.2.1 to 4.2.3). Then plan the move to 4.3.

## FAQ

:::faq
Q: Which PHP versions does EC-CUBE 4.3 support?
A: EC-CUBE 4.3 supports PHP 8.1 to 8.3.

Q: Which PHP versions does EC-CUBE 3.0 support?
A: EC-CUBE 3.0 supports PHP 5.3.9 to 7.1. Support for all of these PHP versions has ended.

Q: Which PHP versions does EC-CUBE 4.2 support?
A: EC-CUBE 4.2 supports PHP 7.4 to 8.1. PHP 8.2 and 8.3 are supported by EC-CUBE 4.3.

Q: Does PHP 8.1 or earlier get the PHP2Shell fix?
A: It depends on the server. For PHP 7.4, 8.0 and 8.1, the PHP development team provides the source of the fix on GitHub, and each hosting company or OS distributor decides whether to apply it. Some companies also applied fixes of their own to PHP 7.3 down to 5. The version number does not change, so read your hosting company's announcements. This is a special case for PHP2Shell only.

Q: Can I tell from the PHP version number whether the fix is in?
A: If the number is 8.2.35, 8.3.36, 8.4.27 or 8.5.12 or later, the fix is in. With an earlier number, the number alone cannot tell you either way, because many hosting companies apply fixes without changing it (this is also true for supported versions, 8.2 and later). Read the hosting company's announcements or ask them.
:::

## Checking your own shop with a plugin

Umiushi Lab's plugin "Noremamo" for EC-CUBE (4.0 to 4.3) does these checks inside your shop. The plugin and its pages are in Japanese.

- Free quick check: confirms that EC-CUBE itself and your plugins are at versions that include the official fixes. It also lists PHP's end-of-support date and the plugins that would stop working after a PHP upgrade.
- Paid check and fix: instead of deciding by the PHP number, it reads the distributor's records and PHP's build date to tell whether the fix is in. The report includes a message to send to your hosting company.

[See Noremamo for EC-CUBE (Japanese)](/noremamo/#php2shell){.btn}
