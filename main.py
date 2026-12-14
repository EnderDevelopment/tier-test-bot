import os

import aiohttp
import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID_RAW = os.getenv("GUILD_ID")
WEBHOOK_URL = os.getenv("WEBHOOK_URL")

# Roles / tier test configuration. Change tier role names to match your server.
TIER_ROLES = {
    "tier1": os.getenv("ROLE_TIER1", "Tier 1"),
    "tier2": os.getenv("ROLE_TIER2", "Tier 2"),
    "tier3": os.getenv("ROLE_TIER3", "Tier 3"),
    "tier4": os.getenv("ROLE_TIER4", "Tier 4"),
}
TESTER_ROLE_NAME = os.getenv("TESTER_ROLE", "Tester")


def guild_id() -> int | None:
    return int(GUILD_ID_RAW) if GUILD_ID_RAW else None


_webhook_session: aiohttp.ClientSession | None = None


def webhook_session() -> aiohttp.ClientSession:
    global _webhook_session
    if _webhook_session is None or _webhook_session.closed:
        _webhook_session = aiohttp.ClientSession()
    return _webhook_session


async def send_webhook(content: str) -> bool:
    """Send the output of a command to the configured webhook. Returns success."""
    if not WEBHOOK_URL:
        return False
    webhook = discord.Webhook.from_url(WEBHOOK_URL, session=webhook_session())
    try:
        await webhook.send(content=content, username="Tier Bot")
        return True
    except discord.HTTPException:
        return False


class TierBot(commands.Bot):
    def __init__(self) -> None:
        intents = discord.Intents.default()
        intents.members = True
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self) -> None:
        gid = guild_id()
        if gid:
            self.tree.copy_global_to(guild=discord.Object(id=gid))
            await self.tree.sync(guild=discord.Object(id=gid))
        else:
            await self.tree.sync()

    async def close(self) -> None:
        global _webhook_session
        if _webhook_session and not _webhook_session.closed:
            await _webhook_session.close()
        await super().close()

    async def on_ready(self) -> None:
        print(f"Logged in as {self.user} (id {self.user.id})")


bot = TierBot()


def find_role(guild: discord.Guild, name: str) -> discord.Role | None:
    return discord.utils.get(guild.roles, name=name)


def tester_check():
    async def predicate(interaction: discord.Interaction) -> bool:
        role = find_role(interaction.guild, TESTER_ROLE_NAME)
        if role and role in interaction.user.roles:
            return True
        return interaction.user.guild_permissions.manage_roles

    return app_commands.check(predicate)


@bot.tree.command(name="tping", description="Notify a role that tier testing is starting.")
@app_commands.describe(role="Role to ping", place="Where the testing happens", info="Extra details")
@app_commands.checks.has_permissions(manage_roles=True)
async def tping(interaction: discord.Interaction, role: discord.Role, place: str, info: str = "") -> None:
    await interaction.response.defer()
    message = f"{role.mention} **Tier testing is starting now!**\nLocation: {place}"
    if info:
        message += f"\n{info}"
    await interaction.channel.send(content=message, allowed_mentions=discord.AllowedMentions(roles=True))
    sent = await send_webhook(
        f"**/tping** by {interaction.user.mention} in {interaction.channel.mention}: pinged {role.name} (place: {place})"
    )
    suffix = "" if sent else "\n*(Webhook not configured: set WEBHOOK_URL in .env)*"
    await interaction.followup.send(f"Pinged {role.mention} for tier testing.{suffix}")


@bot.tree.command(name="giverank", description="Assign a tier role to a member based on their test result.")
@app_commands.describe(member="Member to rank", tier="Result of the tier test")
@app_commands.checks.has_permissions(manage_roles=True)
@app_commands.choices(
    tier=[
        app_commands.Choice(name="Tier 1", value="tier1"),
        app_commands.Choice(name="Tier 2", value="tier2"),
        app_commands.Choice(name="Tier 3", value="tier3"),
        app_commands.Choice(name="Tier 4", value="tier4"),
    ]
)
async def giverank(interaction: discord.Interaction, member: discord.Member, tier: app_commands.Choice[str]) -> None:
    await interaction.response.defer()
    guild = interaction.guild
    target_name = TIER_ROLES[tier.value]
    role = find_role(guild, target_name)
    if role is None:
        await interaction.followup.send(f"Role `{target_name}` not found. Create it or set ROLE_TIER{tier.value[-1]} in .env.")
        return

    lower_tiers = [name for name in TIER_ROLES.values() if name != target_name]
    removed, added = [], []
    for name in lower_tiers:
        r = find_role(guild, name)
        if r and r in member.roles:
            await member.remove_roles(r, reason=f"/giverank by {interaction.user}")
            removed.append(r.name)
    if role not in member.roles:
        await member.add_roles(role, reason=f"/giverank by {interaction.user}")
        added.append(role.name)

    result = f"{member.mention} now has **{role.name}**."
    if removed:
        result += f" Removed: {', '.join(removed)}."
    await interaction.followup.send(result)
    sent = await send_webhook(
        f"**/giverank** by {interaction.user.mention}: {member.mention} -> {role.name}"
        + (f" (removed {', '.join(removed)})" if removed else "")
    )
    if not sent:
        await interaction.followup.send("*(Webhook not configured: set WEBHOOK_URL in .env)*")


@tping.error
@giverank.error
async def command_error(interaction: discord.Interaction, error: app_commands.AppCommandError) -> None:
    if isinstance(error, app_commands.CheckFailure):
        msg = "You need the Manage Roles permission (or the Tester role) to use this."
    else:
        msg = f"Error: {error}"
    if interaction.response.is_done():
        await interaction.followup.send(msg, ephemeral=True)
    else:
        await interaction.response.send_message(msg, ephemeral=True)


if __name__ == "__main__":
    if not DISCORD_TOKEN:
        raise SystemExit("DISCORD_TOKEN is not set. Copy .env.example to .env and fill it in.")
    bot.run(DISCORD_TOKEN)
