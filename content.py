"""Public website copy for lumipom.com.

English and Simplified Chinese live here; the other ten languages are in
extra_locales.py. COPY ends up as {language code: {key: text}} and every
language must carry exactly the same keys (build.py and check.py both verify).
English is the default and the fallback.
"""

DOMAIN = 'lumipom.com'
STUDIO_URL = 'https://sunimori.com/'
SUPPORT_EMAIL = 'support@sunimori.com'
DEFAULT_LANGUAGE = 'en'

# The language menu, shared by every Sunimori site: code, native name and short code,
# in menu order. English is the default. Arabic is written right to left.
LANGUAGES = [
    ('en', 'English', 'EN'),
    ('zh-Hans', '简体中文', '简中'),
    ('zh-Hant', '繁體中文', '繁中'),
    ('ja', '日本語', 'JA'),
    ('ko', '한국어', 'KO'),
    ('es', 'Español', 'ES'),
    ('fr', 'Français', 'FR'),
    ('de', 'Deutsch', 'DE'),
    ('pt-BR', 'Português (Brasil)', 'PT'),
    ('it', 'Italiano', 'IT'),
    ('ru', 'Русский', 'RU'),
    ('ar', 'العربية', 'AR'),
]
RTL_LANGUAGES = {'ar'}
# The game itself ships in 11 languages: all of the website's except Arabic.
# The support page lists these (copy key a7).
GAME_LANGUAGES = [language for language in LANGUAGES if language[0] != 'ar']

# The App Store page, without a storefront so each visitor lands in their own.
# Released 30 November 2026. With this set, the home page badges are download
# links; set it back to None to show the "coming soon" pill again.
STORE_URL = 'https://apps.apple.com/app/id6839911751'

# app-ads.txt: the publisher line exactly as the AdMob console gives it.
# Same AdMob account as the studio's other games.
APP_ADS = 'google.com, pub-4828780417963807, DIRECT, f08c47fec0942fa0\n'

# Policy pages the privacy policy links to. check.py allows no other outside URLs.
GOOGLE_PARTNER_SITES = 'https://policies.google.com/technologies/partner-sites'
APPLE_PRIVACY = 'https://www.apple.com/legal/privacy/'

EN = {
    'name': 'Lumipom',
    'title': 'Lumipom — A cozy link-match puzzle with a living pet',
    'description': 'Lumipom is a cozy link-match puzzle for iPhone with a living pet on the board. Link tiles, hatch pets and watch them evolve. Now on the App Store.',
    'skip': 'Skip to content',
    'language': 'Language',
    'nav_game': 'The game',
    'nav_features': 'Features',
    'nav_screens': 'Screenshots',
    'support': 'Support',
    'privacy': 'Privacy',
    'back': 'Back to home',
    'hero_eyebrow': 'A cozy link-match puzzle',
    'hero_pitch': 'Link the tiles, warm the egg, and raise a pet that plays right beside you.',
    'coming': 'Coming soon to the App Store',
    'coming_sub': 'For iPhone',
    'download': 'Download on the App Store',
    'hero_more': 'See what’s inside',
    'intro_label': 'What it is',
    'intro_title': 'A puzzle board with a little life on it',
    'intro_body': 'Lumipom is a cozy link-match puzzle with a living pet on the board. You plan the links, and your pet joins in.',
    'step1_title': 'Link',
    'step1_body': 'Connect two identical tiles with a path of at most two turns to clear them.',
    'step2_title': 'Warm',
    'step2_body': 'Every match warms your egg, feeds your pet and charges its skill.',
    'step3_title': 'Grow',
    'step3_body': 'Your pet moves, casts skills and evolves on its own.',
    'features_label': 'What’s inside',
    'features_title': 'Plenty to link, hatch and collect',
    'f1_title': '100 hand-built levels',
    'f1_body': 'Ten chapters, each with its own twist: ice, flowing water, fireworks, keys, boats and more. A boss waits at the end of every chapter.',
    'f2_title': 'Over 20 pets to hatch',
    'f2_body': 'Each pet has its own passive and skills. It evolves mid-run along three branches: Power, Magic or Glutton.',
    'f3_title': 'Adventure mode',
    'f3_body': 'Six boards in a row, with relics and blessings to pick along the way.',
    'f4_title': 'Local co-op',
    'f4_body': 'Team up with a friend nearby and take on a boss together on the same board.',
    'f5_title': 'Things to collect',
    'f5_body': 'Tile themes, board skins and link styles to collect.',
    'f6_title': 'Play anywhere',
    'f6_body': 'Plays offline. No account. In 11 languages.',
    'shots_label': 'Screenshots',
    'shots_title': 'A peek at the board',
    'shot_alt': 'Lumipom screenshot',
    'free_title': 'Free to play',
    'free_body': 'Lumipom is free to play, with optional in-app purchases (coin packs, cosmetic packs and an Ad-Free Pass) and optional rewarded ads that you choose to watch.',
    'closing_title': 'The egg is ready to hatch',
    'closing_body': 'Lumipom is out now on the App Store for iPhone.',
    'studio': 'A game by Sunimori',
    'icon_alt': 'Lumipom app icon',
    'footer_note': 'A cozy link-match puzzle with a living pet on the board.',
    'not_found': 'This page wandered off',
    'not_found_body': 'We couldn’t find the page you were looking for.',

    'support_title': 'Support',
    'support_intro': 'Quick answers about Lumipom. Can’t find yours? Write to us, we’re happy to help.',
    'q1': 'How do I link tiles?',
    'a1': 'Connect two identical tiles. If a path with at most two turns can join them, both are cleared. Every match warms your egg, feeds your pet and charges its skill.',
    'q2': 'How do hatching and evolving work?',
    'a2': 'Matches warm your egg until it hatches. After that, every match feeds your pet and charges its skill. Your pet moves, casts skills and evolves on its own, mid-run, along one of three branches: Power, Magic or Glutton. There are over 20 pets to hatch, each with its own passive and skills.',
    'q3': 'How does stamina work?',
    'a3': 'You have 5 stamina points, and one comes back every 20 minutes. Starting a level costs one point, and you get it back when you win.',
    'q4': 'How do I restore my purchases?',
    'a4': 'Open the coin shop and tap Restore Purchases. Purchases are tied to your Apple Account, so use the same one you bought them with.',
    'q5': 'Local co-op can’t find my friend. What should I check?',
    'a5': 'Make sure both devices are on the same Wi-Fi network or have Bluetooth turned on, and keep them close together. When iOS asks, allow Lumipom to use the local network. If you declined earlier, you can allow it in the Settings app on your iPhone.',
    'q6': 'Where is my progress saved? Does it sync?',
    'a6': 'Your progress is saved on your device, with no account needed. If you use iCloud, a small save record (progress, coins and owned items) syncs between your own devices.',
    'q7': 'How do I change the language?',
    'a7': 'Open the rules and settings sheet in the game and pick a language. Lumipom is available in 11 languages:',
    'q8': 'Where can I get Lumipom, and what does it cost?',
    'a8': 'Lumipom is available now on the App Store for iPhone. It is free to play, with optional in-app purchases (coin packs, cosmetic packs and an Ad-Free Pass) and optional rewarded ads that you choose to watch.',
    'contact_title': 'Still stuck?',
    'contact_body': 'Write to us and tell us what happened. Your device model and iOS version help us help you faster.',

    'privacy_title': 'Privacy Policy',
    'updated': 'Effective date: 27 November 2026',
    'privacy_intro': 'Lumipom is a game by Sunimori. This page explains what happens to your data when you play the game or visit this website.',
    'p1_title': 'No account, saved on your device',
    'p1_body': 'Lumipom has no account and no sign-up. Your game progress is stored on your device.',
    'p2_title': 'iCloud sync',
    'p2_body': 'If you use iCloud, a small save record (progress, coins and owned items) is synced between your own devices through Apple’s iCloud key-value storage. Sunimori cannot read it.',
    'p3_title': 'Purchases',
    'p3_body': 'Purchases are processed by Apple. Sunimori receives no payment details.',
    'apple_privacy': 'Apple Privacy Policy',
    'p4_title': 'Local co-op',
    'p4_body': 'Local co-op connects two nearby devices directly over the local network or Bluetooth. A device nickname and the game state are exchanged between those two devices only. There is no game server and no chat.',
    'p5_title': 'Rewarded ads',
    'p5_body': 'Rewarded ads are optional and are shown only when you choose to watch one. They are served by Google AdMob. Google may collect device identifiers (the advertising identifier only if you allow tracking in the system prompt), your IP address and ad interaction data.',
    'p5_body2': 'You can refuse tracking and still play, and the Ad-Free Pass removes the need to watch ads.',
    'google_privacy': 'How Google uses information from sites or apps that use our services',
    'p6_title': 'Analytics and diagnostics',
    'p6_body': 'Sunimori runs no analytics, no play logging and no crash-reporting service of its own. Apple may share aggregated, anonymous usage and crash statistics with Sunimori if you have opted in to sharing with developers.',
    'p7_title': 'Children',
    'p7_body': 'Lumipom is for a general audience and is not directed at children under 13. Sunimori does not knowingly collect personal data from children.',
    'p8_title': 'This website',
    'p8_body': 'This website is made of static pages hosted on GitHub Pages, which logs IP addresses as any web host does. It uses no cookies and no analytics, and it loads no fonts or scripts from other domains. Your language choice is kept in your browser’s local storage only.',
    'p9_title': 'Contact',
    'p9_body': 'Questions about this policy or your data? Write to us:',
}

ZH_HANS = {
    'name': '团团连',
    'title': '团团连 Lumipom — 棋盘上有只活宠物的治愈连连看',
    'description': '团团连（Lumipom）是一款 iPhone 上的治愈系连连看，棋盘上住着一只会动的宠物。连图块、孵宠物，看它一路进化。现已登陆 App Store。',
    'skip': '跳至正文',
    'language': '语言',
    'nav_game': '游戏介绍',
    'nav_features': '特色',
    'nav_screens': '截图',
    'support': '支持',
    'privacy': '隐私',
    'back': '返回首页',
    'hero_eyebrow': 'Lumipom · 治愈系连连看',
    'hero_pitch': '连一连图块，暖一暖蛋，养一只陪你一起玩的小宠物。',
    'coming': '即将登陆 App Store',
    'coming_sub': '适用于 iPhone',
    'download': '在 App Store 下载',
    'hero_more': '看看里面有什么',
    'intro_label': '这是什么',
    'intro_title': '一块有小生命的棋盘',
    'intro_body': '团团连是一款治愈系连连看，棋盘上住着一只活生生的宠物。你来琢磨怎么连，它也会一起出力。',
    'step1_title': '连',
    'step1_body': '用拐弯不超过两次的路线，把两个相同的图块连起来消除。',
    'step2_title': '暖',
    'step2_body': '每次消除都会给蛋加温、喂饱宠物，并为它的技能充能。',
    'step3_title': '长',
    'step3_body': '宠物会自己走动、放技能、进化。',
    'features_label': '游戏内容',
    'features_title': '可以连、可以孵、可以收集的，都不少',
    'f1_title': '100 个手工打造的关卡',
    'f1_body': '10 个章节，各有各的花样：冰块、流水、烟花、钥匙、小船……每章最后都有一个 Boss 等着你。',
    'f2_title': '20 多只宠物等你孵化',
    'f2_body': '每只宠物都有自己的被动和技能，还会在对局中沿力量、魔法、贪吃三条路线进化。',
    'f3_title': '冒险模式',
    'f3_body': '连闯六盘，途中挑选遗物和祝福。',
    'f4_title': '本地双人合作',
    'f4_body': '和身边的朋友组队，在同一块棋盘上一起挑战 Boss。',
    'f5_title': '收集装扮',
    'f5_body': '图块主题、棋盘皮肤、连线样式，都可以慢慢收集。',
    'f6_title': '随时随地玩',
    'f6_body': '可离线游玩。无需账号。支持 11 种语言。',
    'shots_label': '游戏截图',
    'shots_title': '先看一眼棋盘',
    'shot_alt': '团团连游戏截图',
    'free_title': '免费游玩',
    'free_body': '团团连可免费游玩，提供可选的 App 内购买（金币包、装扮包和免广告通行证），以及由你自己决定是否观看的激励广告。',
    'closing_title': '蛋已经暖好了',
    'closing_body': '团团连现已登陆 App Store，适用于 iPhone。',
    'studio': 'Sunimori 出品',
    'icon_alt': '团团连 App 图标',
    'footer_note': '棋盘上有只活宠物的治愈系连连看。',
    'not_found': '这一页走丢了',
    'not_found_body': '没有找到你要访问的页面。',

    'support_title': '帮助与支持',
    'support_intro': '这里整理了团团连的常见问题。没找到答案？写信给我们，我们很乐意帮忙。',
    'q1': '怎么连线消除？',
    'a1': '把两个相同的图块连起来：只要连接路线的拐弯不超过两次，它们就会一起消除。每次消除都会给蛋加温、喂饱宠物，并为它的技能充能。',
    'q2': '孵化和进化是怎么回事？',
    'a2': '消除会给蛋加温，直到孵出宠物。之后每次消除都会喂养宠物并为技能充能。宠物会自己走动、放技能，并在对局中沿力量、魔法、贪吃三条路线之一进化。可孵化的宠物有 20 多只，各有自己的被动和技能。',
    'q3': '体力是怎么算的？',
    'a3': '体力共 5 点，每 20 分钟恢复 1 点。开始一关消耗 1 点，过关后会返还。',
    'q4': '怎么恢复购买？',
    'a4': '打开金币商店，点“恢复购买”。购买项目与你的 Apple 账户绑定，请使用购买时的同一个账户。',
    'q5': '本地合作找不到朋友的设备，该检查什么？',
    'a5': '请确认两台设备连着同一个 Wi-Fi，或者都打开了蓝牙，并且离得近一些。系统询问时，请允许团团连使用本地网络；如果之前拒绝过，可以在 iPhone 的“设置”App 里允许。',
    'q6': '进度保存在哪里？会同步吗？',
    'a6': '进度保存在你的设备上，不需要账号。如果你使用 iCloud，一小份存档记录（进度、金币和已拥有的物品）会在你自己的设备之间同步。',
    'q7': '怎么切换语言？',
    'a7': '在游戏里打开“规则与设置”面板，选择语言即可。团团连支持 11 种语言：',
    'q8': '在哪里下载团团连？要花钱吗？',
    'a8': '团团连现已登陆 App Store，适用于 iPhone。游戏可免费游玩，提供可选的 App 内购买（金币包、装扮包和免广告通行证），以及由你自己决定是否观看的激励广告。',
    'contact_title': '还没解决？',
    'contact_body': '写信告诉我们遇到了什么情况。附上设备型号和 iOS 版本，我们能更快帮到你。',

    'privacy_title': '隐私政策',
    'updated': '生效日期：2026 年 11 月 27 日',
    'privacy_intro': '团团连（Lumipom）是 Sunimori 制作的游戏。本页说明你在玩游戏或访问本网站时，你的数据会被如何处理。',
    'p1_title': '无需账号，保存在本机',
    'p1_body': '团团连没有账号，也不需要注册。游戏进度保存在你的设备上。',
    'p2_title': 'iCloud 同步',
    'p2_body': '如果你使用 iCloud，一小份存档记录（进度、金币和已拥有的物品）会通过 Apple 的 iCloud 键值存储在你自己的设备之间同步。Sunimori 无法读取它。',
    'p3_title': '购买',
    'p3_body': '购买由 Apple 处理。Sunimori 不会收到任何支付信息。',
    'apple_privacy': 'Apple 隐私政策',
    'p4_title': '本地合作',
    'p4_body': '本地合作通过本地网络或蓝牙，让两台附近的设备直接相连。设备昵称和游戏状态只在这两台设备之间交换。没有游戏服务器，也没有聊天功能。',
    'p5_title': '激励广告',
    'p5_body': '激励广告是可选的，只有在你选择观看时才会展示。广告由 Google AdMob 提供。Google 可能会收集设备标识符（其中广告标识符仅在你于系统弹窗中允许跟踪时才会收集）、你的 IP 地址和广告互动数据。',
    'p5_body2': '你可以拒绝跟踪，游戏照样能玩；有了免广告通行证，就不需要再观看广告。',
    'google_privacy': 'Google 如何使用来自使用我们服务的网站或应用的信息',
    'p6_title': '统计与诊断',
    'p6_body': 'Sunimori 没有运行任何自己的统计分析、游玩记录或崩溃报告服务。如果你已选择与开发者共享，Apple 可能会向 Sunimori 提供汇总且匿名的使用和崩溃统计数据。',
    'p7_title': '儿童',
    'p7_body': '团团连面向一般受众，并非针对 13 岁以下的儿童。Sunimori 不会在知情的情况下收集儿童的个人数据。',
    'p8_title': '关于本网站',
    'p8_body': '本网站由托管在 GitHub Pages 上的静态页面组成；和任何网站托管服务一样，GitHub Pages 会记录 IP 地址。网站不使用 Cookie，不做统计分析，也不会从其他域名加载字体或脚本。你选择的语言只保存在浏览器的本地存储中。',
    'p9_title': '联系我们',
    'p9_body': '对本政策或你的数据有疑问？请写信给我们：',
}

from extra_locales import EXTRA  # noqa: E402

COPY = {'en': EN, 'zh-Hans': ZH_HANS, **EXTRA}

_codes = [code for code, _, _ in LANGUAGES]
assert set(COPY) == set(_codes) and len(_codes) == 12, 'COPY and LANGUAGES must list the same 12 languages'
for _code in _codes:
    _missing = EN.keys() - COPY[_code].keys()
    _extra = COPY[_code].keys() - EN.keys()
    assert not _missing and not _extra, (_code, sorted(_missing), sorted(_extra))
