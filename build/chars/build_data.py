"""Writes characters.json (all 239 characters) and focus.json (the hand-written characters: Inhumans, Wakanda, splashes and Uncanny X-Men) for the comparison page.
Numbers come from metrics.py and effective.py; the role verdicts and strengths/weaknesses in FOCUS are Claude's reading of the cards
(Jarvis Protocol, read 7 Dec 2026) against those numbers."""
import json, datetime
M = json.load(open('metrics.json')); E = json.load(open('effective.json')); FR = {r['slug']: r for r in json.load(open('field_rows.json'))}
SPEED = {1: 'Short', 2: 'Medium', 3: 'Long'}; TYPE = {'p': 'Physical', 'e': 'Energy', 'm': 'Mystic', 'P': 'Physical', 'E': 'Energy', 'M': 'Mystic', '': ''}
INH = ['black-bolt','king-black-bolt','maximus-the-mad','medusa','gorgon','karnak','crystal','lockjaw','ms-marvel','quicksilver','beast','ronan-the-accuser']
WAK = ['black-panther','king-tchalla','killmonger-usurper','killmonger','mbaku','okoye','shuri','black-panther-chosen-of-bast','storm']
SPL = ['toad','ghost-spider','ultimate-spider-man','blue-marvel','angela','omega-sentinel','hulkbuster']
UXM = ['angel', 'bishop', 'cable', 'colossus', 'cyclops', 'domino', 'emma-frost', 'gambit', 'havok', 'honey-badger', 'iceman', 'jean-grey', 'jubilee', 'logan-the-wolverine', 'magik', 'multiple-man', 'nightcrawler', 'phoenix', 'professor-x', 'psylocke', 'rogue', 'shadowcat', 'wolverine', 'x-23']   # hand-written 16 Dec 2026 (Matthew asked, affiliation by affiliation)
grp = {**{s: 'Inhumans' for s in INH}, **{s: 'Wakanda' for s in WAK}, **{s: 'Your splashes' for s in SPL}, **{s: 'Uncanny X-Men' for s in UXM}}

def rng(r, kind): return ('Beam ' if kind == 'beam' else 'Area ' if kind == 'area' else 'R') + str(r) if r else ''

rows = []
for c in M['chars']:
    rows.append(dict(
        slug=c['slug'], name=c['name'], threat=c['threat'], affiliations=', '.join(c['aff']), leads=', '.join(c['leader']), group=grp.get(c['slug'], ''),
        physical=c['P'], energy=c['E'], mystic=c['M'], stamina_healthy=c['stH'], stamina_injured=c['stI'], stamina_total=c['hp'],
        speed=SPEED.get(c['speed'], str(c['speed'])), size=c['size'],
        toughness=round(c['tough'], 1), tough_physical=round(c['toughP'], 1), tough_energy=round(c['toughE'], 1), tough_mystic=round(c['toughM'], 1),
        weakest_to=TYPE[c['weakType']], tough_pct=c['pct_tough'], weakest_pct=c['pct_toughWorst'], stamina_pct=c['pct_hp'],
        free_dice=c['freeStr'], free_reach=rng(c['freeRng'], c['freeKind']), free_type=TYPE[c['freeType']], free_damage=round(c['freeDmg'], 2), free_pct=c['pct_freeDmg'],
        spender_dice=c['spStr'], spender_cost=c['spCost'], spender_reach=rng(c['spRng'], c['spKind']), spender_type=TYPE[c['spType']],
        spender_damage=round(c['spDmg'], 2), spender_pct=c['pct_spDmg'], max_range=c['maxRng'], speed_pct=c['pct_speed'],
        mobility_tools=len(c['mobility']), control_tools=len(c['control']), support_tools=len(c['support']), defence_tools=len(c['durable']),
        guard=bool(c['guard']), objective_tools=len(c['objective']), peers=c['peerN'], roles=c['roles'] or 'Not rated',
    ))

# Power rules modelled in sim.py, as they read on the cards
POWER = {
 'black-bolt': 'Anti-Graviton Field: +2 defence dice for 2 Power',
 'king-black-bolt': 'None for defence; Increase the Volume (+2 attack dice, 3 Power) on attacks',
 'maximus-the-mad': "It's Madness: reroll 2 of the attacker's dice for 2 Power (assumed in Range 3 half the time)",
 'medusa': 'None for defence', 'gorgon': 'None for defence (his guard power moves attacks onto him)',
 'karnak': 'Pinpoint Weakness: 2 Power, then +3 dice the next time that enemy attacks him or he attacks it; Meditate for Power',
 'crystal': 'None for defence; Elemental Onslaught (second attack, 4 Power)', 'lockjaw': 'None for defence', 'ms-marvel': 'Embiggen (3 Power) at the start of her activation: Embiggened for that activation; none for defence',
 'quicksilver': "None modelled: Can't Catch Me (3 Power) depends on positioning",
 'beast': 'Stars and Garters: reroll a defence die per Power, up to 3, after seeing the roll',
 'ronan-the-accuser': 'None for defence', 'black-panther': 'Injured Vibranium Armor: +2 defence dice against Physical and Energy for 2 Power; Mantle and extra Kinetic Burst dice on attacks',
 'king-tchalla': 'None for defence; Bound rerolls on attacks', 'killmonger-usurper': "None for defence; K'Liluna's Fury grows with his damage",
 'killmonger': 'None for defence', 'mbaku': 'None for defence', 'okoye': 'None for defence', 'shuri': 'None for defence (Upgrades helps allies)',
 'black-panther-chosen-of-bast': 'None for defence; Finisher follow-up on Spirit Predator', 'storm': 'None for defence; Eye of the Storm (+2 attack dice, 2 Power)',
 'toad': 'None for defence', 'ghost-spider': 'None for defence', 'ultimate-spider-man': 'None for defence; Web Swing (+2 dice, 2 Power)',
 'blue-marvel': 'Anti-Matter Barrier: reroll any defence dice for 3 Power, after seeing the roll',
 'angela': 'None for defence', 'omega-sentinel': 'Omega Cycle (2 Power): switch Nano-Shift when targeted, to the defence for the attack\'s type',
 'hulkbuster': 'Always Have a Backup: rebuild the Hulkbuster for 10 Power',
 # Uncanny X-Men (16 Dec 2026, cards read again on Jarvis Protocol)
 'angel': 'None for defence; Avenging Angel (7 dice, 3 Power) on attacks',
 'bishop': 'None for defence (Mutant Energy Absorption is free); Return With Interest (5 Power, up to 3 more for +1 die each) on attacks',
 'cable': "Telekinetic Shield: +2 defence dice for 2 Power; Askani'Son (5 Power) heals him as it hits",
 'colossus': 'Bozhe Moi (Healthy): +2 defence dice against Physical and Energy for 2 Power; Injured it is free (blanks count)',
 'cyclops': 'Quick Draw (2 Power): 5 defence dice and 2 damage back, against attackers beyond Range 2; Optic Devastation (4 Power) on attacks',
 'domino': 'Probability Manipulation: 1 Power per failure turned into a critical, on defence and attack',
 'emma-frost': 'None for defence (Diamond Form is free when targeted); Telepathic Lash (3 Power) each activation',
 'gambit': 'None for defence; A Little Something Extra (1 Power: a hit becomes a wild) and 52 Card Pickup (3 Power) on attacks; Enhanced Agility (2 Power) hits back',
 'havok': 'None for defence; Cosmic Energy Absorption (an action: +2 Power) feeds Plasma Wave (5 Power)',
 'honey-badger': 'None for defence; Hamstring (3 Power) on attacks',
 'iceman': 'None for defence; Chill (3 Power) on attacks',
 'jean-grey': 'None for defence; Telekinetic Force (9 dice, 5 Power), paid by Latent Psychic Potential',
 'jubilee': 'Fireworks: reroll up to 3 defence dice, 1 Power each; Princess of Pyrotechnics (4 Power) on attacks',
 'logan-the-wolverine': "None for defence; What I Do Isn't Very Nice (3 Power) and Tornado Claw (4 Power) on attacks",
 'magik': 'None for defence (Scrying Mirrors is free, against Mystic); Darkchylde (4 Power) on attacks',
 'multiple-man': 'None for defence; Madrox Monkey Pile! (3 Power, +dice with a Duplicate near the target) on attacks',
 'nightcrawler': 'Unglaublich Acrobatics: +2 defence dice against Physical and Energy for 2 Power; Brimstone Blitz (1 Power) on attacks',
 'phoenix': 'None for defence; Firestorm (6 Power) heals her and nearby allies; Unleashed: Temporal Domination rerolls 3 dice free',
 'professor-x': "None for himself: Professor's Guidance (1-3 Power) rerolls are for allies; Telepathic Lock is free",
 'psylocke': 'Telepathic Precognition: reroll a defence die per Power; Telekinetic Combat Enhancement (+2 Katana dice, 2 Power) on attacks',
 'rogue': 'None for defence; Southern Hospitality (3 Power) and Marvelous Strength terrain throws (3 Power)',
 'shadowcat': "Can't Touch This: +2 defence dice against Physical and Energy for 2 Power",
 'wolverine': 'None for defence; The Best At What I Do (2 Power: move, attack, wilds count double) on attacks',
 'x-23': 'None for defence; Claw Rush (2 Power) and Frenzy follow-ups (2 Power) on attacks',
}

# Claude's reading: (suggested roles, strengths, weaknesses, verdict, always-on rule modelled)
FOCUS = {
 'black-bolt': ('Bodyguard, Tank, Damage Dealer', 'Free Range 4 Energy attack (6 dice) above most Threat 5s; Inhuman reroll on attack and defence; +2 defence dice for 2 Power; extra Power every round.',
   'Mystic is his low defence (3); his guard power (A King Serves His People) is on the Healthy side only.', 'Frontline guard: he takes attacks for allies and is tough enough to keep doing it. Anti-Graviton Field takes him from §tough_rules§ to §tough_real§ attacks to knock out while he saves for Master Punch (§tough_real_pct§ percentile of Threat 5s over a game, §tough_burst_pct§ against a one-round focus), §tough_allin§ if he spends it all on defence. Once Injured he loses the guard and gains the 10-dice Whisper beam.', 'Reroll 1 defence die'),
 'king-black-bolt': ('Tank, Brawler, Damage Dealer, Support', 'Damage reduction and a reroll take him from §tough_stats§ to §tough_real§ expected attacks to knock him out (§tough_stats_pct§ to §tough_real_pct§ percentile of Threat 6s), the toughest of these 28 without spending Power; moves an ally (Telepathic Command), cleanses an Inhuman each round, +2 attack dice for 3 Power, Hit and Run.',
   'For Threat 6 his free attack is small: 5 dice, bottom 4% of Threat 6s, though it is a Beam that can catch a second enemy. His stats alone sit in the bottom fifth of Threat 6s.', 'Striker who is also tough. His toughness needs no Power, so all of it can go on Increase the Volume and Wrath, and he is usually close enough to use his Beam twice an activation: §damage_free§ damage free, §damage_real§ with Power (§damage_real_pct§ percentile of Threat 6s).', 'Reroll 1 defence die, reduce damage by 1'),
 'maximus-the-mad': ('Control, Support, Damage Dealer', 'Neuro-Annihilation is 9 dice with no defence dice added or modified, the top 1% of Threat 4 spenders; Mystic 5 defence; rerolls enemy attack dice; his Leadership rerolls for every ally.',
   'Physical defence 2: against Physical attacks he is in the §weakest_real_pct§ percentile of Threat 4s. Slow to get going without Power.', "Frontline by a hair (Frontline, Striker and Enabler scores within 2 points of each other), with support on the side: his spender carries his damage (§damage_real_pct§ percentile of Threat 4s), and It's Madness lifts him from §tough_rules§ to §tough_real§ attacks to knock out (§tough_allin§ if he spends everything), but only against attackers within Range 3. On the table his Leadership and ally help often matter more.", 'Reroll 1 defence die'),
 'medusa': ('Control, Support, Damage Dealer', "Throws or places enemies (Hair Flip, Split Ends), swaps places with an ally (Royal Decree), enemies can't modify attack dice against her or move through her.",
   'Even 3/3/3 defences (§tough_real_pct§ percentile toughness for Threat 4); her spender costs 6 Power for 7 dice.', 'Striker by the numbers: her free attack with Inhuman rerolls deals §damage_free§ an activation (attacking twice when already in range) and the Bleed from Hair Flip adds about §damage_extra§, §damage_real_pct§ percentile of Threat 4s. Moving pieces is still a big part of her game (Controls, Supports).', 'Reroll 1 defence die'),
 'gorgon': ('Brawler, Taunt, Damage Dealer', 'God Crusher is 8 dice for 4 Power, top 6% of Threat 3 spenders; Charge; free Stun and Shock attacks; takes attacks meant for allies within Range 2.',
   'Low stamina (6+5) for a guard, bottom quarter of Threat 3s; Energy 3 is his softer side.', "Striker with a guard's tools: Charge gives him two attacks most activations, §damage_real_pct§ percentile for damage among Threat 3s, and Taunt draws attacks to him. Keep him next to the piece he protects. At the §tough_burst_pct§ percentile against a one-round focus he is just short of Frontline toughness.", 'Reroll 1 defence die'),
 'karnak': ('Brawler, Damage Dealer, Support (weak)', 'Martial Artist (defence only): when he defends against a Physical or Energy attack from within Range 2, blanks count as successes, so it takes §stats_P§ to §real_close_P§ attacks to knock him out there, top of Threat 3; Meditate gives 2 Power free; his spender adds failures to its successes.',
   'Only 5+5 stamina: his §tough_real_pct§ percentile toughness among Threat 3s rests on Martial Artist, which works only within Range 2 and not against Mystic. Ranged and Mystic attackers punish him.', 'Striker. Commit him close or keep him hidden. Up close, Pinpoint Weakness and Meditate take him from §tough_real_close§ to §tough_allin_close§ attacks to knock out if he spends on defence, and with it he deals §damage_real§ an activation, §damage_real_pct§ percentile of Threat 3s.', 'Reroll 1 defence die; blanks count within Range 2 (Physical and Energy)'),
 'crystal': ('Control, Damage Dealer, Backpoint Sitter, Extract Runner', "Four free attacks with Stun, Slow, Incinerate and push; a second attack for 4 Power; Long speed and Flight; enemies near her can't shake her conditions.",
   'No big spender: every attack is 4 to 5 dice. Even 3/3/3 defences.', 'Runner and Striker: Long speed and Flight make her a good runner (§carry_pct§ percentile mobility while carrying), and Range 4 free attacks with §damage_real_pct§ percentile damage let her fight from the back too.', 'Reroll 1 defence die'),
 'lockjaw': ('Support', 'Teleports himself or an ally within Range 3; gains 3 Power each activation next to an ally; gives allies +1 attack die against a target.',
   "Short speed and a 4-dice attack at Range 2: §damage_real_pct§ percentile for damage, and only that high because its wild inflicts Bleed. Can't win fights alone.", 'Enabler. Pure support: keep an ally beside him.', 'Reroll 1 defence die'),
 'ms-marvel': ('Control, Tank', 'Energy 4 defence and a reroll: §tough_real_pct§ percentile toughness for Threat 3 (§tough_burst_pct§ against a one-round focus); throws small enemies or terrain; Embiggen transforms her.',
   'Her damage needs Embiggen (3 Power): Embiggened for the activation she hits with High Five and rerolls against smaller enemies, which puts her at the §damage_real_pct§ percentile for damage; without Power her 4-dice Morpho-Punch is weak, and she shrinks back at the end of that activation.', 'Frontline with control: even Embiggened she is below average for damage; her value is staying power and moving enemies.', 'Reroll 1 defence die'),
 'quicksilver': ('Extract Runner', 'Long speed plus a Long Advance; rerolls up to 2 defence dice against Physical and Energy; can dodge out of an attack.',
   'Light damage (4-dice free attack); Speedster makes him drop any objective tokens he holds first.', "Runner (§mobility_pct§ percentile mobility, §carry_pct§ while carrying), with a catch: Speedster gets him to a token, not away with it. Can't Catch Me (3 Power) isn't in the numbers, as it depends on where he stands.", 'Reroll up to 2 defence dice (Physical and Energy)'),
 'beast': ('Extract Runner (weak), Secure Specialist (weak), Control', 'Places himself next to his target; Wall Crawler; buys up to 3 defence rerolls with Power; gains Power whenever he rolls a failure.',
   'Energy 2 defence: against Energy he is in the bottom 4% of Threat 3s. Low stamina (6+5).', 'Runner and Enabler, both modest. Pushes and throws put him in the §control_pct§ percentile of Threat 3s for control. §tough_real_pct§ percentile staying power is thin for holding a point, and as a runner he drops from §mobility_pct§ to §carry_pct§ percentile mobility while carrying, since his extra movement comes with attacks. Avoid Energy shooters. Buying rerolls adds 10% to his toughness, 27% if he spends everything, mostly against Physical; against Energy he stays bottom 4% of Threat 3s. The Bleed on his spender lifts his damage to the §damage_real_pct§ percentile.', 'None always-on (rerolls cost Power)'),
 'ronan-the-accuser': ('Brawler, Control, Tank', 'Toughest Threat 4 in the game on stats (§tough_stats_pct§ percentile) with 7+8 stamina; Kree Justice is 8 dice with Stun and Stagger; Judgment protects allies; The Accuser hits back when he goes down.',
   'Physical is his lowest defence (3); his free attacks are only Range 2 to 4 at 5 dice.', 'Frontline with control. He is the toughest Threat 4 on stats; with no defensive rules he drops to the §tough_real_pct§ percentile over a game (§tough_burst_pct§ against a one-round focus), and his attacks inflict §conds_real§ conditions an activation (Stun, Stagger, Shock).', 'None always-on'),
 'black-panther': ('Damage Dealer (weak), Secure Specialist, Extract Runner', 'Vibranium Armor counts blanks against Physical and Energy while Healthy: §stats_P§ to §real_P§ attacks to knock out against Physical; Long speed and Pounce; his Leadership lets every ally reroll for 1 Power.',
   'Mystic has nothing to help it; on his Injured side the armour costs 2 Power. His spender starts at 6 dice and needs Power to grow.', 'Runner first. Long speed and Pounce make him a strong runner (§carry_pct§ percentile mobility while carrying). He only deals real damage when he can spend Power on Kinetic Burst and Mantle: §damage_free§ an activation free, §damage_real§ when he does (§damage_real_pct§ percentile of Threat 4s).', 'Blanks count against Physical and Energy (Healthy side)'),
 'king-tchalla': ('Damage Dealer, Brawler, Retaliator', "4/4/4 defences, Long speed, Bound; free 6-dice Energy attack; Panther's Fury 8 dice with throw and advance; Royal Rebuke punishes attackers within Range 3.",
   'Stamina 7+7 is light for Threat 5 (bottom quarter), and with no defensive rules he is §tough_real_pct§ percentile of Threat 5s once rules count.', 'Striker who hits back: Royal Rebuke punishes anyone attacking him from Range 3, which takes his damage to the §damage_real_pct§ percentile of Threat 5s; but he is fragile for his Threat.', 'None always-on'),
 'killmonger-usurper': ('Brawler, Damage Dealer, Retaliator', "Sturdy on stats (§tough_stats_pct§ percentile of Threat 4s); K'Liluna's Fury adds a die per damage he has taken; Untamed Force hits back; his Leadership gives 3 allies +1 die a round.",
   'His spender starts small (6 dice) and only grows as he takes damage; with no defensive tricks he is §tough_real_pct§ percentile for toughness once rules count.', "Striker who hits back: the late-game spender and Untamed Force's free counter-attack put him in the §damage_real_pct§ percentile for damage among Threat 4s. He moves well enough to run tokens (§carry_pct§ percentile while carrying), but his job is the fight.", 'None always-on'),
 'killmonger': ('Damage Dealer', 'Focused on the Kill: +2 dice on a target he already attacked this turn; Charge; Kill Count rerolls.',
   'Fragile once rules count (§tough_real_pct§ percentile of Threat 4s); Mystic his lower side.', "Striker. Charge and Focused on the Kill (+2 dice on his second attack at the same target) put him in the §damage_real_pct§ percentile for damage among Threat 4s; just don't expect him to survive a focused round.", 'None always-on'),
 'mbaku': ('Brawler', "Among the toughest Threat 4s on stats (§tough_stats_pct§ percentile) with the most stamina (8+7); Wrath of the Jabari is 8 dice with a throw; can't be stunned or pushed by small characters.",
   'Energy 2 defence: against Energy he drops to the bottom 6% of Threat 4s.', 'Striker now that throws count: Wrath of the Jabari throws the defender and Strength of the White Gorilla throws terrain, which puts him at the §damage_real_pct§ percentile for damage. A brawler who isn’t tough: top 5% on stats, yet with no defensive rules he is §tough_real_pct§ percentile once rules count (§tough_burst_pct§ against a one-round focus), and bottom 6% against Energy.', 'None always-on'),
 'okoye': ('Bodyguard, Tank (close range)', 'Martial Artist plus a reroll: when she defends within Range 2 against Physical and Energy, she goes from §stats_P§ to §real_close_P§ attacks to knock out, very tough for Threat 2; takes attacks for allies within Range 2.',
   'Only 4+4 stamina; at range she is an ordinary Threat 2.', 'Frontline guard: a cheap Bodyguard that actually survives, especially at close range.', 'Reroll 1 defence die; blanks count within Range 2 (Physical and Energy)'),
 'shuri': ('Backpoint Sitter (weak), Control, Support', 'Range 5 attack that pushes; Sonic Crush stuns; Upgrades lets allies within Range 4 reroll; gains Power on failures.',
   "Her Range 5 attack deals at most 1 damage, so she isn't a damage source; below-average toughness (§tough_real_pct§ percentile of Threat 3s).", "Backline Enabler. Range 5 and Upgrades suit the back point, but at the §tough_real_pct§ percentile for toughness she can't hold it under pressure. Ignore her 6-dice attack in damage comparisons: it is capped at 1.", 'None always-on'),
 'black-panther-chosen-of-bast': ('Pay to Flip Specialist, Damage Dealer, Extract Runner', "Stealth; enemies can't modify attack dice against him; rerolls anything when interacting with objectives; Mystic attacks.",
   "Fragile for Threat 3 (§tough_real_pct§ percentile once rules count), so he can't sit on what he takes.", "Runner, Thief and Striker: Insight of the Ancients makes interacting cheap, Spirit Predator's Finisher follow-up makes him §damage_real_pct§ percentile for damage among Threat 3s, and Pounce with Wall Crawler puts him in the §carry_pct§ percentile for mobility while carrying despite Medium speed.", 'None always-on'),
 'storm': ('Backpoint Sitter, Control, Damage Dealer', 'Can only be targeted from within Range 3; Flight; Hurricane ignores line of sight and cover; +2 attack dice for 2 Power; throws small enemies.',
   'Her Leadership is for Uncanny X-Men, not Wakanda; light free attacks (4 dice).', 'Backline Striker. Hurricane is an Area attack that ignores line of sight and cover and often catches a second enemy; with Eye of the Storm that puts her in the §damage_real_pct§ percentile of Threat 3s for damage.', 'None always-on'),
 'toad': ('Extract Runner', 'Interacts from Range 2; Hop places him; Slippery advances after he is hit; can take an Asset or Civilian from an ally.',
   'Threat 2 toughness and damage.', 'Runner (§carry_pct§ percentile mobility while carrying, and he interacts from Range 2).', 'None always-on'),
 'ghost-spider': ('Support, Control, Extract Runner', 'Life Saver pulls an ally out of an attack from Range 4; Web Line; Long speed; Spider Technique advances after hitting.',
   'Fragile: 6+5 stamina and no defensive rules, the §tough_real_pct§ percentile of Threat 3s once rules count.', 'Runner, not a point sitter. She is the most fragile Threat 3 (§tough_real_pct§ percentile toughness) but among the most mobile pieces in the game (§mobility_pct§ percentile, §carry_pct§ while carrying), so she should move, not sit on a point.', 'None always-on'),
 'ultimate-spider-man': ('Extract Runner, Control, Durable, Retaliator', 'Ultimate Spider-Sense rerolls 2 defence dice, failures included: §tough_stats§ to §tough_rules§ attacks to knock out, §tough_real§ once his Shocks count; Stealth; Long speed and Web Swing; Mastered Venom Blast is 8 dice with Shock and Stun, top 11% of Threat 4 spenders.',
   'Mystic 3 is his gap; light stamina (7+6).', 'Runner who can also fight. Spider-Sense with Shocked attackers makes him §tough_real_pct§ percentile for toughness, hard to pin down rather than a piece that stands in front. The free Swinging Strike counter (You Did You) means he hits back, and Mastered Venom Blast with the counter puts him in the §damage_real_pct§ percentile for damage.', 'Reroll up to 2 defence dice, failures included'),
 'blue-marvel': ('Damage Dealer, Tank, Support', 'Failures count as successes when he attacks and defends: free attack 2.2 to 3.0 expected damage; rerolls for allies within Range 3; Flight; throws.',
   'Least stamina of any Threat 5 here (7+6, bottom 4%). Without Power he is only around the Threat 5 average.', 'Striker who can also hold the front, but his toughness costs Power: Anti-Matter Barrier takes him from §tough_rules§ to §tough_real§ attacks to knock out while he saves for Let Loose (§tough_real_pct§ percentile of Threat 5s), and to §tough_allin§, §tough_allin_pct§ percentile and the toughest of these 28, if he spends it all on defence. It covers allies within Range 3 too.', 'Failures count as successes'),
 'angela': ('Damage Dealer, Extract Runner', "Sturdy on stats (§tough_stats_pct§ percentile of Threat 5s); Long speed, Flight, Pursuit and a place after her attack; Heven's Wrath adds dice equal to the defender's Threat (9 dice against a Threat 4), and a critical, wild and hit in it buys a free extra attack (Cleave); extra Power every round.",
   'Her spender is weak against cheap targets; with no defensive rules she is §tough_real_pct§ percentile for toughness once rules count.', 'Runner and Striker.', 'None always-on'),
 'omega-sentinel': ('Extract Runner, Secure Specialist (weak), Pay to Flip Specialist', 'Picks a Nano-Shift each Power Phase: +2 dice against Physical (Hardened Carapace) or Energy (Plasmatic Cloaking, with Stealth) takes her from §stats_P§ to §real_P§ attacks to knock out on that type, or 2 attack rerolls and no being pushed by Mystic attacks or enemy powers (Electrostatic Pole), which lifts her damage to the §damage_real_pct§ percentile; both attacks can be Physical or Energy; Cyberpathy rerolls and Power on Secure points; Long speed, Flight, Charge.',
   'One mode at a time: defence against one type, or attack rerolls, not both; nothing against Mystic; raw stats bottom 7% of Threat 4s.', 'Runner, Thief and Striker: free interacts and §carry_pct§ percentile mobility while carrying. Shift to the defence for what is attacking her, or to Electrostatic Pole when she is the one attacking (or facing Mystic); Omega Cycle (2 Power) switches when she is targeted, §tough_rules§ to §tough_real§ attacks to knock out (§tough_allin§ if she spends everything); still only §tough_real_pct§ percentile of Threat 4s, too fragile to hold a point under pressure.', '+2 defence dice against the type she chooses'),
 'hulkbuster': ('Tank (weak), Control', '14 Healthy stamina plus damage reduction: §real_P§ attacks to knock out against Physical; refuses pushes and throws; turns into Iron Man (Hulkbuster) when Injured and can rebuild for 10 Power.',
   "The Iron Man side is fragile (2/2/3, 6 stamina, KO'd instead of Dazed).", "Frontline. §tough_real§ attacks to knock out is a lot, but Threat 6 is a small, tough band: §tough_real_pct§ percentile, §tough_burst_pct§ against a one-round focus, and the Iron Man side drops fast. Refusing pushes and throws isn't in the numbers.", 'Reduce damage by 1 (Healthy); Injured rerolls 2 (Physical and Energy)'),
 # Uncanny X-Men, hand-written 16 Dec 2026 from the cards on Jarvis Protocol (read that day, both sides and forms)
 'angel': ('Control, Support, Extract Runner', 'Moves pieces for 2 Power each: Air Lift places a Size 2 ally within Range 2 after his move, Hostile Takeover pulls an enemy toward him (§control_pct§ percentile control, §support_pct§ support among Threat 3s); Flyby is a Range 3 Beam that places him beside the last target; Avenging Angel throws and Stuns; Flight, Healing Factor.',
   'Even 3/3/3 with 6+6 stamina: §tough_real_pct§ percentile over a game but §tough_burst_pct§ against a one-round focus, because Healing Factor only helps if he survives the round. Middling damage (§damage_real_pct§ percentile).', 'Runner and Enabler. His value is moving an ally into place and dragging an enemy off a point, not fighting: keep him out of focus range and spend his Power on Air Lift and Hostile Takeover.', 'Healing Factor 1'),
 'bishop': ('Damage Dealer, Secure Specialist, Control', "Return With Interest picks its type to hit the target's weakest defence and grows to 10 dice with spare Power (§damage_real_pct§ percentile damage among Threat 4s); Mutant Energy Absorption turns his defence wilds into cancelled enemy successes and Power; Absorbed Energy Conversion throws terrain or a Size 4 enemy; immune to Incinerate, Poison and Stun.",
   'His free XSE Blaster is weak (§damage_free_pct§ percentile), so his damage needs 5+ Power; Overload costs him 1 damage at 8+ Power in the Cleanup Phase (not in the numbers); Medium speed and §tough_real_pct§ percentile toughness.', 'Holder and Striker: a Power battery who saves up and unloads. Mutant Energy Absorption feeds him Power while he holds a point, and Return With Interest turns it into one big hit, §damage_free§ an activation free, §damage_real§ when he spends. Spend before you reach 8.', 'Wilds in his defence roll cancel attacker successes'),
 'cable': ('Damage Dealer, Support', "Range 5 Plasma Rifle with 2 rerolls within Range 3; Askani'Son is a 7-dice Area attack that heals him for each enemy it damages; Telekinetic Shield gives him or an ally within Range 3 +2 defence dice; extra Power every round; X-Force Leadership.",
   'Short speed; light for Threat 5 against a one-round focus (§tough_burst_pct§ percentile; his heal needs him to survive to attack again); his damage is only §damage_real_pct§ percentile of Threat 5s.', 'Enabler. Telekinetic Shield takes him from §tough_rules§ to §tough_real§ attacks to knock out (§tough_allin§ all-in), and it covers allies too, so his Power is best spent protecting whoever is on the point. Plasma Rifle at Range 5 lets him help from the back.', 'Extra Power every round'),
 'colossus': ('Taunt, Tank, Secure Specialist', 'Organic Steel cuts every hit by 1 and stops enemy pushes; Bozhe Moi adds 2 defence dice against Physical and Energy (free on his Injured side): §real_P§ attacks to knock out against Physical (§tough_real_pct§ percentile toughness of Threat 4s, §obj_secure_pct§ for Secure); Big Brother takes an attack meant for an ally when he is within Range 2 of the attacker, or moves him toward it.',
   'Low damage: §damage_real_pct§ percentile of Threat 4s, and his free attack is a 5-dice Range 2 Strike. Mystic 3 is his gap (§real_M§ attacks to knock out). Medium speed, Size 3.', 'Holder and Frontline: one of the best Threat 4s for standing on a point. Bozhe Moi on the Healthy side is the only Power he needs for defence; the rest goes on X-Slam to Stun, Playing Catch, or Big Brother to protect a fragile ally.', 'Reduce damage by 1; Injured, blanks count against Physical and Energy'),
 'cyclops': ('Support, Control, Backpoint Sitter', 'X-Men Blue Leadership: when an ally damages an enemy, another ally within Range 5 gains 1 Power; Optic Blast pushes and its Speed of Sight fires a second Optic Blast at another target; Field Leader advances an ally; Hit and Run; Quick Draw rolls 5 defence dice against attackers beyond Range 2 and hits back for 2.',
   'Fragile once rules count (§tough_real_pct§ percentile of Threat 4s): Quick Draw does nothing against attackers within Range 2. Medium speed and no movement beyond Hit and Run.', 'Backline Enabler: a leader who keeps Power flowing and pushes enemies off points from Range 4 (§damage_real_pct§ percentile damage). Keep him at range, where Quick Draw works; up close he is easy to remove.', 'None always-on'),
 'domino': ('Tank, Damage Dealer', 'Things Tend To Go My Way: enemies roll no extra dice for criticals when she attacks or defends; Probability Manipulation turns a failure into a critical for each Power spent; Grenade Bounce ignores line of sight and cover; Automatic Pistols fire twice on a hit.',
   "Only 5+6 stamina and 3/3/3: bottom fifth of Threat 3s on stats (§tough_stats_pct§ percentile). Her toughness costs Power, which then isn't spent on Lucky Shot (§damage_real_pct§ percentile damage).", 'Frontline by the numbers: Probability Manipulation takes her from §tough_stats§ to §tough_real§ attacks to knock out (§tough_real_pct§ percentile of Threat 3s, §tough_burst_pct§ against a one-round focus). Her Power is the swing: on defence she lasts, on attack she adds criticals and Lucky Shot.', 'Enemies add no dice for criticals against her'),
 'emma-frost': ('Backpoint Sitter, Control, Support', 'Turns into Diamond form for free when targeted (5/5/4, blanks count against Mystic, immune to Bleed, Incinerate, Poison and Stun): §tough_real§ attacks to knock out, §tough_real_pct§ percentile of Threat 4s, §obj_secure_pct§ for Secure; Telepathic Lash deals damage without an attack roll; Power Inhibition stops enemy reactive powers and Team Tactics in her activation; Shield Mind protects allies within Range 4.',
   "Diamond form ends at the end of her next activation, or at its start if she drops all her Power to switch back, and can't play Team Tactic cards. Damage is modest (§damage_real_pct§ percentile).", 'Backline and Frontline: very hard to remove from a point. Plan her activation around the switch: Diamond form gives Diamond Strike, Shatter and throws; Normal gives Telepathic Lash (3 Power) each activation, which is where the model spends her Power.', 'Diamond form when targeted (free)'),
 'gambit': ('Damage Dealer, Retaliator', "The Cards Always Be In My Favor: every wild counts as 2 successes on attack, defence and dodge; A Little Something Extra turns a hit into a wild for 1 Power; Kinetic Ace's Explosive and 52 Card Pickup's Beam catch extra enemies; Enhanced Agility deals 1 damage back and moves him after he is attacked.",
   'Only 5+6 stamina and 3/3/3 (§tough_real_pct§ percentile toughness of Threat 3s); no defensive power to spend on.', 'Striker: §damage_real§ an activation, §damage_real_pct§ percentile of Threat 3s, about §damage_extra§ of it from splash damage to other enemies. Cheap, hits hard and goes down fast, so trade him for something bigger.', 'Wilds count as 2 successes'),
 'havok': ('Damage Dealer, Extract Runner', 'Plasma Wave is a 7-dice Beam that Incinerates everyone it hits and Pierces on wilds; Plasma Dispersion turns a die into a hit for each wild; Cosmic Energy Absorption gains 2 Power as an action; Blast Off places him; X-Factor Leadership; immune to Incinerate.',
   'No defensive rules on 3/4/4 with 7+6 stamina: §tough_real_pct§ percentile of Threat 4s, and Physical is his gap (§real_P§ attacks to knock out).', 'Runner and Striker: one of the hardest hitters at Threat 4 (§damage_real§ an activation, §damage_real_pct§ percentile), with Blast Off for objectives (§carry_pct§ percentile mobility while carrying). He dies quickly, so strike first.', 'A die becomes a hit for each wild'),
 'honey-badger': ('Taunt, Control, Damage Dealer', "Claw Slash and Hamstring stack Bleed and Slow (§conds_real§ conditions an activation), §damage_real_pct§ percentile damage for Threat 2; Too Dangerous to Ignore takes attacks for allies within Range 2; Hamstring's wild advances her Medium; Healing Factor.",
   "Can't contest or interact with Secure objectives; 3/2/2 with 5+4 stamina. Anklebiter (an enemy within Range 1 of her rolls 1 fewer defence die against her allies) isn't in the numbers.", "Striker and cheap guard: a Threat 2 that hits like a 3 and makes the enemy deal with her. Pair her with X-23 (Lil' Sis) and keep her off Secure missions.", 'Healing Factor 1'),
 'iceman': ('Support, Control', 'Cold Snap: enemies that end a move or attack within Range 2 are Slowed, or take 1 damage if already Slow; Freezing Blast is a Range 3 Beam that Slows and gains Power; Ice Slide places an ally within Range 2 after his move; Freeze and Fade attacks then moves.',
   'No defensive rules: §tough_real_pct§ percentile toughness of Threat 3s despite 4/3/3 stats; Medium speed with little movement of his own.', 'Enabler who zones: Cold Snap punishes enemies that come near his point, and Ice Slide moves an ally. Damage is middling (§damage_real_pct§ percentile); his Power goes on Chill or Ice Slide.', 'None always-on'),
 'jean-grey': ('Control, Support, Damage Dealer', 'Latent Psychic Potential: 2 extra Power every round; Telekinetic Force is 9 dice that throws the defender and splashes damage; throws terrain (Battlefield Manipulation) and pushes Activated characters (Matter Transmutation); Shield Mind protects allies within Range 4; Flight; Mystic 5.',
   "Her free Psionic Bolt is small for Threat 5 (§damage_free_pct§ percentile); no defensive powers, so she is §tough_real_pct§ percentile toughness of Threat 5s, with Physical 3 her gap (§real_P§ attacks to knock out). Sap Power isn't in the numbers.", 'Enabler: control first (§control_pct§ percentile of Threat 5s). The extra Power pays for Telekinetic Force most activations (§damage_real§ an activation), but she needs cover from big Physical hitters.', 'Extra 2 Power every round'),
 'jubilee': ('Support', 'Fireworks: up to 3 defence rerolls for herself or an ally within Range 2; Princess of Pyrotechnics attacks again for free on a wild and hit; Lumikinetic Blast Stuns at Range 4; gains Power when she rolls a critical; Wolverine! passes an attack to a nearby James Logan Howlett.',
   "2/3/3 with 4+4 stamina; she drops every objective token she holds whenever she rolls a critical (any roll), so she can't carry.", 'Enabler: a cheap support piece whose Fireworks rerolls make a nearby holder harder to remove. Do not give her tokens.', 'None always-on'),
 'logan-the-wolverine': ('Brawler, Damage Dealer', "X-Slash places him beside the defender and Pierces; Tornado Claw is a 7-dice Beam with Bleed; What I Do Isn't Very Nice attacks again and throws; On the Hunt rerolls 2 attack dice with no ally within Range 3; Healing Factor 2; immune to Stun; counts as Size 3 for throws.",
   'Mystic 2 (§real_M§ attacks to knock out); his §tough_real_pct§ percentile toughness over a game is mostly healing, so against a one-round focus he is §tough_burst_pct§ percentile. Get Out of My Head! damages his allies within Range 3 when a Mystic attack hurts him (not in the numbers).', 'Striker: §damage_real§ an activation, §damage_real_pct§ percentile of Threat 4s, and he gets himself into range. Send him alone after a target (On the Hunt) and keep Mystic attackers off him.', 'Healing Factor 2; On the Hunt rerolls'),
 'magik': ('Damage Dealer, Extract Runner', "Darkchylde adds the failures in both rolls to her successes and inflicts Bleed and Incinerate; Soulsword Pierces; Bolts of Oshtur Hexes at Range 4; Limbo Step places her up to Range 3; Scrying Mirrors cancels Mystic attackers' successes on wilds and gives her Power; immune to Incinerate.",
   '3/3/4 with 6+6 stamina: §real_P§ attacks to knock out against Physical, §weakest_real_pct§ percentile on her weak side.', 'Runner and Striker: §damage_real_pct§ percentile damage and §carry_pct§ percentile mobility while carrying, one of the best Threat 3s at both. Limbo Step and Darkchylde compete for her Power.', "Wilds cancel Mystic attackers' successes"),
 'multiple-man': ('Grunt Parent, Extract Runner, Secure Specialist', "Kinetic Duplication: a Duplicate appears when he is damaged; Duplicates add an extra attack, take some enemy attacks and give him Power; Strike rerolls 2 and Madrox Monkey Pile adds 2 dice with a Duplicate near the target; Follow the Leads throws himself; Duplicate Reabsorption takes a Duplicate's Extract token and heals up to 3; X-Factor Leadership.",
   "4/3/3 with 6+7 stamina and no defensive powers. Duplicate Reabsorption's heal isn't in the numbers yet, so his §tough_real_pct§ percentile toughness understates him.", 'Runner and Thief: Follow the Leads and Duplicates passing tokens make him a strong Extract piece (§obj_extract_pct§ percentile), with §damage_real_pct§ percentile damage from the extra attacks.', 'Duplicates (Grunt)'),
 'nightcrawler': ('Extract Runner, Damage Dealer', 'BAMF! places him up to Range 3, Puff of Smoke places him again after each attack, and Brimstone Blitz adds a die per Place this turn; Unglaublich Acrobatics adds 2 defence or dodge dice against Physical and Energy; Stealth beside terrain; Wallcrawler.',
   'Low damage for Threat 4 (§damage_real_pct§ percentile); Mystic 3 with nothing to help it (§real_M§ attacks to knock out).', 'Runner: §carry_pct§ percentile mobility while carrying. Acrobatics lifts him from §tough_rules§ to §tough_real§ attacks to knock out, but his Power also pays for BAMF!, so he dodges fights rather than winning them.', 'Stealth within Range 1 of terrain'),
 'phoenix': ('Damage Dealer, Support, Control', 'Bolts of Flame is a free 6-dice attack (§damage_free_pct§ percentile of Threat 6s); Firestorm hits everything in Area 3 and heals her and her allies in it; Rejuvenating Flames heals 2 and a condition; throws enemies up to Size 5; Flight, Peerless; when she would flip Injured (or holds 3 Phoenix tokens) she becomes Phoenix Unleashed: 13 stamina, Temporal Domination rerolls, Phoenix Blast fed by destroyed terrain.',
   "Phoenix Unleashed is KO'd once she reaches 5 Phoenix tokens (taken as 3 activations), rolling dice that damage every character within Range 5, allies included; Unleashed is Short speed and Size 4. Rejuvenating Flames on herself isn't in the numbers yet.", 'Striker: §damage_real§ an activation (§damage_real_pct§ percentile of Threat 6s), with heals for her squad. The Unleashed side is a timer: use it to hit hard before it burns out.', 'Extra Power every round'),
 'professor-x': ('Backpoint Sitter, Support', "Telepathic Lock: attackers use his Mystic 6 whatever their attack's type unless they pay 2 Power; can't be pushed or advanced by Mystic attacks or enemy powers; Xavier's School Leadership gives an ally 1 Power when another spends on a superpower; Professor's Guidance rerolls up to 3 dice for an ally within Range 4.",
   'The lowest damage at Threat 4 (§damage_real_pct§ percentile); Physical and Energy 2 when the attacker pays to get past Telepathic Lock; Medium speed.', 'Backline Enabler: a point sitter that costs the enemy Power to hit (§tough_real_pct§ percentile toughness, taken as half the attackers paying) and that spends his own Power on allies.', 'Telepathic Lock (Mystic defence unless the attacker pays 2)'),
 'psylocke': ('Damage Dealer, Extract Runner', 'Martial Artist within Range 2 against Physical and Energy and Telepathic Precognition rerolls take her from §stats_P§ to §real_close_P§ attacks to knock out up close; Stealth; Telekinetic Katana picks Energy or Mystic and drains Power on wilds; Psi-Bow advances her; Psionic Assault Stuns.',
   'Damage is average (§damage_real_pct§ percentile); ranged attackers get past Martial Artist.', 'Runner: §carry_pct§ percentile mobility while carrying, and hard to shift up close. Her Power is split between rerolls and Telekinetic Combat Enhancement; spend on defence when she holds a token.', 'Martial Artist within Range 2; Stealth'),
 'rogue': ('Brawler, Control', "Kree-Mutant Physiology cuts every hit by 1 (§tough_real_pct§ percentile toughness of Threat 4s); Charge; Southern Hospitality and Marvelous Strength throw characters and terrain; Mutant Absorption drains up to 5 Power and deals damage for what the target can't pay; Absorbing Strike picks Physical or Energy and steals Power; Flight.",
   "Weak free attack (§damage_free_pct§ percentile) and §damage_real_pct§ percentile damage. Mutant Absorption and Sap Power aren't in the numbers (the duel's enemy has no Power).", 'Frontline who controls: hard to remove and moves enemies off points (§control_pct§ percentile control). She is better against Power-hungry characters than the numbers show.', 'Reduce damage by 1'),
 'shadowcat': ('Extract Runner, Support', "Long speed, Phase Rush and wild Places: §carry_pct§ percentile mobility while carrying; Can't Touch This gives her or an ally within Range 2 +2 defence or dodge dice and undoes pushes and throws; Phasing Strike and Intangible Assault stop the defender's criticals counting; Stealth.",
   '3/3/3 with 6+6 stamina; §tough_real_pct§ percentile toughness when she saves Power for movement.', "Runner and Enabler: one of the best token carriers at Threat 3. Can't Touch This takes her to §tough_allin§ attacks to knock out if she spends it all, and can protect a holder instead.", 'Stealth'),
 'wolverine': ('Brawler, Damage Dealer', 'Adamantium Slash Bleeds and Pierces on wilds (free attack §damage_free_pct§ percentile of Threat 4s); The Best At What I Do moves and attacks with wilds counting double; Berserker Barrage places him beside the target and throws; Healing Factor 2; immune to Stun; Injured, Wild Rage adds an attack die per damage on him and he is also immune to Stagger.',
   "Mystic 2; against a one-round focus he is §tough_burst_pct§ percentile (the healing needs time); Injured he can't hold or interact with objective tokens.", 'Striker: §damage_real_pct§ percentile damage among Threat 4s. Send him at the enemy, not at objectives, especially once Injured.', 'Healing Factor 2; Wild Rage (Injured)'),
 'x-23': ('Damage Dealer', 'Adamantium Slash Bleeds and Pierces, among the best free attacks at Threat 3 (§damage_free_pct§ percentile); Frenzy attacks again after a Daze or KO; Claw Rush advances her Medium; Assassin Training rerolls a die; Healing Factor 2; Big Sis to Honey Badger.',
   '3/3/2 with 5+5 stamina: bottom of Threat 3 on stats (§tough_stats_pct§ percentile) and §tough_burst_pct§ percentile against a one-round focus.', 'Striker: §damage_real§ an activation (§damage_real_pct§ percentile of Threat 3s) mostly without spending Power, so her Power can go on Claw Rush and Frenzy. Commit her where she can finish something.', 'Healing Factor 2; reroll 1 attack or defence die'),
}

by = {c['slug']: c for c in rows}

def power_fields(s, eff, close, raw):
    # field_rows.json (field_build.py): every card simulated with its rules and Power, compared with same-Threat cards
    r = FR[s]
    return dict(tough_stats=r['tough_stats'], tough_rules=r['tough_rules'], tough_real=r['tough_real'], tough_allin=r['tough_allin'],
                tough_rules_close=r['tough_rules_close'] or r['tough_rules'], tough_real_close=r['tough_real_close'] or r['tough_real'],
                tough_allin_close=r['tough_allin_close'] or r['tough_allin'],
                rules_gain_pct=round(100 * (r['tough_rules'] / r['tough_stats'] - 1)),
                gain_real_pct=round(100 * (r['tough_real'] / r['tough_stats'] - 1)), gain_allin_pct=round(100 * (r['tough_allin'] / r['tough_stats'] - 1)),
                free_damage_rules=r['damage_free'], damage_real=r['damage_real'], damage_extra=r['damage_extra'], spender_share=r['spender_share'],
                tough_stats_pct=r['tough_stats_pct'], tough_rules_pct=r['tough_rules_pct'], tough_real_pct=r['tough_real_pct'], tough_allin_pct=r['tough_allin_pct'],
                tough_burst=r['tough_burst'], tough_burst_pct=r['tough_burst_pct'], heals=r['heals'],
                conds_real=r['conds_real'], inflicts=r['inflicts'],
                mobility=r['mobility'], mobility_pct=r['mobility_pct'], obj_tricks=r['obj_tricks'],
                damage_real_pct=r['damage_real_pct'], weakest_real=r['weakest_to'], weakest_real_pct=r['weakest_real_pct'], power_rule=POWER[s])


# Numbers in the FOCUS texts are written as §field§ (or §slug|field§) and filled from field_rows.json, so they follow every re-run.
# _pct fields print as ordinals; real_P / stats_E / allin_close_M etc. are hits to KO against one attack type (scaled like the totals).
import re as _re, os as _os, sys as _sys
_FIELD = json.load(open('field/field.json')) if _os.path.exists('field/field.json') else {}
def _per_type(k, var, t, close=False):
    _sys.path.insert(0, 'field'); from metrics import exp_dmg; import fieldsim as FS
    c = FS.BYKEY[k]; S = _FIELD
    a = c['H']['st'] / exp_dmg(6, c['H'][t]) + c['I']['st'] / exp_dmg(6, c['I'][t])
    sv = S[k][var]['close'][t] if close else S[k][var]['tough'][t]
    return a * sv / S[k]['stats']['tough'][t]
def _ord(n):
    n = int(round(n)); return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"
def fill(s, text):
    def one(m):
        k, f = m.group(1).split('|') if '|' in m.group(1) else (s, m.group(1))
        pt = _re.fullmatch(r'(stats|rules|real|allin)(_close)?_([PEM])', f)
        v = _per_type(k, pt.group(1), pt.group(3), bool(pt.group(2))) if pt else FR[k][f]
        return _ord(v) if f.endswith('_pct') else f'{v:.1f}'
    return _re.sub(r'§([^§]+)§', one, text)

focus = []
for s, (sug, st, wk, verdict, rule) in FOCUS.items():
    st, wk, verdict = fill(s, st), fill(s, wk), fill(s, verdict)
    c, e = by[s], E.get(s)
    raw = eff = close = None
    if e:   # effective.json covers the first 28 only; the duel's field_rows.json is what the page uses
        raw = sum(e['raw'].values()) / 3; eff = sum(e['eff']['range'].values()) / 3; close = sum(e['eff']['close'].values()) / 3
    if s == 'omega-sentinel' and e:  # +2 dice covers one chosen type at a time, so only one of Physical/Energy gains
        eff = close = (e['eff']['range']['P'] + e['raw']['E'] + e['raw']['M']) / 3
    focus.append(dict(slug=s, name=c['name'], group=grp[s], threat=c['threat'], roles_now=c['roles'], job=FR[s]['job'], traits=FR[s]['traits'],
        job_why=FR[s]['job_why'],
        spender_damage_rules=round(e['sp_eff'], 2) if e else None, always_on_rule=rule,
        **power_fields(s, eff, close, raw),
        strengths=st, weaknesses=wk, verdict=verdict))

now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
code = lambda f: open(f).read()
json.dump(dict(rows=rows, meta=[
    dict(label='metrics.py', value=code('metrics.py'), type='code', lang='python'),
    dict(label='build_data.py', value=code('build_data.py'), type='code', lang='python'),
    dict(label='Input', value='Jarvis Protocol character cards (/api/characters), read 7 Dec 2026; 239 characters with stats, grunts and unreleased cards left out'),
]), open('characters.json', 'w'), ensure_ascii=False)
json.dump(dict(rows=focus, meta=[
    dict(label='effective.py', value=code('effective.py'), type='code', lang='python'),
    dict(label='sim.py', value=code('sim.py'), type='code', lang='python'),
    dict(label='build_data.py', value=code('build_data.py'), type='code', lang='python'),
    dict(label='Input', value='characters.json plus each card\'s full text from Jarvis Protocol, read 7 Dec 2026 (Uncanny X-Men read again 16 Dec 2026). Strengths, weaknesses and role verdicts are Claude\'s reading of the cards against the numbers.'),
]), open('focus.json', 'w'), ensure_ascii=False)
# The characters page (T3RYF4gCEAkoT4muBpvhdL) is built around Matthew's rosters: it takes only the Inhumans, Wakanda and splash rows.
# Game Day's Characters tab (cards_stage.py) reads focus.json, every hand-written summary.
json.dump(dict(rows=[f for f in focus if f['group'] in ('Inhumans', 'Wakanda', 'Your splashes')], meta=json.load(open('focus.json'))['meta']),
          open('focus_page.json', 'w'), ensure_ascii=False)
print(len(rows), len(focus), now)
import collections; print(collections.Counter(f['job'] for f in focus))
