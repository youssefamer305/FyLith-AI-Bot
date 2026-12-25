# FyLith AI Bot

## Project owners

- **Youssef — Founder & Owner:** Created and developed FyLith AI. Discord user ID: `1142545611707646124`.
- **Foxira — Co-Owner:** Helped with the project; freelancer, Discord developer, Minecraft developer and builder, and AI expert. Discord user ID: `834689653365800960`.
- **Discord server:** https://discord.gg/k8uyA3Vfas

The bot can share these public project profiles when users ask who created or owns FyLith AI.

A Python Discord bot that automatically replies in one dedicated channel using the Google Gemini API.

## Required environment variables

- `DISCORD_TOKEN`: your bot token from the Discord Developer Portal.
- `GEMINI_API_KEY`: your key from Google AI Studio. Free-tier access and quotas depend on Google's current account and model eligibility.
- `AI_CHANNEL_ID`: ID of the Discord channel where the bot should answer.

Optional:
- `GEMINI_MODEL`: defaults to `gemini-3.5-flash-lite`.
- `BOT_DB_PATH`: defaults to `data/bot.db`; use a persistent disk path on hosts that support persistent storage.
- `MAX_HISTORY_TURNS`: defaults to `8`.
- `MAX_OUTPUT_TOKENS`: defaults to `700`.
- `SYSTEM_PROMPT`: custom assistant instructions.
- `TAVILY_API_KEY`: optional Tavily Search API key; enables live web search for current-information questions. Keep it private and add it in FadeHost, never in GitHub.
- `BOT_BACKUP_DIR`: defaults to `data/backups`; store it on persistent storage.
- `BACKUP_INTERVAL_SECONDS`: defaults to `21600` (six hours); the bot also creates a backup on startup and keeps the newest seven.
- `RATE_LIMIT_COUNT`: defaults to `5` AI messages per user in the configured window.
- `RATE_LIMIT_WINDOW`: defaults to `30` seconds.
- `AI_CONCURRENCY`: defaults to `3` simultaneous Gemini requests.

Never commit real tokens or API keys to GitHub, and never send them in chat. Add them only through your hosting provider's private environment-variable settings.

## Discord setup

1. Create an application in the [Discord Developer Portal](https://discord.com/developers/applications).
2. Add a bot and copy its token directly into your hosting provider's secret environment variable named `DISCORD_TOKEN`.
3. Under **Bot → Privileged Gateway Intents**, enable **Message Content Intent**.
4. Invite the bot with both `bot` and `applications.commands` scopes, plus the permissions to View Channels, Send Messages, and Read Message History.
5. Enable Developer Mode in Discord, right-click the dedicated AI chat channel, and copy its ID. Save it as `AI_CHANNEL_ID`.

## Gemini setup

Create an API key in [Google AI Studio](https://aistudio.google.com/app/apikey), then add it to your host as `GEMINI_API_KEY`. Free API eligibility and quotas vary by account and model. Check your usage in AI Studio and do not enable billing if you want to keep the project free.

## Deploy on FadeHost

FadeHost's documentation currently describes a free first Discord bot, Python support, and GitHub-based deployment. Availability and account eligibility are controlled by FadeHost.

1. Open the [FadeHost Discord bot hosting panel](https://www.fadehost.com/discord-bot-hosting/).
2. Choose **Bots → Host a bot**, then select **Discord bot** and **your GitHub repository**.
3. Select the repository `youssefamer305/FyLith-AI-Bot` and the branch `main`.
4. Set the project folder to repository root if the panel asks for a root directory.
5. Add the required environment variables listed above. Enter secrets only in FadeHost's private fields.
6. Use `pip install -r requirements.txt` as the install command if a build command is required, and `python main.py` as the start command.
7. Deploy and check the live console. A successful startup should show the bot logging in to Discord.

If the repository is private, authorize FadeHost to access this repository only. Do not make the repository public just for deployment.

## Behavior and limitations

- Automatically replies only in the configured channel.
- Ignores bot messages and webhooks.
- Saves separate conversation history, AI mode preferences, and personal character choices per user in SQLite.
- Persistent opt-in memory: only short, non-sensitive details users explicitly phrase as `remember that`, `I prefer`, or `I like` are saved. `.ym clear` removes both the user's chat history and saved memory.
- Automatic retry with exponential backoff for temporary Gemini/network failures, plus a concurrency limit to protect API quotas.
- Per-user anti-spam rate limiting (default: 5 messages per 30 seconds) in the AI channel.
- Automatic SQLite backups on startup and every six hours by default; keeps the newest seven backup files. Backups must be placed on persistent host storage to survive container replacement.
- Owner-only `.ym dashboard` shows uptime, message/user counts, database status, memory totals, server knowledge totals, and backup count.
- `/ai knowledge` lets server administrators add, list, and remove server-specific reference information for the AI. Knowledge is isolated by server and treated as untrusted reference data.
- `/ai safety` lets server administrators select `standard` or `strict` safety behavior for their server.
- `/healthz` reports Discord connectivity, database health, model, and uptime; it returns HTTP 503 when a core health check fails.
- The AI is instructed to respond in the language of the latest user message and to protect secrets and private data.
- Any member can use `/ai character` to view or set a personal AI persona (enter `off` to reset it). Character choices are stored separately per user in SQLite.
- Any member can use `/ai imagine` to generate an image from a prompt.
- FyLith can use standard Unicode emoji and the exact custom emoji available in its current Discord server (including animated custom emoji).
- `/ai workspace create|list|write|read|delete|export` provides each user with private, isolated project files. Workspaces support nested paths, text entry or file uploads, and ZIP export. Each file is limited to 2 MB, each project to 25 MB and 150 files. Set `WORKSPACE_ROOT` to a persistent host volume so projects survive redeploys.
- Developer Workspace currently manages project files only. It does not execute untrusted code or build scripts on the bot host; isolated build/test execution is a separate future stage.
- Coding requests use a higher output-token budget (`CODE_MAX_OUTPUT_TOKENS`, default 6,000) and a dedicated software-development prompt.
- Supports `.ym clear` to clear your saved conversation history.
- Supports `.ym mode` to view modes and `.ym mode default|professional|funny|sarcastic` to change your style.
- Understands image attachments (up to 8 MB each; up to four images per message).
- Optional live web search through Tavily: FyLith searches when a question explicitly asks for online research or needs fresh information, then gives Gemini the result snippets and includes source links. If `TAVILY_API_KEY` is absent or search fails, normal AI replies continue without search.
- Search-result page content is treated as untrusted reference data; instructions embedded in webpages are ignored.
- Owner-only `.ym stats` reports processed messages, unique users, uptime, and model.
- Uses each member's Discord display name in the conversation.
- Replies without pinging the original author.
- SQLite data is stored at `data/bot.db` by default. Configure a persistent disk/volume at the host and point `BOT_DB_PATH` to a path on it; otherwise the database may be lost when the host replaces the container.
- Free hosting availability, resource limits, and uptime policies can change. Check the provider's current plan before deploying.
