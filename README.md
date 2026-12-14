# TierTestBot - A Discord Tier Testing Bot

TierTestBot is a lightweight Discord bot for servers that run tier tests, such as gaming clans, competitive communities, or ranked Discord servers. It provides two slash commands: `/tping` to announce that tier testing is open by mentioning a role with the testing location and extra details, and `/giverank` to assign a tier result (Tier 1 to Tier 4) to a member, automatically removing other tier roles so each member holds exactly one tier. Every command output is also sent to a configurable Discord webhook so testers and moderators keep a clean, formatted log of all tier test activity. Permission checks make sure only users with the Manage Roles permission or a configured Tester role can use the commands, and all tier role names and the tester role are configurable through environment variables.

## Install

1. Install Python 3.10 or newer.
2. Install the dependencies:

   ```
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and fill in your values:
   - `DISCORD_TOKEN`: your bot token from the Discord Developer Portal.
   - `GUILD_ID` (optional): your server's ID for instant slash command sync.
   - `WEBHOOK_URL` (optional): a webhook URL where command outputs are logged (Server Settings, Integrations, Webhooks).
   - `ROLE_TIER1` to `ROLE_TIER4` (optional): the names of your tier roles (default: Tier 1, Tier 2, Tier 3, Tier 4).
   - `TESTER_ROLE` (optional): the name of a role allowed to use commands (default: Tester).
4. In the Discord Developer Portal, enable the Server Members intent for your bot.
5. Invite the bot to your server with the `Manage Roles` permission and make sure its highest role is above the tier roles.

## Use

1. Start the bot:

   ```
   python main.py
   ```
2. In Discord, type `/` to see the bot's commands:
   - `/tping role place info`: pings the chosen role announcing that tier testing is starting, including the location and optional extra details.
   - `/giverank member tier`: assigns the selected tier role (Tier 1 to Tier 4) to a member and removes any other tier roles they held.
3. If a webhook URL is configured, each command use is logged there with who ran it and what changed. If no webhook is set, the bot tells you so in chat.
4. If a tier role does not exist on the server, the bot tells you which role name to create or configure in `.env`.

---

More Discord bot projects by EnderDevelopment: https://github.com/EnderDevelopment

Project page: https://dash.enderdevelopment.com/community/b70e7d16-afd8-4cde-9e80-95b95bde06b1?utm_source=github&utm_medium=readme&utm_campaign=auto_publish&utm_content=b70e7d16-afd8-4cde-9e80-95b95bde06b1
