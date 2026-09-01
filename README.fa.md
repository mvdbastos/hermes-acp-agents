# عامل‌های ACP برای Hermes

[English](README.md)

این مخزن، افزونه‌های مستقل backend برای Hermes Agent را نگه می‌دارد تا
Hermes بتواند فقط از مسیر رسمی ACP با CLIهای مدل‌ها ارتباط بگیرد. خود CLI
ورود، نگهداری اعتبارنامه و درخواست مدل را انجام می‌دهد؛ افزونه به کوکی، فایل
اعتبارنامه یا توکن OAuth دست نمی‌زند.

## وضعیت سازگاری

> **مهم:** تا تاریخ ۱ سپتامبر ۲۰۲۶، شاخهٔ `main` رسمی Hermes در commit
> `21b2095d` هنوز `agent/acp_agent_registry.py` را ندارد. زیرساخت عمومی ACP در
> PR باز [#68222](https://github.com/NousResearch/hermes-agent/pull/68222) است.
> بنابراین این افزونه‌ها روی همان PR از نظر ثبت provider و فرمان اجرا تست
> شده‌اند، اما تا زمان ادغام آن seam روی نسخهٔ عادی `main` بارگذاری نمی‌شوند.

## عامل‌های موجود

| Provider | فرمان رسمی/مستند | روش ورود | سطح آزمون |
|---|---|---|---|
| `copilot-acp` | `copilot --acp --stdio` | ورود GitHub Copilot CLI | در هستهٔ Hermes نگهداری می‌شود |
| `claude-acp` | `claude-agent-acp` | ورود Claude Code یا API key | آزمون E2E اعلام‌شده در مخزن اصلی افزونه |
| `codex-acp` | `codex-acp` | ورود Codex CLI یا API key | تا `session/new` و احراز هویت؛ ابزارها هنوز E2E نشده‌اند |
| `gemini-acp` | [`gemini --acp`](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/acp-mode.md) | ورود رسمی Gemini CLI | ثبت افزونه تست شده؛ وجود flag پایدار روی Gemini CLI 0.56.0 تأیید شده؛ inference E2E ادعا نمی‌شود |
| `qwen-acp` | [`qwen --acp`](https://github.com/QwenLM/qwen-code/blob/main/docs/users/integration-jetbrains.md) | `qwen auth` | ثبت افزونه و قرارداد فرمان تست شده؛ E2E زنده ادعا نمی‌شود |
| `kimi-acp` | [`kimi acp`](https://github.com/MoonshotAI/kimi-code/blob/main/docs/en/reference/kimi-command.md) | `kimi login` با device code | ثبت افزونه و قرارداد فرمان تست شده؛ E2E زنده ادعا نمی‌شود |

در این شاخه، کد یا وضعیت آزمون Claude، Codex و Copilot تغییر یا دوباره‌آزمایی
نشده است؛ توضیح آن سه مورد همان وضعیت اعلام‌شده در upstream است.

## نصب

پس از در دسترس بودن Hermes سازگار با #68222:

```bash
git clone https://github.com/mvdbastos/hermes-acp-agents
cd hermes-acp-agents
./install.sh
```

سپس CLI رسمی موردنظر را نصب و با همان CLI وارد شوید. نمونه:

```bash
npm install -g @google/gemini-cli
gemini

npm install -g @qwen-code/qwen-code@latest
qwen auth

# نصب Kimi Code از مستندات رسمی code.kimi.com
kimi login
```

انتخاب provider در Hermes:

```yaml
model:
  provider: "gemini-acp"
  default: "gemini-acp"
```

برای Qwen یا Kimi نام‌های `qwen-acp` و `kimi-acp` را جایگزین کنید.

## مرز امنیتی و حقوقی

فقط integration مستند ACP/CLI پذیرفته می‌شود. موارد زیر عمداً ممنوع و خارج
از این مخزن هستند:

- استخراج کوکی یا session مرورگر و خودکارسازی وب مصرف‌کننده؛
- خواندن اعتبارنامهٔ یک برنامه و تزریق یا replay توکن آن در برنامه‌ای دیگر؛
- استفاده از endpoint خصوصی یا پروتکل مهندسی معکوس‌شده؛
- جعل header یا هویت محصول برای تغییر مسیر صورتحساب؛
- دورزدن پرداخت، سهمیه، محدودیت منطقه‌ای یا شرایط استفاده.

این افزونه‌ها هیچ پلن رایگان یا اشتراکی را گسترش نمی‌دهند و محدودیت‌های حساب
همچنان اعمال می‌شود. برای DeepSeek، Grok/xAI، مدل‌های محلی Qwen/DeepSeek،
LM Studio و OpenCode Free از providerهای بومی خود Hermes استفاده کنید. Pi
در این فهرست نیست، چون integration رسمی و مستند ACP/API برای توسعه‌دهنده
تأیید نشد.

## آزمون

تا پیش از ادغام #68222، مسیر checkout همان PR را بدهید:

```bash
HERMES_AGENT_PATH=/path/to/hermes-agent-pr-68222 \
  PYTHONDONTWRITEBYTECODE=1 \
  python -m pytest -q
```

آزمون‌ها ثبت provider، ثبت ACP agent، فرمان و آرگومان رسمی، گروه نمایش در
Hermes و نبود متغیر محیطی توکن در profileهای subprocess را بررسی می‌کنند.
