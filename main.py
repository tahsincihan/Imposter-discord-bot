import os
import random

import discord
from discord.ext import commands
from dotenv import load_dotenv

from words_footballers import FOOTBALLERS
from words_general import GENERAL_WORDS
from words_hedbanz import HEDBANZ_WORDS
from words_celebrity import CELEBRITIES

GUESSWHO_WORDS = HEDBANZ_WORDS + CELEBRITIES

intents = discord.Intents.default()
intents.messages = True
intents.guilds = True
intents.reactions = True
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents, help_command=None)

NUMBER_EMOJIS = ['1️⃣', '2️⃣', '3️⃣', '4️⃣', '5️⃣', '6️⃣', '7️⃣', '8️⃣', '9️⃣', '🔟']

active_games = {}

@bot.command()
async def help(ctx):
    embed = discord.Embed(
        title='🎮 Game Bot Commands',
        description='A bot that knows your word, your celebrity, and your animal — and refuses to tell you.',
        color=discord.Color.purple()
    )
    embed.add_field(name='🕵️ Imposter Games', value=(
        '`!imposter` — Everyone gets a secret word. One person is the imposter with only a vague hint. Find them!\n'
        '`!imposterfoot` — Same game but with footballers.\n'
        '`!reveal` — Reveal the vote results and the imposter.'
    ), inline=False)
    embed.add_field(name='🌟 Guess Who', value=(
        '`!guesswho` — Everyone gets secretly assigned something — a celebrity, an animal, a food, an object… only others can see yours. Ask yes/no questions to figure out what you are!\n'
        '`!uncover @player` — Reveal a specific player\'s assignment publicly.\n'
        '`!allwords` — Reveal everyone\'s assignment and end the game.'
    ), inline=False)
    embed.set_footer(text='All games require players to be in a voice channel.')
    await ctx.send(embed=embed)

async def start_imposter_game(ctx, word_list, role_name):
    voice_channel = getattr(ctx.author.voice, 'channel', None)
    if voice_channel is None:
        await ctx.send('You need to be in a voice channel to start the game.')
        return

    members = [member for member in voice_channel.members if not member.bot]
    if len(members) < 2:
        await ctx.send('Not enough players.')
        return
    if len(members) > len(NUMBER_EMOJIS):
        await ctx.send(f'Too many players. Max supported: {len(NUMBER_EMOJIS)}.')
        return

    # Select order
    random.shuffle(members)
    order_names = [member.display_name for member in members]

    # Assign roles
    chosen_word = random.choice(list(word_list.keys()))
    vague_hint = word_list[chosen_word]
    imposter = random.choice(members)
    for member in members:
        try:
            if member == imposter:
                if imposter == members[0]:
                    await member.send(f'You are the IMPOSTER! Try to blend in.\nHere is a vague hint: {vague_hint}')
                else:
                    await member.send('You are the IMPOSTER! Try to blend in.')
            else:
                await member.send(f'Your {role_name}: {chosen_word}')
        except discord.Forbidden:
            await ctx.send(f'Cannot DM {member.display_name}. Ask them to enable DMs and try again.')
            return

    await ctx.send(f'All players have been assigned a {role_name}. Find the imposter!\n\n**{order_names[0]}** starts!')

    # Send random emojis
    default_emojis = ['😶‍🌫️', '😈', '🤩', '🤔', '😎', '🤖']
    selected_emojis = random.sample(default_emojis, 2)
    emoji_string = ' '.join(selected_emojis)
    await ctx.send(emoji_string)

    # Voting
    vote_lines = []
    emoji_map = {}
    for index, member in enumerate(members):
        emoji = NUMBER_EMOJIS[index]
        emoji_map[emoji] = member
        vote_lines.append(f'{emoji} {member.display_name}')

    await ctx.send('Here is the playing list:')
    await ctx.send('\n'.join(vote_lines))
    vote_message = await ctx.send('React below to cast your vote.')

    for emoji in emoji_map:
        await vote_message.add_reaction(emoji)

    # Store game state for reveal command
    active_games[ctx.channel.id] = {
        'imposter': imposter,
        'word': chosen_word,
        'vote_message_id': vote_message.id,
        'emoji_map': emoji_map
    }
    await ctx.send('When everyone is ready, type `!reveal` to see the results and the imposter!')

@bot.command()
async def imposterfoot(ctx):
    await start_imposter_game(ctx, FOOTBALLERS, "footballer")

@bot.command()
async def imposter(ctx):
    await start_imposter_game(ctx, GENERAL_WORDS, "secret word")

@bot.command()
async def reveal(ctx):
    game = active_games.get(ctx.channel.id)
    if not game:
        await ctx.send('No active game found in this channel.')
        return

    try:
        vote_message = await ctx.channel.fetch_message(game['vote_message_id'])
    except discord.NotFound:
        await ctx.send('Vote message not found.')
        return

    votes = {}
    for reaction in vote_message.reactions:
        if str(reaction.emoji) in game['emoji_map']:
            count = reaction.count - 1
            if count > 0:
                votes[str(reaction.emoji)] = count

    if votes:
        most_votes = max(votes.values())
        winners = [emoji for emoji, value in votes.items() if value == most_votes]
        winner_names = ' and '.join([game['emoji_map'][emoji].display_name for emoji in winners])
        await ctx.send(f'The player(s) with the most votes: {winner_names}')
    else:
        await ctx.send('No votes were cast.')

    await ctx.send(f"The actual imposter was... **{game['imposter'].display_name}**!")
    del active_games[ctx.channel.id]


active_guesswho = {}

@bot.command()
async def guesswho(ctx):
    voice_channel = getattr(ctx.author.voice, 'channel', None)
    if voice_channel is None:
        await ctx.send('You need to be in a voice channel to start the game.')
        return

    members = [member for member in voice_channel.members if not member.bot]
    if len(members) < 2:
        await ctx.send('Not enough players. Need at least 2.')
        return

    picks = random.sample(GUESSWHO_WORDS, len(members))
    assignments = {member: picks[i] for i, member in enumerate(members)}

    for member in members:
        others = [f'**{m.display_name}** is **{w}**' for m, w in assignments.items() if m != member]
        dm_text = (
            'Guess Who has started!\n'
            'You **cannot** see your own assignment — figure it out by asking yes/no questions!\n\n'
            'Here is what everyone else is:\n' + '\n'.join(others)
        )
        try:
            await member.send(dm_text)
        except discord.Forbidden:
            await ctx.send(f'Cannot DM {member.display_name}. Ask them to enable DMs and try again.')
            return

    active_guesswho[ctx.channel.id] = assignments
    names = ' · '.join(m.display_name for m in members)
    await ctx.send(
        f'🎭 **Guess Who has started!**\n'
        f'👥 **Players:** {names}\n\n'
        f'📬 Everyone has been DM\'d what the others are — but **not their own**.\n'
        f'🗣️ Take turns asking **yes/no questions** in VC to figure out what you are!\n\n'
        f'**Commands:**\n'
        f'`!uncover @player` — reveal a specific player\'s assignment\n'
        f'`!allwords` — reveal everyone and end the game'
    )

@bot.command()
async def uncover(ctx, member: discord.Member = None):
    game = active_guesswho.get(ctx.channel.id)
    if not game:
        await ctx.send('No active Guess Who game in this channel.')
        return

    if member is None:
        await ctx.send('Please mention a player. Usage: `!uncover @player`')
        return

    if member not in game:
        await ctx.send(f'{member.display_name} is not part of the current game.')
        return

    await ctx.send(f'{member.display_name} is **{game[member]}**!')

@bot.command()
async def allwords(ctx):
    game = active_guesswho.get(ctx.channel.id)
    if not game:
        await ctx.send('No active Guess Who game in this channel.')
        return

    lines = [f'**{m.display_name}** — {w}' for m, w in game.items()]
    await ctx.send('**All assignments:**\n' + '\n'.join(lines))
    del active_guesswho[ctx.channel.id]


load_dotenv()
token = os.getenv('DISCORD_BOT')
if not token:
    raise RuntimeError('Missing DISCORD_BOT in environment.')

bot.run(token)
