<div align="center">

<img src=".github/assets/banner.png" alt="Instinct × OpenCode integration" width="100%">

# Instinct OpenCode Gateway

**English** · [العربية (مصري)](README.ar-EG.md)

**Use the [@instinct_telegram_bot](https://t.me/instinct_telegram_bot) chatbot as an OpenAI-compatible model in [OpenCode](https://opencode.ai), with tool calling.**

[![Python](https://img.shields.io/badge/python-3.12%20%7C%203.13%20%7C%203.14-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![Docker](https://img.shields.io/badge/docker-ready-2496ED?logo=docker&logoColor=white)](Dockerfile)
[![OpenAI API](https://img.shields.io/badge/API-OpenAI--compatible-412991?logo=openai&logoColor=white)](#api)
[![OpenCode](https://img.shields.io/badge/OpenCode-2.x-111111)](#configure-opencode)
[![Tests](https://img.shields.io/badge/tests-91%20passing-2ea44f)](tests)
[![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Linux%20%7C%20Windows-lightgrey)](#install)

[Quick start](#quick-start) ·
[Beginner guide](#beginner-guide-step-by-step) ·
[How it works](#how-it-works) ·
[Tool calling](#tool-calling) ·
[Configuration](#configuration) ·
[Troubleshooting](#troubleshooting)

</div>

---

OpenCode speaks the OpenAI Chat Completions API. Instinct only speaks Telegram.
This gateway bridges the two: it logs in as a Telegram **user**, sends each
prompt as a normal chat message, waits for the bot's answer, and returns it from
`/v1/chat/completions`, with streaming and real tool calls through OpenCode's
shell tool.

> [!WARNING]
> **Using this project may result in your Telegram and/or Instinct accounts
> being banned.**
>
> This project is a proof of concept demonstrating how a wrapper can be built
> around virtually anything and connected to AI.
>
> You use this project entirely at your own risk. As the developer, I accept no
> legal or social responsibility for its use, misuse, or any resulting
> consequences.

## Highlights

- **Drop-in OpenAI API**: `GET /v1/models` and `POST /v1/chat/completions` (JSON and SSE).
- **Tool calling that the bot accepts**: a conversational command protocol, sent to
  OpenCode's `shell` tool (or `bash` on older versions).
- **OpenCode-aware**: session-title requests are reworded so the bot answers them,
  and compaction summaries are built from the actual session transcript, so they
  always match OpenCode's required template.
- **Reliable replies**: multi-message and edited replies, typing-aware completion,
  dedupe, send pacing and Telegram flood-wait backoff.
- **Safe by default**: listens on loopback only, rejects cross-site and DNS-rebinding
  requests, optional bearer token, and secrets redacted in both directions.
- **Docker-first**: one image built from `uv.lock`, a healthcheck, and one-command
  installers for macOS, Linux and Windows.

## Quick start

```bash
git clone https://github.com/SecFathy/instinct-opencode-gateway.git
cd instinct-opencode-gateway
./install.sh                     # Windows: powershell -ExecutionPolicy Bypass -File .\install.ps1
opencode run -m instnict/instnict "list the files here"
```

The installer asks for your Telegram API credentials, logs in once with the code
Telegram sends you, and starts the gateway on `http://127.0.0.1:8788/v1`. Then
[add the provider to OpenCode](#configure-opencode).

> [!TIP]
> Get `api_id` and `api_hash` at <https://my.telegram.org> → **API development
> tools** while logged in with the spare account.

## Beginner guide (step by step)

New to the terminal? Follow these steps in order. It takes about 20 minutes, and
you only do it once. You will copy and paste a few commands; you don't need to
understand them.

### What you need

- A Mac, Windows or Linux computer with an internet connection.
- A **spare Telegram account**: a second phone number you can receive Telegram
  messages on. Don't use your main account.
- About 5 GB of free disk space for Docker.

### Step 1: Prepare the Telegram account

1. Log in to the spare account in the Telegram app on your phone or computer.
2. Open <https://t.me/instinct_telegram_bot>, press **Start**, and send it
   `hello`. Wait for a reply. This makes sure the bot answers this account.

### Step 2: Get your Telegram API keys

These let the gateway log in as your spare account.

1. Go to <https://my.telegram.org> and enter the spare account's phone number,
   with the country code (for example `+201234567890`).
2. Telegram sends a code **inside the Telegram app** (not by SMS). Type it in.
3. Click **API development tools**.
4. Fill in the form: any **App title** (for example `My Gateway`), any
   **Short name** (for example `mygateway`), and choose **Desktop** as the
   platform. Click **Create application**.
5. Keep this page open. You'll need the **App api_id** (a number) and the
   **App api_hash** (a long string of letters and numbers) in Step 5.

> [!WARNING]
> Treat the `api_hash` like a password. Never share it or post it online.

### Step 3: Install Docker Desktop

Docker runs the gateway in the background for you.

1. Download Docker Desktop from <https://www.docker.com/products/docker-desktop/>
   and install it like any other app.
2. Open Docker Desktop and wait until it says **Engine running** (bottom left).
   On Windows it may ask to install WSL or restart the computer: say yes.

### Step 4: Download this project

1. At the top of this page on GitHub, click the green **Code** button, then
   **Download ZIP**.
2. Unzip it into a folder you can find again, for example **Documents**. You
   now have a folder named `instinct-opencode-gateway-main`.

### Step 5: Run the installer

1. Open a terminal **in that folder**:
   - **Mac**: open the **Terminal** app, type `cd ` (with a space), drag the
     folder into the Terminal window, and press **Enter**.
   - **Windows**: open the folder, right-click an empty area, and choose
     **Open in Terminal**.
2. Paste the command for your computer and press **Enter**:

   | Computer | Command |
   |---|---|
   | Mac / Linux | `bash install.sh` |
   | Windows | `powershell -ExecutionPolicy Bypass -File .\install.ps1` |

3. Answer the questions it asks:

   | It asks | You type |
   |---|---|
   | `API ID` | the **api_id** number from Step 2 |
   | `API HASH` | the **api_hash** from Step 2 |
   | `Phone` | the spare account's number, with `+` and country code |
   | `Bot username` | just press **Enter** |

4. Wait while it builds. The first time takes a few minutes.
5. When it says **Enter the Telegram login code**, open the Telegram app: a
   message from **Telegram** contains a 5-digit code. Type it and press
   **Enter**. If the account has a two-step verification password, it asks for
   that next.
6. You're done with this step when you see **✔ Gateway is live**.

### Step 6: Install OpenCode

OpenCode is the coding assistant that will use the bot. In the same terminal:

| Computer | Command |
|---|---|
| Mac / Linux | `curl -fsSL https://opencode.ai/v2/install \| bash` |
| Windows | install Node.js LTS from <https://nodejs.org>, then `npm i -g @opencode/cli@latest` |

Close the terminal and open a new one afterwards so the `opencode` command is
found.

### Step 7: Connect OpenCode to the gateway

1. Open OpenCode's settings file in a text editor:
   - **Mac**: in the terminal, run
     `mkdir -p ~/.config/opencode && touch ~/.config/opencode/opencode.json && open -e ~/.config/opencode/opencode.json`
   - **Windows**: in the terminal, run
     `mkdir $HOME\.config\opencode -Force; notepad $HOME\.config\opencode\opencode.json`
     and click **Yes** if Notepad offers to create the file.
2. If the file is **empty**, paste this in, then save and close it:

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

   If the file **already has content**, ask someone who knows JSON to add the
   `"instnict": { … }` part inside the existing `"provider"` section and the
   `"permissions"` line. Pasting the whole block into an existing file breaks it.

   The `"model"` line makes Instinct the default, and `"permissions"` makes
   OpenCode ask you before running any command.

### Step 8: Try it

1. Make an empty practice folder and open a terminal in it (as in Step 5).
2. Type `opencode` and press **Enter**. OpenCode opens in the terminal, using
   Instinct.
3. Type `Create a file hello.txt that says hi` and press **Enter**.
4. OpenCode shows the command the bot wants to run (for example
   `echo 'hi' > hello.txt`) and **asks you first**. Approve it, and `hello.txt`
   appears in the folder. Each step takes about 5 seconds.

> [!CAUTION]
> The bot decides which commands run on your computer. Read each command before
> you approve it, and only use OpenCode in folders that hold nothing private.

### Everyday use

- **Docker Desktop must be running.** The gateway then starts by itself, even
  after a restart.
- To stop or start the gateway, open a terminal in the project folder:

  | | Mac / Linux | Windows |
  |---|---|---|
  | Stop | `bash docker.sh down` | `.\docker.ps1 down` |
  | Start | `bash docker.sh up` | `.\docker.ps1 up` |
  | Check it's working | `bash docker.sh test` | `.\docker.ps1 test` |

### If something goes wrong

| What you see | What to do |
|---|---|
| `permission denied` when running a `.sh` file | Put `bash ` in front, for example `bash install.sh`. |
| `Docker daemon is not running` | Open Docker Desktop and wait for **Engine running**, then run the installer again. |
| `command not found: opencode` | Close the terminal, open a new one, and try again. |
| The login code is rejected | Codes expire quickly. Run the installer again to get a new one. |
| OpenCode waits and then shows an error | The bot went quiet. Send it a short message from the Telegram app, wait for its reply, then try again. |
| OpenCode can't connect | Run `bash docker.sh status` (Windows: `.\docker.ps1 status`). If it fails, run `bash docker.sh up`. |

More fixes are in [Troubleshooting](#troubleshooting).

## How it works

```mermaid
sequenceDiagram
    participant O as OpenCode
    participant G as Gateway
    participant T as Telegram (user session)
    participant B as @instinct_telegram_bot

    O->>G: POST /v1/chat/completions (+ tools)
    G->>G: strip agent preambles, reword title, build summary locally,<br/>wrap in command protocol, redact secrets
    G->>T: send message (one at a time, paced)
    T->>B: chat message
    B-->>T: messages, edits, typing
    T-->>G: assemble until the bot goes quiet
    G->>G: parse {"command": …} → tool call, redact
    G-->>O: JSON or SSE (tool_calls or text)
    O->>O: run the shell tool, send its output next turn
```

Requests are serialized because one Telegram chat cannot handle two turns at once.

## Tool calling

The bot refuses agent-style tool protocols but answers a conversational request
for a command. The gateway uses only the wording that works:

```text
I run shell commands on my machine; you tell me the next one.
Reply with JSON only: {"command":"<shell command>"}
If the task is done, reply with the final answer as plain text.

Last output:
[shell] …previous tool output…

Task: …your request…
```

The bot's `{"command":"…"}` becomes a call to OpenCode's shell tool (`shell` in
OpenCode 2.x, `bash` in older versions), so reads, writes, edits and pipelines all
work. A plain-text reply ends the turn as the final answer.

<details>
<summary><b>Without a shell tool</b>: fallback mapping onto file tools</summary>

If OpenCode offers no shell tool (or it is not in `TOOLS_ALLOWLIST`), simple
read-only commands are mapped instead:

| Bot command | Tool call |
|---|---|
| `ls [dir]` | `read(path=dir or ".")` |
| `ls *.md` | `glob(pattern="*.md")` |
| `cat` / `head` / `tail` / `wc FILE` | `read(path=FILE)` |
| `grep` / `rg PATTERN [PATH]` | `grep(pattern, path)` |
| `grep PATTERN *.py` | `grep(pattern, path=".", include="*.py")` |
| `find [PATH] [-name GLOB]` | `glob(pattern="**/GLOB", path)` |

Pipelines are reduced to their first command. Anything else is **not executed**
and comes back as `[suggested command, no matching tool: …]`.

</details>

> [!CAUTION]
> With a shell tool, a third-party bot chooses commands that run on your machine,
> and their output is sent back to it over Telegram. Set OpenCode's shell
> permission to `ask` ([example](#configure-opencode)), and work in a directory with nothing sensitive in it.

### What the bot accepts

These results come from live probes against the bot (Dec 2026, OpenCode 2.4.6):

| Prompt style | Result |
|---|---|
| Conversational `{"command": …}` protocol (used by the gateway) | ✅ 9/9 tasks: list, grep, write, git, rm, pip, curl, ports, final answer |
| Long tool output (up to ~3,100 chars), dotfile names, `KEY=` lines, Arabic | ✅ answered |
| Same prompt twice, 3 s apart | ✅ answered both |
| OpenCode title, **reworded by the gateway** | ✅ answered (5–7 s) |
| OpenCode compaction summary, **built by the gateway** | ✅ instant, always matches the template |
| End-to-end OpenCode task (write a file, then count the files) | ✅ `echo … > notes.md` → `ls -1` → correct answer |
| `[tool protocol]` headers, tool catalogs, `{"tool": …}` schemas | ❌ ignored or refused: *"I don't put tool commands in chat as text"* |
| OpenCode's raw `You MUST summarize … <template>` / `Reply with only the title` | ❌ ignored, which is why the gateway rewords them |

## Install

<details open>
<summary><b>macOS / Linux</b></summary>

```bash
./install.sh
```

It checks or starts Docker (and offers to install it), asks for `api_id`,
`api_hash`, phone and bot, writes `.env` (`chmod 600`), builds the image, runs
the one-time login and waits for `/health`.

</details>

<details>
<summary><b>Windows (Docker Desktop)</b></summary>

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

If the code prompt does not accept input, write the code to `state\otp.txt` (and
your 2FA password to `state\password.txt`).

</details>

<details>
<summary><b>Manual: Docker</b></summary>

```bash
cp .env.example .env        # fill TG_API_ID, TG_API_HASH, TG_PHONE
./docker.sh build
./docker.sh login           # enter the Telegram code
./docker.sh up
```

</details>

<details>
<summary><b>Manual: no Docker</b> (Python 3.12–3.14, <a href="https://docs.astral.sh/uv/">uv</a>)</summary>

```bash
uv sync
cp .env.example .env        # fill credentials
./run.sh login
./run.sh
```

</details>

### Log in again

```bash
docker compose stop gateway
mv state/instnict.session state/instnict.session.bak
./docker.sh login && ./docker.sh up
```

## Configure OpenCode

Add the provider to `~/.config/opencode/opencode.json`:

```jsonc
{
  "provider": {
    "instnict": {
      "npm": "@ai-sdk/openai-compatible",
      "name": "Instinct (Telegram)",
      "options": {
        "baseURL": "http://127.0.0.1:8788/v1",
        "apiKey": "local",            // must match GATEWAY_TOKEN if you set one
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
  // ask before every command the bot chooses
  "permissions": [{ "action": "shell", "resource": "*", "effect": "ask" }]
}
```

```bash
opencode run -m instnict/instnict "hello"
opencode                    # or pick "instnict" in the model picker
```

> [!NOTE]
> You no longer need `agent.title` / `agent.summary` overrides for the gateway to
> work: it rewords title requests and builds compaction summaries itself. Keep the
> overrides if you'd rather use another model for them.

## API

| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | status, uptime, counters (no auth, used by the healthcheck) |
| `GET` | `/v1/models` | lists `instnict` |
| `POST` | `/v1/chat/completions` | JSON or SSE, `tools` supported |
| `GET` | `/debug/chat?limit=10` | last messages in the bot thread (max 100) |
| `GET` | `/debug/history?limit=10` | recent prompts and replies with timing (redacted) |
| `POST` | `/debug/send` | send text to the bot without waiting |
| `POST` | `/admin/reset` | send `RESET_COMMAND` and clear the dedupe cache |

```bash
curl -s http://127.0.0.1:8788/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"instnict","messages":[{"role":"user","content":"say hello"}]}'
```

All endpoints except `/health` require `Authorization: Bearer <GATEWAY_TOKEN>`
when a token is set. `POST` bodies must be `Content-Type: application/json`.
Streaming is standard SSE (`data: {…}` … `data: [DONE]`).

## Configuration

Set in `.env`, which Docker Compose and `run.sh` both load.

| Variable | Default | Description |
|---|---|---|
| `TG_API_ID` / `TG_API_HASH` | — | Telegram app credentials |
| `TG_PHONE` | — | account phone, international format |
| `TG_BOT` | `@instinct_telegram_bot` | target bot |
| `TG_SESSION` | `./instnict.session` | session file (Docker: `/app/state/…`) |
| `TOOLS_MODE` | `off` | `auto` enables tool calling (`.env.example` sets `auto`) |
| `TOOLS_ALLOWLIST` | `bash,shell,read,write,edit,glob,grep,list` | tools the bot may use |
| `GATEWAY_TOKEN` | *(empty)* | require `Authorization: Bearer <token>` |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1,[::1]` | accepted `Host` headers; add your LAN name if exposed, `*` disables |
| `HOST` / `PORT` | `127.0.0.1` / `8788` | listen address (Docker: `0.0.0.0`, published to loopback) |
| `GATEWAY_PORT` | `8788` | host port published by Compose |

<details>
<summary>Timing, pacing and debug options</summary>

| Variable | Default | Description |
|---|---|---|
| `IDLE_MS` | `900` | quiet period that ends a reply (`.env.example`: `1500`) |
| `MAX_WAIT_S` | `180` | hard cap per request |
| `MIN_SEND_GAP_MS` | `1200` | minimum gap between sends |
| `DEDUPE_S` | `60` | reuse an answer for an identical prompt (timeouts are never cached) |
| `MAX_FLOOD_WAIT_S` | `90` | sleep-and-retry limit for Telegram flood waits |
| `RESET_COMMAND` | *(empty)* | sent by `/admin/reset` (for example `/new`) |
| `PREAMBLE` | `0` | prefix OpenCode's system prompt (the bot usually ignores it) |
| `CAPTURE_REQUESTS` | `0` | save the last request next to the session (contains your prompts) |

</details>

## Helper commands

```bash
./docker.sh build | login | up | down | logs | status | test | api
GATEWAY_PORT=8789 ./docker.sh up        # if 8788 is taken; use :8789 in baseURL
./install-service.sh                    # optional macOS login item (no Docker)
```

Windows: the same subcommands via `.\docker.ps1`.

## Troubleshooting

| Symptom | Fix |
|---|---|
| Bot stops answering | Send it a casual message from the Telegram app to wake the thread, then a *different* one. Repeating the same text can trip flood limits. |
| `403 host not allowed` | You reached the gateway by a name other than localhost: add it to `ALLOWED_HOSTS`. |
| `415 content-type must be application/json` | Send JSON with `Content-Type: application/json`. |
| `Cannot connect to the Docker daemon` | Start Docker Desktop / `sudo systemctl start docker`. |
| `port is already allocated` | Stop the other gateway, or `GATEWAY_PORT=8789 ./docker.sh up`. |
| `database is locked` | Two gateways share one session: `docker compose down` and stop the launchd service. |
| Reply looks unrelated | Someone used the bot chat during the request; retry without touching it. |
| `[suggested command, no matching tool]` | OpenCode offered no shell tool: check `TOOLS_ALLOWLIST` and OpenCode permissions. |
| Model missing in picker | `opencode models \| grep instnict`; the id is `instnict/instnict`. |
| Login code rejected | Request a fresh one; codes are single-use and expire quickly. |

Useful views: `curl -s 127.0.0.1:8788/debug/history?limit=5` and `./docker.sh logs`.

## Security

- `state/instnict.session` and `.env` give **full access to the Telegram
  account**. They are `chmod 600`, git-ignored and excluded from the image.
- **Network**: binds to loopback; Docker publishes to `127.0.0.1` only. Requests
  with a foreign `Host` header (DNS rebinding) get `403`. Non-JSON `POST`s (the
  kind a web page can send cross-site without a preflight) get `415`.
- **Redaction**: prompts and tool output are scrubbed **before** they go to
  Telegram, and replies, errors and history on the way back: bearer tokens, JWTs,
  AWS/GitHub/Slack/Google/OpenAI keys, secret-named `KEY=value` lines and secret
  environment values. Ordinary code such as `x = 1` is left alone.
- `scripts/check-secrets.sh` runs in CI and as a pre-commit hook
  (`git config core.hooksPath .githooks`).

## Limitations

- Instinct is a **chatbot**: it ignores system prompts, `AGENTS.md` and media.
  Edits happen through shell commands, not the `write`/`edit` tools.
- One Telegram thread per account: parallel OpenCode sessions share it, and
  chatting manually during a request can pollute the reply.
- Latency follows the bot: about 4–7 s per step, longer for complex requests.
- Prompts are capped at about 3,800 characters (Telegram's message limit), so long
  tool output is truncated.

## Development

```bash
uv sync                                          # Python 3.12–3.14, pinned by uv.lock
uv run python -m unittest discover -s tests -v   # 91 tests
./scripts/check-secrets.sh
```

<details>
<summary>Project layout</summary>

```text
instnict_gateway/
├── server.py      OpenAI endpoints, SSE, auth and request guards
├── telegram.py    Telethon session, pacing, dedupe, flood waits, history
├── assembler.py   multi-message reply assembly
├── tools.py       command protocol, reply parsing, tool mapping
├── opencode.py    OpenCode title rewording and local compaction summaries
├── redact.py      credential redaction
├── login.py       OTP / 2FA login
└── config.py      environment config
tests/             unittest suite
scripts/           check-secrets.sh
```

</details>

CI (`.github/workflows/tests.yml`) runs the suite on Python 3.12, 3.13 and 3.14
with the locked dependencies, plus the secret scan.
