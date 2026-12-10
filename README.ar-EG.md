<div align="center">

<img src=".github/assets/banner.png" alt="Instinct × OpenCode integration" width="100%">

# Instinct OpenCode Gateway

[English](README.md) · **العربية (مصري)**

[![Python](https://img.shields.io/badge/python-3.12%20%7C%203.13%20%7C%203.14-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![Docker](https://img.shields.io/badge/docker-ready-2496ED?logo=docker&logoColor=white)](Dockerfile)
[![OpenAI API](https://img.shields.io/badge/API-OpenAI--compatible-412991?logo=openai&logoColor=white)](#الـ-api)
[![OpenCode](https://img.shields.io/badge/OpenCode-2.x-111111)](#ربط-opencode)
[![Tests](https://img.shields.io/badge/tests-91%20passing-2ea44f)](tests)

</div>

<div dir="rtl">

**استخدم بوت [@instinct_telegram_bot](https://t.me/instinct_telegram_bot) على تليجرام كأنه موديل OpenAI جوه [OpenCode](https://opencode.ai)، وكمان يقدر يشغّل أوامر (tool calling).**

[البداية السريعة](#البداية-السريعة) ·
[دليل المبتدئين](#دليل-المبتدئين-خطوة-بخطوة) ·
[بيشتغل إزاي](#بيشتغل-إزاي) ·
[تشغيل الأوامر](#تشغيل-الأوامر-tool-calling) ·
[الإعدادات](#الإعدادات) ·
[حل المشاكل](#حل-المشاكل)

---

OpenCode بيتكلم بلغة OpenAI API، وInstinct بيتكلم تليجرام بس. المشروع ده هو الوسيط
بينهم: بيعمل لوجين على تليجرام كـ **يوزر عادي**، يبعت كل طلب للبوت كرسالة عادية، يستنى
رده، ويرجعه لـ OpenCode من `/v1/chat/completions`، مع streaming وتشغيل أوامر حقيقي من
خلال أداة الـ shell بتاعة OpenCode.

> [!WARNING]
> **استخدام المشروع ده ممكن يؤدي لبان (حظر) حساب تليجرام و/أو حساب Instinct بتاعك.**
>
> المشروع ده proof of concept بيوضح إزاي ممكن تتبني wrapper حوالين أي حاجة تقريبًا
> وتتوصل بالـ AI.
>
> إنت بتستخدم المشروع ده على مسؤوليتك بالكامل. وأنا كمطوّر المشروع مش بتحمل أي مسؤولية
> قانونية أو اجتماعية عن استخدامه أو إساءة استخدامه أو أي نتائج تترتب على ذلك.

## أهم المميزات

- **API زي OpenAI بالظبط**: `GET /v1/models` و `POST /v1/chat/completions` (JSON و SSE).
- **تشغيل أوامر البوت بيقبله**: بنكلم البوت بأسلوب عادي يطلع أمر، والأمر ده يروح لأداة
  `shell` في OpenCode (أو `bash` في النسخ القديمة).
- **فاهم OpenCode**: طلبات عنوان الجلسة والملخص بتتصاغ من جديد عشان البوت يرد عليها،
  والملخص بيتعمل من جلستك الحقيقية مش من شات تليجرام كله.
- **ردود مضمونة**: بيجمّع الردود اللي على كذا رسالة أو اتعدّلت، ويعرف البوت خلّص إمتى،
  ومبيبعتش نفس الطلب مرتين، وبيستنى لو تليجرام طلب تهدئة (flood wait).
- **آمن من الأول**: شغال على جهازك بس (localhost)، بيرفض الطلبات اللي جاية من مواقع تانية،
  فيه توكن اختياري، والبيانات السرية بتتشال في الاتجاهين.
- **Docker جاهز**: image واحدة متثبتة من `uv.lock`، و installer بأمر واحد لـ macOS و Linux
  و Windows.

## البداية السريعة

```bash
git clone https://github.com/SecFathy/instinct-opencode-gateway.git
cd instinct-opencode-gateway
./install.sh                     # Windows: powershell -ExecutionPolicy Bypass -File .\install.ps1
opencode run -m instnict/instnict "list the files here"
```

الـ installer هيسألك على بيانات Telegram API، ويعمل لوجين مرة واحدة بالكود اللي تليجرام
هيبعتهولك، ويشغّل الـ gateway على `http://127.0.0.1:8788/v1`. بعد كده
[ضيفه في OpenCode](#ربط-opencode).

> [!TIP]
> هتجيب `api_id` و `api_hash` من <https://my.telegram.org> ← **API development tools**
> وإنت داخل بالحساب الاحتياطي.

## دليل المبتدئين خطوة بخطوة

مش متعود على الـ terminal؟ امشي على الخطوات دي بالترتيب. هتاخد حوالي 20 دقيقة وبتتعمل
مرة واحدة بس. هتنسخ وتلزق كام أمر، ومش لازم تفهمهم.

### هتحتاج إيه

- كمبيوتر Mac أو Windows أو Linux عليه إنترنت.
- **حساب تليجرام احتياطي**: رقم تاني تقدر تستقبل عليه رسايل تليجرام. متستخدمش حسابك الأساسي.
- حوالي 5 جيجا مساحة فاضية عشان Docker.

### الخطوة 1: جهّز حساب تليجرام

1. ادخل بالحساب الاحتياطي على تطبيق تليجرام في الموبايل أو الكمبيوتر.
2. افتح <https://t.me/instinct_telegram_bot>، دوس **Start**، وابعتله `hello`. استنى
   لحد ما يرد. كده اتأكدنا إن البوت بيرد على الحساب ده.

### الخطوة 2: هات مفاتيح Telegram API

دي اللي هتخلي الـ gateway يعمل لوجين بالحساب الاحتياطي.

1. ادخل على <https://my.telegram.org> واكتب رقم الحساب الاحتياطي بكود الدولة
   (مثلاً `+201234567890`).
2. تليجرام هيبعتلك كود **جوه تطبيق تليجرام** (مش SMS). اكتبه.
3. دوس على **API development tools**.
4. املا الفورم: أي **App title** (مثلاً `My Gateway`)، وأي **Short name** (مثلاً
   `mygateway`)، واختار **Desktop** في الـ platform. ودوس **Create application**.
5. سيب الصفحة دي مفتوحة. هتحتاج **App api_id** (رقم) و **App api_hash** (حروف وأرقام
   كتير) في الخطوة 5.

> [!WARNING]
> الـ `api_hash` ده زي الباسورد بالظبط. متديهوش لحد ومتنشرهوش في أي حتة.

### الخطوة 3: نزّل Docker Desktop

Docker هو اللي بيشغّل الـ gateway في الخلفية.

1. نزّل Docker Desktop من <https://www.docker.com/products/docker-desktop/> وسطّبه زي أي
   برنامج.
2. افتح Docker Desktop واستنى لحد ما يكتب **Engine running** (تحت على الشمال). على
   Windows ممكن يطلب يسطّب WSL أو يعمل ريستارت: وافق.

### الخطوة 4: نزّل المشروع

1. فوق في صفحة المشروع على GitHub، دوس على الزرار الأخضر **Code** وبعدين
   **Download ZIP**.
2. فك الضغط في فولدر تعرف توصله تاني، زي **Documents**. هيبقى عندك فولدر اسمه
   `instinct-opencode-gateway-main`.

### الخطوة 5: شغّل الـ installer

1. افتح terminal **جوه الفولدر ده**:
   - **Mac**: افتح برنامج **Terminal**، اكتب `cd ` (وبعدها مسافة)، اسحب الفولدر وارميه جوه
     الـ Terminal، ودوس **Enter**.
   - **Windows**: افتح الفولدر، كليك يمين في أي حتة فاضية، واختار **Open in Terminal**.
2. الزق الأمر بتاع جهازك ودوس **Enter**:

   | الجهاز | الأمر |
   |---|---|
   | Mac / Linux | `bash install.sh` |
   | Windows | `powershell -ExecutionPolicy Bypass -File .\install.ps1` |

3. جاوب على الأسئلة:

   | هيسأل | تكتب |
   |---|---|
   | `API ID` | رقم الـ **api_id** من الخطوة 2 |
   | `API HASH` | الـ **api_hash** من الخطوة 2 |
   | `Phone` | رقم الحساب الاحتياطي بالـ `+` وكود الدولة |
   | `Bot username` | دوس **Enter** بس |

4. استنى وهو بيبني. أول مرة بتاخد كام دقيقة.
5. لما يكتب **Enter the Telegram login code**، افتح تليجرام: هتلاقي رسالة من **Telegram**
   فيها كود من 5 أرقام. اكتبه ودوس **Enter**. لو الحساب عليه باسورد تأكيد بخطوتين،
   هيطلبه بعدها.
6. الخطوة دي خلصت لما تشوف **✔ Gateway is live**.

### الخطوة 6: نزّل OpenCode

OpenCode هو مساعد البرمجة اللي هيستخدم البوت. في نفس الـ terminal:

| الجهاز | الأمر |
|---|---|
| Mac / Linux | `curl -fsSL https://opencode.ai/v2/install \| bash` |
| Windows | سطّب Node.js LTS من <https://nodejs.org>، وبعدين `npm i -g @opencode/cli@latest` |

اقفل الـ terminal وافتح واحد جديد بعدها عشان أمر `opencode` يشتغل.

### الخطوة 7: اربط OpenCode بالـ gateway

1. افتح ملف إعدادات OpenCode في محرر نصوص:
   - **Mac**: في الـ terminal شغّل
     `mkdir -p ~/.config/opencode && touch ~/.config/opencode/opencode.json && open -e ~/.config/opencode/opencode.json`
   - **Windows**: في الـ terminal شغّل
     `mkdir $HOME\.config\opencode -Force; notepad $HOME\.config\opencode\opencode.json`
     ودوس **Yes** لو Notepad سألك يعمل الملف.
2. لو الملف **فاضي**، الزق فيه ده واعمل save واقفله:

</div>

```json
{
  "$schema": "https://opencode.ai/config.json",
  "model": "instnict/instnict",
  "provider": {
    "instnict": {
      "npm": "@ai-sdk/openai-compatible",
      "name": "Instinct (Telegram)",
      "options": {
        "baseURL": "http://127.0.0.1:8788/v1",
        "apiKey": "local",
        "timeout": 190000
      },
      "models": {
        "instnict": {
          "name": "Instinct",
          "limit": { "context": 200000, "output": 8192 },
          "capabilities": { "tools": true, "input": ["text"], "output": ["text"] }
        }
      }
    }
  },
  "permissions": [{ "action": "shell", "resource": "*", "effect": "ask" }]
}
```

<div dir="rtl">

لو الملف **فيه كلام أصلاً**، خلّي حد فاهم JSON يضيف جزء `"instnict": { … }` جوه
`"provider"` اللي موجود، ويضيف سطر `"permissions"`. لو لزقت البلوك كله فوق ملف فيه كلام
هيبوظ.

سطر `"model"` بيخلّي Instinct هو الموديل الأساسي، وسطر `"permissions"` بيخلّي OpenCode
يسألك قبل ما يشغّل أي أمر.

### الخطوة 8: جرّب

1. اعمل فولدر تجربة فاضي وافتح فيه terminal (زي الخطوة 5).
2. اكتب `opencode` ودوس **Enter**. OpenCode هيفتح جوه الـ terminal وهو شغال بـ Instinct.
3. اكتب `Create a file hello.txt that says hi` ودوس **Enter**.
4. OpenCode هيوريك الأمر اللي البوت عايز يشغّله (زي `echo 'hi' > hello.txt`) و**هيسألك
   الأول**. وافق، وهتلاقي `hello.txt` ظهر في الفولدر. كل خطوة بتاخد حوالي 5 ثواني.

> [!CAUTION]
> البوت هو اللي بيختار الأوامر اللي هتشتغل على جهازك. اقرا كل أمر قبل ما توافق عليه،
> واستخدم OpenCode بس في فولدرات مفيهاش حاجة خاصة.

### الاستخدام اليومي

- **لازم Docker Desktop يكون شغال.** ساعتها الـ gateway بيشتغل لوحده، حتى بعد ريستارت.
- عشان توقف أو تشغّل الـ gateway، افتح terminal في فولدر المشروع:

  | | Mac / Linux | Windows |
  |---|---|---|
  | إيقاف | `bash docker.sh down` | `.\docker.ps1 down` |
  | تشغيل | `bash docker.sh up` | `.\docker.ps1 up` |
  | اتأكد إنه شغال | `bash docker.sh test` | `.\docker.ps1 test` |

### لو حصلت مشكلة

| اللي ظاهرلك | تعمل إيه |
|---|---|
| `permission denied` وإنت بتشغّل ملف `.sh` | اكتب `bash ` قبله، زي `bash install.sh`. |
| `Docker daemon is not running` | افتح Docker Desktop واستنى **Engine running**، وشغّل الـ installer تاني. |
| `command not found: opencode` | اقفل الـ terminal وافتح واحد جديد وجرّب تاني. |
| كود اللوجين اترفض | الأكواد بتخلص بسرعة. شغّل الـ installer تاني عشان ييجي كود جديد. |
| OpenCode يستنى وبعدين يطلع error | البوت سكت. ابعتله رسالة قصيرة من تطبيق تليجرام، استنى يرد، وجرّب تاني. |
| OpenCode مش قادر يتصل | شغّل `bash docker.sh status` (Windows: `.\docker.ps1 status`). لو فشل، شغّل `bash docker.sh up`. |

## بيشتغل إزاي

1. OpenCode يبعت الطلب للـ gateway (ومعاه الأدوات المتاحة).
2. الـ gateway يشيل التعليمات الزيادة، ويعيد صياغة طلب العنوان، ويبني ملخص الضغط من
   المحادثة نفسها، ويحط الطلب في
   أسلوب "قولّي الأمر الجاي"، ويشيل أي بيانات سرية.
3. يبعته للبوت من حسابك على تليجرام، طلب واحد في المرة وبهدوء.
4. يجمّع رد البوت (حتى لو على كذا رسالة أو اتعدّل) لحد ما البوت يسكت.
5. لو الرد أمر `{"command": …}` يرجّعه لـ OpenCode كـ tool call، ولو كلام عادي يرجّعه
   كإجابة نهائية.
6. OpenCode يشغّل الأمر ويبعت نتيجته في الخطوة اللي بعدها.

الطلبات بتمشي واحد ورا التاني لأن شات تليجرام واحد مينفعش يرد على طلبين في نفس الوقت.

## تشغيل الأوامر tool calling

البوت بيرفض الأساليب بتاعة الـ agents (قوايم أدوات و `{"tool": …}`)، بس بيرد عادي لو
طلبت منه أمر بأسلوب كلام. فالـ gateway بيستخدم الصيغة اللي بتشتغل بس:

</div>

```text
I run shell commands on my machine; you tell me the next one.
Reply with JSON only: {"command":"<shell command>"}
If the task is done, reply with the final answer as plain text.

Last output:
[shell] …previous tool output…

Task: …your request…
```

<div dir="rtl">

الـ `{"command":"…"}` اللي البوت بيرد بيه بيتحول لطلب لأداة الـ shell في OpenCode
(`shell` في OpenCode 2.x و `bash` في القديم)، فالقراية والكتابة والتعديل والـ pipelines كلها
شغالة. ولو البوت رد بكلام عادي يبقى ده الرد النهائي.

لو OpenCode مش مدّي أداة shell، الأوامر البسيطة بتاعة القراية بس بتتحول لأدوات الملفات
(`ls` ← `read`، `grep` ← `grep`، `find` ← `glob`)، وأي حاجة تانية **مبتتنفذش**.

> [!CAUTION]
> مع أداة الـ shell، بوت تبع طرف تالت هو اللي بيختار الأوامر اللي بتشتغل على جهازك، ونتيجتها
> بترجعله على تليجرام. خلّي OpenCode يسألك قبل الأوامر ([مثال](#ربط-opencode))، واشتغل في
> فولدر مفيهوش حاجة حساسة.

### البوت بيقبل إيه وبيرفض إيه

النتايج دي من اختبارات حقيقية على البوت (ديسمبر 2026، OpenCode 2.4.6):

| نوع الطلب | النتيجة |
|---|---|
| أسلوب `{"command": …}` بالكلام (اللي الـ gateway بيستخدمه) | ✅ 9 من 9 مهام: ملفات، بحث، كتابة، git، مسح، pip، curl، ports، إجابة نهائية |
| نتيجة أوامر طويلة (لحد ~3,100 حرف)، أسماء فولدرات حساسة، سطور `KEY=`، عربي | ✅ رد |
| نفس الطلب مرتين ورا بعض بـ 3 ثواني | ✅ رد على الاتنين |
| عنوان وملخص OpenCode **بعد ما الـ gateway يعيد صياغتهم** | ✅ رد (5–7 ثواني) |
| مهمة كاملة في OpenCode (يعمل ملف وبعدين يعد الملفات) | ✅ `echo … > notes.md` ← `ls -1` ← إجابة صح |
| `[tool protocol]` وقوايم أدوات و `{"tool": …}` | ❌ تجاهل أو رفض: *"I don't put tool commands in chat as text"* |
| صيغة OpenCode الأصلية `You MUST summarize … <template>` و `Reply with only the title` | ❌ تجاهل، وعشان كده الـ gateway بيعيد صياغتهم |

## التسطيب

- **Mac / Linux**: `./install.sh`
- **Windows**: `powershell -ExecutionPolicy Bypass -File .\install.ps1`. لو مكانش بيقبل
  الكود، اكتب الكود في ملف `state\otp.txt` (وباسورد الخطوتين في `state\password.txt`).
- **يدوي بـ Docker**: انسخ `.env.example` لـ `.env` واملا البيانات، وبعدين
  `./docker.sh build` و `./docker.sh login` و `./docker.sh up`.
- **من غير Docker** (Python 3.12–3.14 و [uv](https://docs.astral.sh/uv/)): `uv sync`
  وبعدين `./run.sh login` و `./run.sh`.

### لوجين من جديد

</div>

```bash
docker compose stop gateway
mv state/instnict.session state/instnict.session.bak
./docker.sh login && ./docker.sh up
```

<div dir="rtl">

## ربط OpenCode

ضيف الإعدادات اللي في [الخطوة 7](#الخطوة-7-اربط-opencode-بالـ-gateway) لملف
`~/.config/opencode/opencode.json`، وبعدين:

</div>

```bash
opencode run -m instnict/instnict "hello"
opencode                    # or pick "instnict" in the model picker
```

<div dir="rtl">

> [!NOTE]
> مبقاش محتاج تحط `agent.title` و `agent.summary` على موديل تاني: الـ gateway بيعيد صياغة
> طلب العنوان، وبيبني ملخص الضغط من المحادثة نفسها. سيبهم لو عايز تستخدم موديل تاني
> ليهم.

## الـ API

| Method | Path | الوصف |
|---|---|---|
| `GET` | `/health` | الحالة والعدادات (من غير توكن، للـ healthcheck) |
| `GET` | `/v1/models` | بيعرض `instnict` |
| `POST` | `/v1/chat/completions` | JSON أو SSE، وبيدعم `tools` |
| `GET` | `/debug/chat?limit=10` | آخر رسايل في شات البوت (أقصى حاجة 100) |
| `GET` | `/debug/history?limit=10` | آخر الطلبات والردود بالتوقيت (من غير بيانات سرية) |
| `POST` | `/debug/send` | يبعت كلام للبوت من غير ما يستنى |
| `POST` | `/admin/reset` | يبعت `RESET_COMMAND` ويمسح الكاش |

كل الـ endpoints ما عدا `/health` محتاجة `Authorization: Bearer <GATEWAY_TOKEN>` لو حاطط
توكن. وطلبات الـ `POST` لازم تكون `Content-Type: application/json`.

## الإعدادات

بتتحط في ملف `.env`.

| المتغير | الافتراضي | بيعمل إيه |
|---|---|---|
| `TG_API_ID` / `TG_API_HASH` | — | بيانات تطبيق تليجرام |
| `TG_PHONE` | — | رقم الحساب بكود الدولة |
| `TG_BOT` | `@instinct_telegram_bot` | البوت |
| `TOOLS_MODE` | `off` | `auto` بيشغّل تشغيل الأوامر (`.env.example` حاطه `auto`) |
| `TOOLS_ALLOWLIST` | `bash,shell,read,write,edit,glob,grep,list` | الأدوات المسموح للبوت يستخدمها |
| `GATEWAY_TOKEN` | فاضي | يطلب `Authorization: Bearer <token>` |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1,[::1]` | أسماء الـ Host المقبولة؛ ضيف اسم جهازك لو فاتحه على الشبكة، و `*` بيقفلها |
| `HOST` / `PORT` | `127.0.0.1` / `8788` | العنوان والبورت |
| `GATEWAY_PORT` | `8788` | البورت اللي Docker بيفتحه على جهازك |
| `IDLE_MS` | `900` | فترة السكوت اللي بعدها نعتبر البوت خلّص |
| `MAX_WAIT_S` | `180` | أقصى وقت للطلب |
| `MIN_SEND_GAP_MS` | `1200` | أقل وقت بين كل رسالة والتانية |
| `DEDUPE_S` | `60` | يستخدم نفس الرد لو نفس الطلب اتكرر (الـ timeout مبيتخزنش) |

## حل المشاكل

| المشكلة | الحل |
|---|---|
| البوت بطّل يرد | ابعتله رسالة عادية من تطبيق تليجرام، وبعدين رسالة *مختلفة*. تكرار نفس الكلام ممكن يعمل حظر مؤقت. |
| `403 host not allowed` | إنت داخل باسم غير localhost: ضيفه في `ALLOWED_HOSTS`. |
| `415 content-type must be application/json` | ابعت JSON مع `Content-Type: application/json`. |
| `port is already allocated` | وقّف الـ gateway التاني، أو `GATEWAY_PORT=8789 ./docker.sh up`. |
| `database is locked` | فيه اتنين gateway شغالين على نفس الـ session: `docker compose down`. |
| الرد مالوش علاقة | حد استخدم شات البوت وقت الطلب؛ جرّب تاني من غير ما تلمس الشات. |
| `[suggested command, no matching tool]` | OpenCode مش مدّي أداة shell: راجع `TOOLS_ALLOWLIST` وصلاحيات OpenCode. |

## الأمان

- ملفات `state/instnict.session` و `.env` بتدي **تحكم كامل في حساب تليجرام**. صلاحياتهم
  `chmod 600`، ومش بيترفعوا على git ولا بيدخلوا الـ image.
- الـ gateway شغال على جهازك بس. أي طلب جاي باسم Host غريب بيترفض (403)، وأي `POST` مش
  JSON بيترفض (415) عشان مفيش موقع يقدر يبعت طلبات من وراك.
- الطلبات ونتايج الأوامر بتتنضف من البيانات السرية **قبل** ما تروح لتليجرام، والردود كمان
  وهي راجعة: توكنات، JWT، مفاتيح AWS/GitHub/Slack/Google/OpenAI، وسطور `KEY=value` اللي
  اسمها سري.

## حدود المشروع

- Instinct **شات بوت**: بيتجاهل الـ system prompt و `AGENTS.md` والصور. التعديلات بتحصل
  بأوامر shell مش بأدوات `write` و `edit`.
- شات تليجرام واحد لكل حساب: لو فاتح كذا جلسة OpenCode هيتشاركوا فيه.
- السرعة على قد البوت: حوالي 4–7 ثواني للخطوة.
- الطلب أقصاه حوالي 3,800 حرف (حد رسالة تليجرام)، فنتايج الأوامر الطويلة بتتقص.

## للمطورين

</div>

```bash
uv sync                                          # Python 3.12–3.14, pinned by uv.lock
uv run python -m unittest discover -s tests -v   # 91 tests
./scripts/check-secrets.sh
```
