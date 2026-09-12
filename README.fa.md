# عامل‌های ACP برای Hermes

[English](README.md)

این مخزن مجموعه‌ای مستقل و غیررسمی از افزونه‌های model-provider برای
[Hermes Agent](https://github.com/NousResearch/hermes-agent) است. ارتباط فقط
از مسیر مستند ACP روی stdin/stdout انجام می‌شود. ورود، نگهداری اعتبارنامه،
سیاست حساب و ارسال درخواست مدل همگی بر عهدهٔ CLI رسمی یا adapter مستند همان
سرویس باقی می‌مانند.

افزونه‌ها کوکی مرورگر یا فایل اعتبارنامه را نمی‌خوانند، توکن OAuth را منتقل
نمی‌کنند و محدودیت اشتراک، پرداخت، سهمیه یا منطقه را دور نمی‌زنند.

## سازگاری

نسخهٔ ۲ بر seam رسمی افزونهٔ مستقل که اکنون روی `main` رسمی Hermes وجود دارد
و در
[Hermes Agent #101456](https://github.com/NousResearch/hermes-agent/pull/101456)
مستند شده تکیه دارد:

- متد `ProviderProfile.create_client()` کلاینت ACP را می‌سازد؛
- مقدار `auth_type="external_process"` مسیر subprocess را فعال می‌کند؛
- فرمان و آرگومان‌ها در خود profile تعریف می‌شوند؛
- افزونه از مسیر `$HERMES_HOME/plugins/model-providers/` بدون patch هسته کشف
  می‌شود.

این نسخه دیگر به PR بسته‌شدهٔ
[#68222](https://github.com/NousResearch/hermes-agent/pull/68222) وابسته نیست.
Hermes باید دست‌کم commitهای `1131b2285` و `1bd0b8ed4` را داشته باشد. تا زمانی
که انتشار رسمی شامل این commitها شناسایی نشده، در این مستند شمارهٔ نسخه‌ای
ادعا نمی‌شود.

## providerهای موجود

| Provider | فرمان | مالک احراز هویت | سطح تأیید |
|---|---|---|---|
| `claude-acp` | `claude-agent-acp` | Claude Code / adapter | کشف افزونه، resolution و ساخت client روی main فعلی پاس است؛ inference زنده ادعا نمی‌شود |
| `codex-acp` | `codex-acp` | Codex CLI / adapter | integration محلی پاس است؛ E2E کامل ابزارها ادعا نمی‌شود |
| `gemini-acp` | [`gemini --acp`](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/acp-mode.md) | Gemini CLI | تست اتصال ACP پاس است؛ درخواست واقعی حساب شخصی در آزمون ۱۲ سپتامبر ۲۰۲۶ رد شد؛ توضیح پایین را بخوانید |
| `qwen-acp` | [`qwen --acp`](https://github.com/QwenLM/qwen-code/blob/main/docs/users/integration-jetbrains.md) | Qwen Code | قرارداد رسمی و تست integration پاس است؛ Qwen OAuth قدیمی متوقف شده است |
| `kimi-acp` | [`kimi acp`](https://github.com/MoonshotAI/kimi-code/blob/main/docs/en/reference/kimi-command.md) | Kimi Code CLI | قرارداد رسمی و تست integration پاس است؛ inference زنده ادعا نمی‌شود |
| `grok-acp` | [`grok agent stdio`](https://docs.x.ai/build/cli/reference) | Grok Build | قرارداد رسمی و تست integration پاس است؛ inference زنده ادعا نمی‌شود |
| `copilot-acp` | `copilot --acp --stdio` | GitHub Copilot CLI | فقط نسخهٔ مرجع؛ Hermes فعلی این provider را در هسته دارد |

ابر DeepSeek به API key نیاز دارد؛ اما مدل‌های open-weight از DeepSeek و Qwen
از مسیر بومی مدل محلی Hermes و با LM Studio، Ollama یا یک سرور محلی
OpenAI-compatible قابل استفاده‌اند. Inflection Pi اضافه نشده، چون رابط رسمی
توسعه‌دهندهٔ آن key می‌خواهد و مسیر اشتراکی ACP/CLI برای Pi تأیید نشده است.
نام «Pi Coding Agent» در رجیستری‌های ACP به یک coding agent متفاوت اشاره دارد،
نه دستیار Pi شرکت Inflection.

## ماتریس مسیرهای بدون API key

| سرویس درخواستی | مسیر رسمی مناسب Hermes | وضعیت |
|---|---|---|
| Claude | ورود Claude Code با Pro/Max و adapter نگهداری‌شده | افزونه موجود؛ login و inference باید در runtime آزموده شود |
| Codex | ورود اشتراک ChatGPT از مسیر Codex App Server و `codex-acp` | افزونه موجود؛ login و inference باید در runtime آزموده شود |
| Gemini | فقط ترکیب حساب و نسخهٔ CLI که هنوز مورد پذیرش گوگل است؛ دسترسی شخصی AI Pro تأیید نشده | افزونه برای محیط‌های سازگار حفظ شده؛ تضمین استفاده از اشتراک شخصی نیست |
| Qwen | مدل open-weight روی سرور محلی | از مسیر بومی مدل محلی Hermes استفاده شود |
| Kimi | ورود device-code رسمی Kimi Code | افزونه موجود |
| Copilot | OAuth رسمی GitHub Copilot | داخل Hermes موجود؛ نسخهٔ مرجع این repo پیش‌فرض نصب نمی‌شود |
| DeepSeek | مدل open-weight روی سرور محلی | از مسیر بومی مدل محلی Hermes استفاده شود |
| Grok | ورود مرورگر یا device-code در Grok Build و ACP رسمی | افزونهٔ `grok-acp` موجود |
| Inflection Pi | مسیر بدون key تأیید نشد | افزونه ندارد |

## سازگاری حساب Gemini — ۱۲ سپتامبر ۲۰۲۶

در آزمون واقعی، تأیید حساب گوگل موفق بود، اما Gemini CLI نسخهٔ ۰٫۵۶٫۰ استفاده
از حساب شخصی را با پیام `This client is no longer supported for Gemini Code Assist
for individuals` رد کرد و مهاجرت به Antigravity را پیشنهاد داد. بنابراین ورود
موفق و تست اتصال ACP به معنی کارکرد درخواست مدل با اشتراک شخصی Google AI Pro
نیست. پیش از انتخاب افزونه، کارکرد CLI رسمی با حساب خود را بررسی کنید؛ نصب
این افزونه خطای عدم پشتیبانی حساب را رفع نمی‌کند.

Antigravity CLI رسمی نسخهٔ ۱٫۲٫۱ در یک آزمون جداگانهٔ محلی پاسخ واقعی داد، اما
رابط headless آن با ACP متفاوت است و این مخزن پل Antigravity به ACP ارائه
نمی‌کند. فرمان `agy` را جایگزین `gemini --acp` نکنید؛ انتقال توکن OAuth راه‌حل
این تفاوت نیست. آزمون محلی نیز استفاده از مدل مشخص Pro در هرمس را ثابت نمی‌کند.

## نصب

Linux و macOS:

```bash
git clone https://github.com/mvdbastos/hermes-acp-agents.git
cd hermes-acp-agents
./install.sh
```

PowerShell:

```powershell
git clone https://github.com/mvdbastos/hermes-acp-agents.git
Set-Location hermes-acp-agents
./install.ps1
```

نصب‌کننده به‌طور پیش‌فرض `copilot-acp` را کپی نمی‌کند، چون Hermes آن را دارد.
مقصد موجود نیز هرگز overwrite نمی‌شود. پس از نصب Hermes را restart و کشف
افزونه‌ها را بررسی کنید:

```bash
hermes doctor
```

CLI رسمی هر سرویس باید جداگانه نصب و در همان CLI وارد حساب شود. نمونه:

```bash
npm install -g @google/gemini-cli
gemini

npm install -g @qwen-code/qwen-code@latest
qwen

# Grok Build را طبق https://docs.x.ai/build/overview نصب کنید، سپس روی سرور:
grok login --device-auth

# Kimi Code CLI را طبق https://code.kimi.com/ نصب کنید، سپس:
kimi login
```

استفاده:

```bash
hermes --provider gemini-acp --model gemini-acp -z "سلام"
```

یا در تنظیمات:

```yaml
model:
  provider: gemini-acp
  default: gemini-acp
```

## override فرمان‌ها

| Provider | فرمان | آرگومان |
|---|---|---|
| Claude | `HERMES_CLAUDE_ACP_COMMAND` | `HERMES_CLAUDE_ACP_ARGS` |
| Codex | `HERMES_CODEX_ACP_COMMAND` | `HERMES_CODEX_ACP_ARGS` |
| Gemini | `HERMES_GEMINI_ACP_COMMAND` | `HERMES_GEMINI_ACP_ARGS` |
| Grok | `HERMES_GROK_ACP_COMMAND` | `HERMES_GROK_ACP_ARGS` |
| Kimi | `HERMES_KIMI_ACP_COMMAND` | `HERMES_KIMI_ACP_ARGS` |
| Qwen | `HERMES_QWEN_ACP_COMMAND` | `HERMES_QWEN_ACP_ARGS` |

اعتبارنامه یا توکن را داخل این متغیرها قرار ندهید.

## آزمون

```bash
HERMES_AGENT_PATH=/path/to/hermes-agent \
PYTHONDONTWRITEBYTECODE=1 \
python -m pytest -q
```

تست‌ها هر هفت manifest و profile، کشف out-of-tree، resolution فرمان، ساخت client،
قرارداد دقیق آرگومان‌ها، نبود فیلدهای secret و پاک‌بودن مخزن را بررسی می‌کنند.
موفقیت تست mock یا registration به‌عنوان inference زنده گزارش نمی‌شود.

برای preflight آفلاین که provider را اجرا نمی‌کند و وضعیت login را نمی‌خواند:

```bash
python check_readiness.py --json
python check_readiness.py --require-commands
```

حالت ACP در Gemini CLI صراحتاً برای IDE و ابزارهای توسعه مستند شده است. این
افزونه فقط پردازش رسمی را اجرا و از ACP استفاده می‌کند؛ دادهٔ OAuth را نمایش،
کپی یا بازاستفاده نمی‌کند و مستقیماً سرویس پشت Gemini CLI را فراخوانی نمی‌کند.
این تفکیک با [راهنمای فعلی شرایط Google](https://github.com/google-gemini/gemini-cli/blob/main/docs/resources/tos-privacy.md)
هم‌راستا است.

## مرز امنیتی و حقوقی

موارد زیر پذیرفته نمی‌شوند:

- استخراج cookie یا session و خودکارسازی وب مصرف‌کننده؛
- خواندن یا replay اعتبارنامه و توکن سرویس‌ها؛
- endpoint خصوصی یا پروتکل مهندسی معکوس‌شده؛
- جعل هویت یا header برای تغییر دسته‌بندی صورتحساب؛
- دورزدن پرداخت، سهمیه، اشتراک یا محدودیت منطقه‌ای.

## مجوز

MIT؛ فایل [LICENSE](LICENSE) را ببینید.
