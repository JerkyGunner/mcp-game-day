"""Power-aware duel for every character and alternate form (245 cards), from the rule codes in cards.txt.

cards.txt: one line per card (slug[/form]#threat#name#healthy#injured), each side "P,E,M,stamina|rule codes|attacks".
Rule codes were assigned by reading every card's superpower text (Jarvis Protocol, 7 Dec 2026); OVERRIDES below add
what the card-text pass left to hand-modelling (the 28 Inhumans/Wakanda/splash characters, transformations, one-offs).

Same duel as sim.py: plain 6-dice attacker of one type, twice a round; own activation in between; Power from the rulebook
(1 a round, 1 per damage suffered, max 10) plus card extras. Variants: stats, always (always-on rules), real (Power on
defence while keeping a spender's cost, best affordable attack), allin (all Power on defence, free attack only).
Each is run at range (attacker beyond Range 2) and, where a rule depends on it, up close.

Codes (defence): rr{n}[f]@T~C free rerolls (n=99 any number, f=failures too), rrall reroll the whole roll when it is poor,
rrnb reroll all if no block, bl@T~C blanks succeed, fs failures succeed, w2@T wilds count 2, wc@T each defence wild
cancels an attack success (+1 Power), nc attacker rolls no extra dice for criticals, wb attacker wilds become blanks,
ef enemy failures add to defence, echo one die to block per attacker critical, db{n}@T~C extra dice, dr{n} reduce damage
(min 1), dr{n}z reduce (no minimum), eth Physical damage of 2+ becomes 1, heal1 remove 1 damage after a damaging attack,
hact1 remove 1 at start of activation, myst may defend with Mystic (attacker pays 2 half the time), ad1~c attacker -1 die.
Paid: $cost + code (pre-roll: db, bl, f5 (roll 5 dice instead), mbl (Mystic defence + blanks); post-roll: rr, rrall, er{n}[h]
(reroll attacker's successes, h = in range half the time), dr, heal, fs), pr{n} reroll per Power (up to n), pwb wild->blank
per Power, ppm failure->critical per Power, $4bf Binary Form (+2 attack and defence dice until next activation).
T = types (P, E, M), C = c (within Range 2) / f (beyond Range 2) / h (half the time).
Power: pp{n} Power Phase, gD on being damaged, gC/gF/gB/gK a roll with a critical/failure/block/blank, gT when targeted,
gEF/gEC attacker rolls a failure/critical, gS{n}/gE{n} start/end of activation, gA{n} an action that gains Power, gO after
dealing damage. Attack: ar{n} rerolls, ara any number, af failures succeed, aw2 wilds count 2, afury{k} +1 die per k damage,
$cost ab{n} +n dice to the next attack, ab3 +3 dice (after moving). Attacks "dice:cost[:d|:1][:cap1][:fs][:ra][:rr{n}]".
"""
import json, os, re, sys, numpy as np

rng = np.random.default_rng(23)
NG = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 10000
ENEMY = 6
ATT = np.array([1, 1, 1, 1, 0, 0, 0, 0], bool)
DEF = np.array([1, 1, 0, 0, 1, 0, 0, 0], bool)

# Hulkling, Speed and Wiccan (read on Jarvis Protocol and AMG's card pictures, 30 Dec 2026; released 29 Jan 2027). They are measured
# against the existing field but don't join it (its defence spread, reach median and percentile pools) until the next full rebuild,
# so nobody else's figures move.
#   Hulkling: Excelsior adds dice equal to the defender's Mystic defence (taken as 3: 8 dice), its throw (wild and block, 41%) hits
#     something half the time (tc21); Kree Strength $3xt57 (terrain within Range 3 85%, Size 3 95%, an enemy in a Medium line 70%).
#     Skrull Heritage (no enemy reactive superpowers or tactics in his activation) isn't counted: the duel's plain attacker has none.
#   Speed: Molecular Acceleration $2db2. Super Cyclone at 7 dice (one enemy in range; each more adds one).
#   Wiccan: Reality Manipulation as Cruel Twist (ctw) plus a die for each critical the defender rolls (about 0.4: bd21).
#     Chaos Magic, a quarter each: remove 1 damage (hx25), 1 Power (ps38 at about 1.5 attacks a round), a condition (conds_raw), a
#     Range 1 Place (Control only). Bestow Power counts as Support, not damage.
NEW_CARDS = {'hulkling', 'speed', 'wiccan'}
OVERRIDES = {   # extra codes per side ('h', 'i' or 'b' both), from hand-reading the cards
 'okoye': {'b': 'rr1 bl@PE~c'},
 'shuri': {'b': 'bsh'},   # Super Genius: count blocks instead of hits (1 Power, when it helps; 9 Dec)
 'karnak': {'b': 'wk', 'atk': '5:0:d 7:4:flaw'},
 'black-panther': {'h': 'bl@PE', 'atk': '5:0:d 6:3:spW14 7:4:spW14 8:5:spW14 9:6:spW14'},   # Kinetic Burst's Explosive Force (8 Dec)
 'ultimate-spider-man': {'b': 'rr2f'},
 'omega-sentinel': {'b': 'om'},
 'hulkbuster': {'h': 'dr1 pp1 hb', 'i': 'hb'},
 'maximus-the-mad': {'b': '$2er2h'},
 'king-tchalla': {'atk': '6:0:d:rr2:rq50 6:3:d:rr4 8:4'},
 'killmonger-usurper': {'atk': '5:0:d 4:0:1 6:3:fury'},   # Covert Armament back in (9 Dec)
 'black-panther-chosen-of-bast': {'atk': '5:0:d 7:4:fin'},
 'storm': {},   # Eye of the Storm ($2ab2) is already on the card line (duplicate removed 9 Dec)
 # A-Force card check (14 Dec 2026, Matthew asked; all 23 cards read again on Jarvis Protocol, both sides)
 # Domino: Things Tend To Go My Way (enemies roll no extra dice for criticals) and Probability Manipulation (1 Power: a failure
 # becomes a critical) work on her attacks too; only her defence was coded. Probability Manipulation is taken as one failure an attack
 # (the Reality Gem's code), though she may pay for more.
 'domino': {'b': 'dnc $1arc'},
 'angela': {'b': '$2xak25'},        # Angelic Assassin: after she Dazes or KOs an enemy, Advance and a free Xiphos attack (taken as 25% of activations)
 'valkyrie': {'b': '$2awl'},        # Warrior of Legend: a die becomes a hit for each critical or wild on her next attack
 # Gwenpool's Retcon Powers Activate! works on her attack rolls too (14 Dec): 2 Power, reroll 2 attack dice. Marked as an extra
 # (not her main spender), so the Power she keeps back for This End Toward Target doesn't change
 'gwenpool': {'b': '$2apr2'},
 # Asgard card check (15 Dec 2026, Matthew asked; 12 cards read again on Jarvis Protocol, both sides)
 'lady-sif': {'b': '$2ara'},                # For Glory! For Asgard! (Master Swordswoman until 29 Dec 2026) also works on her attacks (reroll any attack dice, 2 Power)
 'loki-god-of-mischief': {'b': '$2abl'},    # I am a GOD! on attack too: blanks count as successes (2 Power); was defence only
 # Avengers card check (15 Dec 2026, Matthew asked; 27 cards read again on Jarvis Protocol, both sides and forms)
 'ronin': {'b': '$2awl'},                   # Specter of Death: a die becomes a hit for each critical or wild (2 Power), as Valkyrie's Warrior of Legend
 'sensational-she-hulk': {'b': 'anh'},      # Case Prep on attack too: reroll every attack die when the roll has no hits
 'vision': {'b': '$2db3@E'},                # Phasing: +3 dice against Physical (chosen in the Power Phase); Rapid Phase (2 Power) switches to Energy when targeted
 'doctor-voodoo': {'b': 'gF'},              # Spirit of Brother Daniel's second paragraph: 1 Power after any roll with a failure
 # Black Order card check (15 Dec 2026, Matthew asked; 9 cards read again on Jarvis Protocol)
 'corvus-glaive': {'b': '$3abl'},           # Glaive's Edge (3 Power, an action): Place, then Strike or Death Blow with blanks counting as successes
 # Uncanny X-Men card check (15 Dec 2026, Matthew asked; 20 cards read again on Jarvis Protocol)
 'x-23': {'b': '$2xak25'},                  # Frenzy: after she Dazes or KOs an enemy, Advance and a free Adamantium Slash (25% of activations, as Angela)
 # Found while writing the hand-written Uncanny X-Men summaries (16 Dec 2026, Matthew asked to add them)
 'multiple-man': {'b': '$2hpay3~h'},       # Duplicate Reabsorption: KO an allied Duplicate within Range 3, remove up to 3 damage (2 Power); a Duplicate there 60% of the time, as his Grunt rate
 'phoenix': {'h': '$2hpay2'},              # Rejuvenating Flames on herself (allied character within Range 3: she is one, as change 52 read Firestorm): remove up to 2 damage, 2 Power
 # Brotherhood of Mutants card check (15 Dec 2026, Matthew asked; 12 cards read again on Jarvis Protocol)
 'shadow-king': {'b': '$3hpay3'},           # Immortal Essence: remove up to 3 damage for 3 Power, once a turn
 # Cabal card check (15 Dec 2026, Matthew asked; 30 cards read again on Jarvis Protocol)
 'klaw': {'b': '$2hpay2'},                  # Reconstitute Form: remove up to 2 damage for 2 Power, once a turn
 'bullseye': {'b': '$1nm'},                 # I Never Miss: 1 damage after an attack that dealt none, for 1 Power
 # Convocation and Criminal Syndicate card check (15 Dec 2026, Matthew asked)
 'wong': {'b': '$1hpay2'},                  # The Vishanti's Blessing: remove up to 2 damage for 1 Power (an Action on the card, so a ceiling)
 'blackheart-son-of-mephisto': {'b': '$2af $3hpay2'},   # Feed on Despair on attack too (failures succeed, 2 Power); Formed of Darkness heals up to 2 (16 Dec)
 'kraven-the-hunter': {'b': '$3ab1'},       # Expert Tracker: +1 attack die against the chosen enemy this round (taken as the next attack only)
 # Midnight Sons / Mighty Avengers / New Mutants / Onslaught's Grip card check (16 Dec 2026, Matthew asked)
 'spectrum': {'b': '$2ab2'},                # Energy Boost: +2 attack dice for 2 Power, once a turn (works on herself too)
 'mirage': {'b': '$2er2h'},                 # Telepathic Emotion Manifestation: reroll 2 of the attacker's dice (within Range 1 or Neural Connection: half the time)
 'warlock': {'b': '$2hpay2'},               # Techno-Organic Absorption: destroy terrain, remove damage up to its Size (taken as 2)
 'iron-lad': {'b': '$1hpay1'},              # Neurokinetic Armor: remove 1 damage for 1 Power, once a turn (16 Dec)
 # Bob (8 Dec, Matthew asked): Muy Caliente starts him with a Loaded token, so Excessive Violence is there once a game (ld): 9 dice,
 # 2 damage to every other character within Range 2 of the defender (enemies only counted: 0.8, sp8), then he suffers 3 (sd3),
 # which Dazes him Healthy; Injured, But HOW!? keeps him in the game (no Activated token yet). Make it Spicy, Bob! (8 Power and an
 # action to reload) left out: he rarely reaches 8 Power.
 'bob-agent-of-hydra': {'b': '$8rld', 'atk': '4:0:1 9:0:sp8:sd3:ld'},   # $8rld: Make it Spicy, Bob! (action: a Loaded token)
 'hood': {'b': 'dr2@PE'},                                # becomes Possessed (reduce 2) once damaged; a Mystic hit turns him back
 'the-immortal-hulk': {'b': 'imm'},
 # added in the 7 Dec audit: rules the first card-text pass missed
 'carnage': {'b': 'dnc'},                                # Symbiotic Serial Killer: the defender adds no dice for criticals
 'dormammu': {'b': 'gone'},                              # gains 1 Power when damaged, not Power equal to the damage
 'frankensteins-monster': {'b': '$2hpay2'},              # Replacement Parts: remove 2 damage for 2 Power, once a turn
 'war-machine': {'b': '$3hpay2'},                        # Reload: remove up to 2 damage for 3 Power, once a turn (added 7 Dec after the Longshanks check)
 'dracula': {'b': 'vamp $1hmv2'},                   # heals 1 and gains 1 Power per Bleeding character within Range 3; Shapeshifting (Mist) heals up to 2 when it moves (15 Dec)
 'hela-queen-of-hel': {'h': 'xheal'},                    # Death's Embrace (Healthy side only) removes damage equal to the damage it deals
 'killmonger': {'b': 'fok bsh'},   # bsh: Special Forces (9 Dec)
 # added in the 7 Dec card check (every card's text compared with its codes)
 'groot': {'b': '$2hpay3'},                              # Living Plant: remove up to 3 damage for 2 Power, once a turn
 'doctor-strange': {'b': '$3hpay3'},                     # Oshtur's Refuge: remove up to 3 damage for 3 Power, once a turn
 # Mephisto (8 Dec, after Matthew asked for a check): Devil's Deal tokens tracked in the duel (ddt: start with 1, up to 3, +1 Power each
 # in the Power Phase); Infernal Bargain gains one when it deals damage (ddg); Termination Clause +1 die per token (ddd); Devil's Due
 # (1 Power and a token, used with 2+ tokens): 5 dice, 1 damage per hit and 1 Power per wild (xdd); How Can I be of Service? (2 Power):
 # Place and an extra Infernal Bargain (xib); Meet my Associate (1 Power and a token): an ally takes the attack, half the time an ally is
 # within Range 3, used with a spare token or when nearly KO'd (avt50)
 'mephisto-lord-of-temptation': {'b': 'ddt $1xdd $2xib $1avt50', 'atk': '6:0:1 6:0:cap1:ddg 6:5:x-d:ddd'},
 # 8 Dec check (Matthew): Gambit's A Little Something Extra (1 Power, at Modify Dice: a hit becomes a wild, which he counts as 2 and which
 # sets off his wild triggers) coded exactly as $1ahw (first version: +1 die); Kinetic Ace's
 # Explosive (on a wild, 1 damage to each other enemy within Range 2 of the defender: a wild 41% of rolls, another enemy there 40%) as tc17
 # Mister Sinister (8 Dec, Matthew asked): Genetic Samples tracked (start 1, up to 3): Genetic Splicing gains one (gsg), Genetic Burst
 # gains one (gsb, on critical + wild + hit); Recombinant Disintegration spends a spare one (he has 2+) for +2 dice (gsd); Molecular
 # Regeneration spends them to cut damage 1 each, keeping one while he has 3+ stamina to spare (mreg). Genetic Negation (Root) and
 # Engineered Perfection (cleanse) are in control and left out of the duel.
 'mister-sinister': {'b': 'mreg', 'atk': '5:0:1:x-d:gsg 6:5:x-a2:spCWH15:gsd:gsb'},
 'gambit': {'b': '$1ahw', 'atk': '4:0:1 4:0:d:spW4 5:3:x-d'},
 # Nightcrawler: Brimstone Blitz adds a die per Place this turn; Puff of Smoke Places him after every attack, and BAMF! (his move, a Place)
 # on most turns: his second attack gets +2 (s2; change 56, 16 Dec, Matthew approved; was +1). Flurry of Blows' bonus attack is
 # Brimstone Blitz again (paid from Teleporting Strike's Power), not the free Teleporting Strike (was -f). Judgment: BAMF before
 # every attack would be 5.2 damage, too generous.
 'nightcrawler': {'atk': '5:0:d 5:1:xCH-o:s2'},
 # Silver Sable: Headshot +2 damage when the target is beyond Range 3 and not in Cover (40%, judgment call; hs40); Want My Help? Pay Up.
 # (Healthy): 1 Power when an ally within Range 4 attacks and pays 2 (taken as 40% of rounds, pq40)
 'silver-sable': {'h': 'pq40', 'atk': '5:0:1 6:3:hs40'},
 'magneto': {'b': 'pp2'},                                # Master of Magnetism: +1 Power per Metal Construct, placing up to 2
 'green-goblin': {'i': 'pp2'},                           # Unstable Psyche (injured): 5 dice in the Power Phase, 1 Power per critical, wild or hit
 'blade': {'b': 'vamp'},                                 # Vampiric Immortality: 1 Power and 1 damage removed per Bleeding character within Range 2
 'kang-the-conqueror': {'b': '$4rrall ps75'},          # Temporal Rewind: both sides reroll every die; Neurokinetic Chronal Armor: 1 Power the first time each turn he rerolls (75% of rounds, 16 Dec)
 'moon-knight': {'b': 'ps38'},                           # Multiple Personalities: 1 Power on a block or blank (3/8 of activations, 16 Dec)
 'adam-warlock': {'b': '$4rrall'},                       # Chronokinesis: both sides reroll every die
 'rhino': {'b': '$3ab2'},                                # Stampede: +2 dice on the next Gore this turn
 'prime-sentinel-1': {'b': '$0er2h'}, 'prime-sentinel-2': {'b': '$0er2h'},   # Sentinel Nanotech Corruption: reroll 2 of a Rooted attacker's dice
 'daredevil': {'i': '$2xas'},                            # Devil of Hell's Kitchen (injured): an extra Power-0 attack, 1 damage to itself on a failure
 'warriors-three': {'b': 'heal1 $2xas'},                 # Grim Resolve (heal 1 after enemy damage) and Strike One for Volstagg! (8 Dec: a duplicate
                                                          #   dictionary key had dropped Grim Resolve since 7 Dec)
 'crystal': {'b': '$4xaa'},                              # Elemental Onslaught: another attack action after an attack
 'the-wrecking-crew': {'b': '$3xaa'},                    # Let's Take 'em Down Boys!: the same
 'taskmaster': {'b': 'dbs2'},                            # Intuitive Pattern Recognition: +2 defence dice against an enemy's second attack in a turn                              # Focused on the Kill: +2 dice against a target it already attacked this turn                       # Grim Resolve: Advance toward the attacker and remove 1 damage
 'ms-marvel/embiggened': {'note': 'transforms back at the end of her activation'},
}

# Damage dealt outside attacks (read from each card, 7 Dec 2026): zone triggers when an enemy ends a move nearby,
# retaliation after being attacked, counter-attacks, and damage superpowers used in its own activation.
# znh{n}/znw{n} roll n dice, 1 damage per critical+hit / critical+wild (once a round); zt terrain collision (once a round);
# zf1 free 1 damage half the rounds; zca free-attack counter on an enemy moving in; rt1 1 damage back, rta1 always in range,
# rtw{n} n dice critical+wild back, rtf 1 damage if the attacker rolled a failure; ca / caa counter-attack (half the time /
# always in range); pw2 2 damage back after a 5-dice defence that took no damage; xdh{n}/xdw{n} n dice in its activation;
# xf{n} n damage in its activation half the time. Range-dependent triggers fire half the time.
DMG = {
 'electro': '$2znh4 $1rt1', 'cassandra-nova': '$2znw4', 'mysterio': '$3znw4', 'rocket-raccoon': '$3znw4', 'silk': '$2znw4',
 'shadow-king': '$4znw4', 'avalanche': '$3zt', 'jack-o-lantern': '$3zt', 'green-goblin': '$3zt', 'winter-soldier-operative': '$3zt',
 'iceman': 'zf1', 'heimdall-the-all-seeing': '$2zca',
 'king-tchalla': '$2rtw4', 'thor-hero-of-midgard': '$3rtw7', 'tigra': '$2rtw4', 'black-widow': '$2rtw4', 'baron-zemo': '$2rtw4', 'taskmaster': '$2rtw5', 'sensational-she-hulk': '$2rtw5',
 'black-widow-agent-of-shield': '$2rta1', 'bullseye': '$2rta1', 'gambit': '$2rta1', 'loki-prince-of-lies': '$1rtf',
 'elektra': 'pw2', 'gamora': 'pw2', 'proxima-midnight': 'pw2', 'viper': 'pw2', 'cyclops': 'pw2', 'yondu': 'pw2',
 'killmonger-usurper': '$2ca', 'dracula': '$2ca', 'venom': '$2ca', 'sabretooth': '$2ca', 'warriors-three': '$2ca',
 'werewolf-by-night': '$2ca', 'daredevil': '$2ca', 'ultimate-spider-man': '$2ca', 'hawkeye': '$1ca',
 'emma-frost': '$3xdh3', 'hela-queen-of-hel': '$2xdw4', 'kraven-the-hunter': '$2xf1',
 'abomination': '$3xf2', 'omega-red': '$2xf2', 'warlock': '$2xf2', 'punisher': '$3xf2', 'mystique': '$3xf2',
}
DMG_H_ONLY = {'green-goblin', 'hela-queen-of-hel'}

# Throws (read from every card on Jarvis Protocol, 8 Dec 2026). Rulebook p.14/18: a thrown terrain feature that hits a character
# deals 3 damage less its dodge successes (Physical dice); a thrown character that hits terrain or a character suffers 1 damage.
# Active superpowers (paid in its own activation, only when it actually throws): xt{p} terrain thrown at the enemy p% of the time;
# xc{p} the enemy thrown into something p% of the time (1 damage); xu{pt}{q} terrain or an enemy: terrain pt%, otherwise the enemy
# q% of the time. Self-throws that ignore their own collision damage (Pounce and the like) count as a collision with the enemy.
# Attack rules: tc{p} the defender collides p% of the time (1 damage); td{p} a terrain feature or this character collides with the
# defender (3 less dodge) p% of the time; sd{n} the attacker suffers n damage (Bob's Excessive Violence).
# Second Forms read too (8 Dec): Emma Frost (Diamond)'s Sometimes One Must Get Their Hands Dirty, Captain Marvel (Binary)'s
# I'm Just Getting Warmed Up and Warbird's Throw.
# The percentages are judgment calls: terrain within Range 2/3/4 75/85/90%; small enough (Size 2/3/4+ limits) 85/95/100%;
# an enemy in the throw's line at Short/Medium/Long 50/70/85%; a thrown enemy hits something at Short/Medium/Long 35/50/60%;
# an enemy within Range 2/3 55/70%; field Size limits (2/3/4) 76/92/98% of characters; icon triggers from the dice.
# Magneto's Fatal Attraction can be used again for 1 more Power: the second throw is taken at 60% of the first's chance, since
# thrown terrain is destroyed and the nearby pieces run out.
# 20 Dec 2026 (Matthew: assume every table has some terrain, and Magneto makes his own): Master of Magnetism keeps up to 2
# Metal Constructs (Size 2 interactive terrain) within Range 3 of him, so Fatal Attraction almost always has something to
# throw: first throw 85% (only the enemy in the line limits it), second 51% (60% of the first). Magnetic Crush destroys
# every interactive terrain feature of Size 3 or less within Range 2 of the defender and adds the chosen one's Size plus
# 1 per other piece: taken as +2 dice (terrain there about 85% of the time, about 2.7 dice when there), so 9 dice in cards.txt.
THROW_ACT = {k: [x.split(':', 1) for x in v.split(',')] for k, v in (e.split('=') for e in "hulkling=B:$3xt57;abomination=B:$3xt64;agent-venom=B:$3xu3618;angela=B:$2xt52;beast=B:$2xu3215;beta-ray-bill=B:$3xu5227;bishop=B:$3xu5227;black-dwarf=B:$3xu5227;black-panther=B:$2xt28;black-panther-chosen-of-bast=B:$2xt28;blue-marvel=B:$3xu6034;cable=B:$2xt51;captain-marvel=B:$3xu5227;colossus=B:$2xt50;clea=B:$3xu3619;doctor-octopus=B:$3xu3619;doc-ock-sinister-scientist=B:$3xu4023;drax-the-destroyer=B:$3xu3618;ebony-maw=B:$3xt72;enchantress=B:$3xt51;frankensteins-monster=B:$3xt52;exodus=B:$2xt51;gamora=B:$2xt28;gladiator=B:$3xt64;green-goblin=I:$3xt39;gwenom=B:$3xu5025;hulkbuster=H:$3xt52;hulk=B:$2xt64;iron-lad=B:$2xt45;jean-grey=B:$3xt60;juggernaut=I:$3xu5025;killmonger-usurper=B:$2xt28;kingpin=B:$2xu5025;kang-the-conqueror=B:$2xt57;lockjaw=B:$3xt50;lizard=B:$3xu3618;logan-the-wolverine=B:$3xc24;luke-cage=B:$2xt32;malekith-the-accursed=B:$3xc24;magneto=B:$2xt85,B:$3xt51;mbaku=B:$2xt50;medusa=B:$3xc23;modok=B:$2xt69;modok-scientist-supreme=B:$2xt43;ms-marvel=B:$3xu3619;nimrod=B:$3xt60;phoenix=H:$3xu5228;onslaught=B:$3xt77;red-hulk=B:$3xu5227;red-skull-master-of-the-world=B:$3xt57;rhino=B:$3xt52;sabretooth-apex-predator=B:$3xc25,B:$3xt39;rogue=B:$3xt52;scarlet-spider=B:$3xc23;sensational-she-hulk=B:$3xt61;scarlet-witch=B:$3xt60;she-hulk=B:$3xu5227;spectacular-spider-man=B:$3xc23;skurge-the-executioner=B:$3xt36;spider-man=B:$3xu3619;spider-man-noir=B:$2xt51;storm=B:$3xu3619;sunspot=B:$2xu3819;the-blob=B:$3xt50;the-immortal-hulk=B:$3xu5227;mighty-thor=B:$3xt52;the-leader=B:$3xc23;thor-hero-of-midgard=B:$3xt39,B:$3xt64;thor-prince-of-asgard=B:$3xu5227;tigra=B:$3xt39;ultron=B:$3xt60;ulik=B:$3xt52;ursa-major=B:$2xt50;ultron-metal-tyrant=B:$3xt60;valkyrie=B:$3xu3215;venom=B:$3xu5025;vision=B:$2xu5025;wasp=B:$3xt50;werewolf-by-night=B:$2xt28;emma-frost/diamond=B:$3xu5025;captain-marvel-cosmic-avenger/binary=B:$2xu5227".split(';'))}
THROW_ATK = [e.split('|') for e in "hulkling|8|4|tc21;abomination|8|4|tc24;amazing-spider-man|5|0|td13;amazing-spider-man|8|4|td49;angel|7|3|tc32;adam-warlock|9|5|tc49;apocalypse|7|0|tc23;beta-ray-bill|7|3|tc9;black-bolt|7|3|tc26;black-swan|8|4|tc25;captain-america|6|2|tc32;captain-america-sam-wilson|6|4|tc24;colossus|7|3|tc22;crossbones|5|2|tc14;crossbones-merciless-merc|8|4|tc27;doctor-voodoo|5|0|tc12;drax-the-destroyer|3|3|tc12;dracula|8|4|tc49;ebony-maw|8|4|tc19;frankensteins-monster|6|4|tc16;gladiator|10|5|tc27;ghost-spider|6|3|tc24;gorgon|8|4|tc34;groot|8|5|tc50;hulkbuster|8|3|tc37;hulk|8|4|tc35;invincible-iron-man|7|3|tc27;iron-fist|9|8|tc18;jean-grey|9|5|tc34;iron-monger|7|4|tc30;kingpin|7|3|tc32;king-black-bolt|8|4|tc25;king-tchalla|8|4|tc32;lady-sif|7|3|tc25;luke-cage|7|4|tc21;maverick|7|3|tc21;mbaku|8|4|tc49;mysterio|6|4|tc20;nimrod|8|4|tc34;omega-sentinel|7|4|tc34;nova|5|0|tc18;onslaught|7|0|tc14;prowler|8|4|tc22;red-guardian|5|2|tc32;red-skull|7|4|tc26;red-skull-master-of-hydra|9|5|tc36;ronan-the-accuser|5|0|tc18;rogue|7|3|tc34;scarlet-spider|8|5|td49;sandman|5|0|tc14;sensational-she-hulk|8|4|tc49;spectrum|8|4|tc34;spider-man-miles-morales|4|0|tc15;spider-man-2099|8|4|tc24;spectacular-spider-man|7|4|td49;steve-rogers-captain-america|7|3|tc30;thanos-the-mad-titan|6|0|tc17;the-immortal-hulk|7|0|tc22;the-immortal-hulk|10|5|tc35;mighty-thor|6|0|tc21;the-wrecking-crew|4|0|tc8;thor-hero-of-midgard|10|4|tc49;thor-prince-of-asgard|6|0|tc21;ursa-major|7|3|tc34;ultron-metal-tyrant|8|4|tc34;vulture|8|4|tc46;warlock|7|4|tc21;werewolf-by-night|7|3|tc32;wolverine|7|3|tc24;captain-marvel-cosmic-avenger/binary|8|3|tc24".split(';')]
THROW_ATK_SIDE = {'hulkbuster': 'H'}
# Grunts (8 Dec 2026, rulebook Appendix G; parents' and Grunts' cards read on Jarvis Protocol). A Grunt activates before its
# Parent each turn, has no Power and no Injured side. In the duel it is an extra attack each Parent activation: xg{d}{p} =
# a d-dice attack against the enemy (3 defence dice) p% of the activations (it is in play, alive and not already Activated:
# judgment calls from how each Parent puts it back into play). Attacks that add 2 dice when a Grunt is within Range 2 of the
# defender get +1 die (a Grunt there half the time). Power the Parent gains from its Grunt dealing or suffering damage: +1 a
# round (pp1). Also (8 Dec, second pass):
#   av{n}  enemy attacks spent on the Grunt instead of the Parent: a fifth of the share it is in play (judgment call);
#   Hydra Troopers' Hydra Assault (move, reroll any attack dice, then KO'd and back next activation): taken as 5 dice;
#   Grunt conditions (COND_SP 'gr'): Hand Ninjas' Bleed on two wilds, Duplicates' Slow on a wild;
#   Ultron Drones' Rough Around the Edges: 1 damage to an enemy when one is removed (xc15) and 1 Power to Ultron (pq30);
#   Sandman's Create Sand Construct: suffers 2 damage at the start of 35% of his activations (ss35, only above 2 stamina).
GRUNT_ACT = {'elektra': 'xg460 av12', 'shadowland-daredevil': 'xg460 av12', 'red-skull-master-of-hydra': 'xg575 av15',
             'multiple-man': 'xg460 pp1 av12', 'sandman': 'xg470 pp1 av14 ss35', 'nick-fury': 'xg460 pp1 av12',
             'ultron-metal-tyrant': 'xg445 av9 xc15 pq30'}
GRUNT_ATK = {'elektra': [('8', '5', '9')], 'shadowland-daredevil': [('7', '3', '8'), ('7', '6', '8')],
             'multiple-man': [('7', '3', '8')], 'sandman': [('8', '4', '9')]}
# each Grunt attack's type, read from its card on Jarvis Protocol (9 Dec): Hand Ninjas, Duplicates, Sand Constructs and
# S.H.I.E.L.D. Agents Physical; Hydra Troopers and Ultron Drones Energy
GRUNT_TY = {'elektra': 'P', 'shadowland-daredevil': 'P', 'multiple-man': 'P', 'sandman': 'P', 'nick-fury': 'P',
            'red-skull-master-of-hydra': 'E', 'ultron-metal-tyrant': 'E'}
ZONE = ('znh', 'znw', 'zt', 'zf', 'zca'); RETAL = ('rt', 'rta', 'rtw', 'rtf', 'ca', 'caa', 'pw'); ACTIVE = ('xdh', 'xdw', 'xf', 'xt', 'xc', 'xu', 'xg')

def parse_side(s):
    st, codes, atks = s.split('|')
    P, E, M, ST = map(int, st.split(','))
    return dict(P=P, E=E, M=M, st=ST, codes=codes.split(), atks=atks.split())

# Healing Factor, Stealth, Pierce, bonus attacks and doubled critical dice, read from every card (7 Dec 2026).
EXTRAS = json.load(open(__import__('os').path.join(__import__('os').path.dirname(__file__), 'extras.json')))
CARDS = []
for line in open(__import__('os').path.join(__import__('os').path.dirname(__file__), 'cards.txt'), encoding='utf-8'):
    key, threat, name, h, i = line.rstrip('\n').split('#')
    H = parse_side(h); I = parse_side(i) if i != '=' else parse_side(h)
    o = OVERRIDES.get(key, {})
    for sd, side in (('h', H), ('i', I)):
        side['codes'] += (o.get('b', '') + ' ' + o.get(sd, '')).split()
        if 'atk' in o and not (key == 'hulkbuster'):
            side['atks'] = o['atk'].split()
    if key in DMG:   # Trick or Treat (Green Goblin) and Death's Embrace (Hela) are on the Healthy side only
        for side in ((H,) if key in DMG_H_ONLY else (H, I)): side['codes'] += DMG[key].split()
    for code in GRUNT_ACT.get(key, '').split():
        for side in (H, I): side['codes'].append(code)
    for dice, cost, new in GRUNT_ATK.get(key, []):
        for side in (H, I):
            side['atks'] = [':'.join([new] + a.split(':')[1:]) if a.split(':')[:2] == [dice, cost] else a for a in side['atks']]
    for sdk, code in THROW_ACT.get(key, []):
        for sd, side in (('H', H), ('I', I)):
            if sdk in ('B', sd): side['codes'].append(code)
    ex = EXTRAS.get(key, {})
    for sd, side in (('H', H), ('I', I)):
        if ex.get(sd + 'hf'): side['codes'].append(f"hf{ex[sd + 'hf']}")
        if key in OVERRIDES and 'atk' in OVERRIDES[key]: continue   # hand-written attacks already carry their rules
        for j, a in enumerate(side['atks']):
            if ex.get(sd + str(j)): side['atks'][j] = a + ':' + ex[sd + str(j)]
    if key == 'killmonger-usurper':
        for side in (H, I): side['atks'][0] += ':pW'
    for slg, dice, cost, flag in THROW_ATK:
        if slg != key: continue
        for sd, side in (('H', H), ('I', I)):
            if THROW_ATK_SIDE.get(key, sd) != sd: continue
            j = next((j for j, a in enumerate(side['atks']) if a.split(':')[:2] == [dice, cost]), None)
            if j is None: print('throw: no attack', key, sd, dice, cost); continue
            side['atks'][j] += ':' + flag
    CARDS.append(dict(key=key, slug=key.split('/')[0], form=key.split('/')[1] if '/' in key else '', threat=int(threat), name=name, H=H, I=I,
                      stealth=bool(EXTRAS.get(key, {}).get('st'))))
# ---------- Infinity Gems (8 Dec 2026) ----------
# Gem cards from Jarvis Protocol (read 8 Dec 2026). Rulebook Appendix C: a gem adds its Threat, and the bearer gains 1 more
# Power each Power Phase per gem. Thanos and Adam Warlock may carry 2 (Being of Immeasurable Power). Thanos's Death's Agenda
# (Black Order Leadership) lets him use gem superpowers without paying: his loadouts assume it is active.
# Duel codes: pp Power Phase; Reality $1rc (defence) and $1arc (attack); Time $2atg (attack: both reroll everything when the
# roll is below average); Soul ps50 (1 Power half the rounds: an enemy uses a superpower within Range 4; the duel's plain
# attacker has none, so this is a judgment call); Bonded Soul bs60 (a heal or 1 Power in 60% of rounds when something is Dazed
# or KO'd, also a judgment call) and nopl (no Power lost to enemy effects). Mind and Space only change control, mobility and support.
GEMS = {'mind': (1, 'pp1'), 'power': (1, 'pp2'), 'reality': (1, 'pp1 $1rc $1arc'), 'soul': (1, 'pp1 ps50'),
        'space': (1, 'pp1'), 'time': (1, 'pp1 $2atg'), 'bonded-soul': (0, 'pp1 bs60 nopl')}
BEARERS = {'adam-warlock': ['bonded-soul', 'mind', 'power', 'reality', 'space', 'time'], 'black-swan': ['power'],
           'corvus-glaive': ['reality', 'time'], 'doctor-strange': ['soul', 'time'], 'ebony-maw': ['mind', 'space'],
           'loki-god-of-mischief': ['mind', 'space'], 'moondragon': ['mind'], 'namor-the-submariner': ['time'],
           'ronan-the-accuser': ['power'], 'star-lord': ['power'], 'supergiant': ['soul'],
           'thanos-the-mad-titan': ['mind', 'power', 'reality', 'soul', 'space', 'time']}
TWO_GEMS = {'thanos-the-mad-titan', 'adam-warlock'}; FREE_GEMS = {'thanos-the-mad-titan'}
def gem_loadouts(slug):
    g = BEARERS.get(slug, [])
    out = [(x,) for x in g]
    if slug in TWO_GEMS: out += [(x, y) for i, x in enumerate(g) for y in g[i + 1:]]
    return out
def _gem_card(card, gems):
    import copy
    c = copy.deepcopy(card); c['key'] = card['key'] + '+' + '+'.join(gems); c['gems'] = gems
    c['threat'] = card['threat'] + sum(GEMS[x][0] for x in gems)
    codes = ' '.join(GEMS[x][1] for x in gems)
    pp = sum(int(m) for m in re.findall(r'\bpp(\d)', codes)); codes = re.sub(r'\bpp\d\s*', '', codes)
    if card['slug'] in FREE_GEMS: codes = re.sub(r'\$\d+', '', codes)
    for sd in ('H', 'I'): c[sd]['codes'] += codes.split() + [f'pp{pp}']
    return c
BYKEY = {c['key']: c for c in CARDS}
# Apocalypse's Horsemen (8 Dec 2026; Horsemen cards and Master of the Horsemen read on Jarvis Protocol /api/horsemen_cards).
# Each eligible Servants character with each card it can take, and Apocalypse with Master of the Horsemen, run as a card of its
# own ("slug+hz-war", "apocalypse+master"), like the Infinity Gem loadouts; Threat doesn't change.
#   Evolution tokens (Master card: +1 each Cleanup Phase, and each Horseman card feeds more; up to 6, shared): a pool apart
#   from Power (evo in duel()), spent only on the card's superpower (eab, exc: paid with tokens) and on defence rerolls (erd3:
#   up to 3 tokens, 1 die each, keeping enough for the superpower). Gain a round, eg{tenths}: see HZ_CODES (judgment calls).
#   (First version, 8 Dec: tokens as 1 extra Power a round plus $1rr1; that let the card compete with the character's own
#   Power uses, so Cable with War did less damage than without it. Replaced the same day.)
#   Death, Created to End (2): +1 attack die per damage on the defender, up to 3 -> $2eab2 (+2 dice: the defender usually has
#     some damage by its attack).  War, Fury (2): within Range 2, a die becomes a hit for each critical or wild -> $2eab2
#     (about +1 success on 6-8 dice; Cable, mostly at range, $2eab1).  Pestilence, Consuming Blight (3): conditions on enemies
#     within Range 2, or 1 damage to each that has one -> $3exc65 (1 damage 65% of uses), +1 control.  Famine, Vanish Into
#     Dust (2): an enemy within Range 2 loses 1 Power, then it Places within Range 2 -> no duel change; +0.5 mobility (also
#     carrying), +0.7 control (field_build.py).
#   Master of the Horsemen (Apocalypse): once a turn he may use one active superpower of an assigned Horsemen card, paid with
#     his own Power (he isn't a Horseman, so no Evolution tokens or rerolls) -> $2ab2 (Fury or Created to End), +0.5 control
#     (Consuming Blight or Vanish Into Dust instead), +1 support (the Evolution tokens the Horsemen live on).
HZ_ELIG = {'death': ['archangel', 'cassandra-nova', 'gambit', 'honey-badger', 'iceman', 'psylocke', 'toad', 'wolverine'],
           'famine': ['cassandra-nova', 'deadpool', 'gambit', 'iceman', 'magik', 'mister-sinister', 'psylocke', 'the-blob'],
           'pestilence': ['archangel', 'beast', 'cable', 'colossus', 'mister-sinister', 'sabretooth', 'the-blob', 'toad'],
           'war': ['beast', 'cable', 'colossus', 'deadpool', 'honey-badger', 'magik', 'sabretooth', 'wolverine']}
# Evolution tokens a round (tenths), a judgment call: the card's own trigger plus about 0.3 from Master of the Horsemen's shared token a round
# Death 3 per Daze/KO it takes part in (about 0.35 a round) -> 1.3; War 1 for dealing and 1 for suffering damage, most rounds -> 1.6;
# Pestilence 1 per enemy it conditions, Consuming Blight refunding about half its cost -> 1.5; Famine 1 when no enemy is within Range 3, about half the time -> 0.8
HZ_CODES = {'death': 'eg13 $2eab2 erd3', 'war': 'eg16 $2eab2 erd3', 'pestilence': 'eg15 $3exc65 erd3', 'famine': 'eg08 erd3'}
def _hz_card(card, h):
    import copy
    c = copy.deepcopy(card); c['key'] = card['key'] + '+' + ('master' if h == 'master' else 'hz-' + h); c['gems'] = ['master' if h == 'master' else 'hz-' + h]
    codes = '$2ab2' if h == 'master' else HZ_CODES[h]
    if card['slug'] == 'cable' and h == 'war': codes = codes.replace('$2eab2', '$2eab1')
    for sd in ('H', 'I'):
        pp = sum(int(m) for m in re.findall(r'\bpp(\d)', ' '.join(c[sd]['codes']) + ' ' + codes))
        c[sd]['codes'] = [x for x in c[sd]['codes'] if not re.fullmatch(r'pp\d', x)] + [x for x in codes.split() if not re.fullmatch(r'pp\d', x)] + ([f'pp{pp}'] if pp else [])
    return c

# ---------- special conditions (7 Dec 2026) ----------
# conds_raw.txt: conditions each attack inflicts, read from every card. In the duel, Shock, Incinerate, Bleed, Hex and Stagger
# change the dice; Stun, Poison, Root, Judgment and Slow only count (the plain attacker spends no Power and doesn't move).
DUEL_C = 'SIBXG'; OTHER_C = 'TPRJL'
CPRIO = 'GSIBXTPRJL'   # best first, for "one of the following" choices
# Conditions the enemy puts on this character (7 Dec 2026): per enemy attack, the chance of each, from how often the field
# inflicts them (about 0.4 conditions an attack, split by how many cards inflict each). Immunities (Game Day's card data)
# block them. Only with card rules, so an immunity shows up as a gain over the stats-only duel.
MYC = ['Shock', 'Incinerate', 'Bleed', 'Hex', 'Stagger', 'Poison', 'Stun', 'Judgment', 'Root', 'Slow']
# Root and Slow added 8 Dec 2026, rates estimated from every card's attacks the same way (Root 1.3%, Slow 3.4% before scaling to the others)
MYC_P = np.array([0.040, 0.048, 0.072, 0.016, 0.052, 0.030, 0.072, 0.005, 0.016, 0.037])
def _imm():
    import os
    o = json.load(open(os.path.join(os.path.dirname(__file__), 'oppchars.json')))
    return {k: set(v.get('imm', [])) for k, v in o.items()}
IMM = _imm()
# Captain Marvel, Cosmic Avenger: Stagger and Stun immunity is on her Binary form only (A-Force check, 14 Dec): her Normal sides use
# this list, her Binary sides the full one from oppchars.json
IMM_KEY = {'captain-marvel-cosmic-avenger': {'Incinerate', 'Poison'}}
COND_DUR = 2           # a condition lasts the enemy's next 2 activations (shaken off, or cleared when it is Dazed)
# what a condition is worth in damage when choosing an attack: (target hasn't got it, target has it already)
# Bleed ~1 damage for each of 2 activations; Shock ~0.4 less damage per enemy attack; Stagger half an attack; Hex ~0.15 per attack;
# Incinerate ~0.4 more on the next attack
COND_VALUE = {'S': (0.8, 0.2), 'I': (0.4, 0.1), 'B': (1.5, 0.4), 'X': (0.3, 0.1), 'G': (0.75, 0.0)}
COND_WARN = []
def _load_conds():
    path = __import__('os').path.join(__import__('os').path.dirname(__file__), 'conds_raw.txt')
    for line in open(path, encoding='utf-8'):
        if line.startswith('#') or not line.strip(): continue
        sec, sd, form, j, dice, cost, effs = line.rstrip('\n').split(',', 6)
        j, dice, cost = int(j), int(dice), int(cost)
        if sec.endswith('-second-form'):
            base = sec[:-len('-second-form')]; key = next((k for k in BYKEY if k.startswith(base + '/')), None)
        else:
            key = sec
        if key not in BYKEY: COND_WARN.append('no card ' + sec); continue
        ef = []
        for e in effs.split(';'):
            bits = e.split('/')
            ef.append((bits[0], bits[1] == '1', bits[2], bits[3], float(bits[4]) if len(bits) > 4 else 1.0))
        side = BYKEY[key]['H' if sd == 'f' else 'I']
        atks = [parse_atk(a) for a in side['atks']]
        m = j if j < len(atks) and atks[j]['cost'] == cost else next((i for i, a in enumerate(atks) if a['dice'] == dice and a['cost'] == cost), None)
        if m is None: COND_WARN.append(f'{key} {sd} attack {j} ({dice}:{cost}) not in cards.txt'); continue
        side.setdefault('cond', {})[m] = tuple(ef)
        if BYKEY[key]['I'] is side and sd == 'f': pass
# hand-read superpowers that inflict duel conditions: kind, cost, letters, chance
#  rt: with its retaliation damage; ret: on the attacker after each attack on it; retd: same, only if damaged;
#  atkd: on its target after dealing damage; pre: on its target before attacking
# Charge-type superpowers (Action: move, then attack): cost, 'free' = only its free attack, bonuses on that attack
CHARGE = {k: {'cost': 2} for k in ('baron-zemo', 'archangel', 'black-swan', 'captain-america-sam-wilson', 'captain-america-first-avenger',
          'echo', 'gorgon', 'hood/possessed', 'frankensteins-monster', 'killmonger', 'lady-sif', 'moondragon', 'omega-sentinel', 'prowler',
          'quasar', 'rogue', 'valkyrie', 'ursa-major', 'weapon-x')}
CHARGE.update({'captain-marvel-cosmic-avenger/binary': {'cost': 0}, 'gladiator': {'cost': 3, 'free': True},
               'malekith-the-accursed': {'cost': 3, 'free': True}, 'mighty-thor': {'cost': 3, 'rr': 2},
               'namor-the-submariner': {'cost': 3, 'free': True, 'G': True}, 'thor-prince-of-asgard': {'cost': 3, 'free': True, 'G': True},
               'shang-chi': {'cost': 2, 'free': True}, 'ulik': {'cost': 3, 'free': True}, 'wolverine': {'cost': 2, 'w2': True}, 'sunspot': {'cost': 2}})
# Reach (7 Dec 2026): how often it is already in range for two attack actions, from its mobility and its free attack's
# range (objdata.txt): 0.5 at the field's median reach, +-0.25 per Short-tool unit, kept between 0.25 and 0.75
def _reach():
    import os
    p = os.path.join(os.path.dirname(__file__), 'objdata.txt'); out = {}
    fix = {'quicksilver': 1.1, 'speed': 1.1, 'electro': 0.0, 'gwenpool': 0.0}
    for line in open(p, encoding='utf-8'):
        if line.startswith('#') or not line.strip(): continue
        sl, spd, extra, size, fr, mr, _, tags = line.rstrip('\n').split(',')
        mob = {'S': 1, 'M': 1.5, 'L': 2}[spd] + min(1.5, fix.get(sl, float(extra))) + 0.15 * bool({'flight', 'wallCrawler'} & set(tags.split('+')))
        out[sl] = mob + int(fr) / 2
    old = sorted(v for k, v in out.items() if k not in NEW_CARDS); med = old[len(old) // 2]
    return {k: min(0.75, max(0.25, 0.5 + 0.25 * (v - med))) for k, v in out.items()}, med
P_IN, REACH_MED = _reach()
# Engagement (7 Dec 2026): after it has attacked, it is next to a target, and half the time it is still in range at its next
# activation (the rest: the target moved, was pushed or thrown, went down, or an objective pulled it away)
STAY = 0.5
COND_SP = {
 'electro': [('rt', 0, 'S', 1.0)], 'dormammu': [('ret', 2, 'X', 1.0)],
 'man-thing': [('retd', 0, 'I', 0.5), ('atkd', 0, 'I', 0.5)],
 'elektra': [('gr', 0, 'B', 0.04)], 'shadowland-daredevil': [('gr', 0, 'B', 0.04)], 'multiple-man': [('gr', 0, 'L', 0.25)],
 'werewolf-by-night': [('pre', 2, 'L', 0.4)],   # Unearthly Howl: Slow or Root per failure, counted only
 'groot': [('pre', 2, 'R', 0.5)],   # Tangling Vines (16 Dec): Root, counted only
 'baron-strucker': [('pre', 2, 'P', 0.5)], 'cassandra-nova': [('pre', 3, 'RL', 0.5)], 'omega-red': [('pre', 0, 'P', 0.5)],   # Cabal check (15 Dec): Deathspore Virus, Biokinesis, Death Spores
 'cosmic-ghost-rider': [('pre', 2, 'I', 1.0)], 'jack-o-lantern': [('pre', 3, 'I', 0.5)], 'red-hulk': [('pre', 3, 'I', 0.5)],
}
# Transform (8 Dec 2026, rulebook Appendix D; both forms read on Jarvis Protocol). The base card fights as one character that
# switches Forms during the duel: sides 0/1 are the Normal form (Healthy/Injured), 2/3 the other Form. Each Form card's own
# defences, rules and attacks are used while in it; damage, Power, conditions and Healthy/Injured carry over.
#   emma      Diamond Form (0 Power) when targeted; she activates as Diamond; Far From My Best Look turns her Normal at the end
#             of that activation. So she defends and attacks as Diamond (Normal's Telepathic Lash only if she starts Normal).
#   pym-ant   Pym Particle Control (1 Power) turns Ant-Man Tiny when targeted (reroll any defence dice, Stealth); his Tiny attack
#             (Ant-Sized Uppercut) turns him Normal after it; from Normal, Pym Particle Punch can turn him Tiny for free.
#   pym-wasp  As Ant-Man; Wasp's Tiny Stinger Blast keeps her Tiny, so once Tiny she stays Tiny.
#   hood      Possessed by Nisanti: Possessed after enemy damage; back to Normal when a Mystic attack damages him or after
#             Empowered Dark Lightning (taken as spending 4+ Power in an activation).
#   msm       Embiggen (3 Power) at the start of her activation when she has it; Normal again at the end of the activation.
#   cm        Higher, Further, Faster: Binary at the start of an activation with 6+ Power; back to Normal when she is at 3 or
#             less after spending (I Don't Need a Powerup..., taken at the end of her activation).
# The free Place within Range 1 on each Transform is counted in mobility (objdata.txt), not in the duel.
TRANSFORM = {'emma-frost': ('emma', 'diamond'), 'ant-man': ('pym-ant', 'tiny'), 'wasp': ('pym-wasp', 'tiny'),
             'hood': ('hood', 'possessed'), 'ms-marvel': ('msm', 'embiggened'), 'captain-marvel-cosmic-avenger': ('cm', 'binary')}
for _k, (_tf, _form) in TRANSFORM.items():
    _c = next(c for c in CARDS if c['key'] == _k); _f = next(c for c in CARDS if c['key'] == _k + '/' + _form)
    _c['FH'], _c['FI'], _c['tf'] = _f['H'], _f['I'], _tf
    if _tf.startswith('pym'): _c['stealth'] = True   # Tiny most of the time

# ---------- code helpers ----------
CODE = re.compile(r'^(\$\d+)?([a-zA-Z]+?)(?:(\d+)([fzh]?))?(?:@([PEM]+))?(?:~([cfh]))?$')
def parse_code(c):
    m = CODE.match(c)
    if not m: return None
    cost, k, n, f, T, C = m.groups(); f = f or ''
    return dict(cost=int(cost[1:]) if cost else 0, k=k, n=int(n) if n else 0, f=(f == 'f'), z=(f == 'z'),
                T=T or 'PEM', C=C or ('h' if f == 'h' else ''))

def applies(p, t, close):
    if t not in p['T']: return False
    if p['C'] == 'c' and not close: return False
    if p['C'] == 'f' and close: return False
    return True


def roll(n, nocrit=None):
    m = max(int(n.max()), 1)
    f = rng.integers(0, 8, size=(len(n), m))
    f = np.where(np.arange(m)[None, :] < n[:, None], f, -1)
    crit = (f == 0).sum(1)
    if nocrit is not None: crit = np.where(nocrit, 0, crit)
    ex = rng.integers(0, 8, size=(len(n), m))
    ex = np.where(np.arange(m)[None, :] < crit[:, None], ex, -1)
    return np.concatenate([f, ex], 1)

def okmask(f, table):
    return np.where(f >= 0, table[np.clip(f, 0, 7)], False)

def reroll(f, table, k, allow_fail=False, want_success=False):
    k = np.broadcast_to(np.asarray(k), (f.shape[0],))
    ok = okmask(f, table)
    can = (f >= 0) & (ok if want_success else ~ok)
    if not allow_fail: can &= f != 5
    pick = can & (np.cumsum(can, 1) <= k[:, None])
    new = rng.integers(0, 8, size=f.shape)
    return np.where(pick, new, f), pick.sum(1)


def def_dice(ty, n):   # n draws from the field's defence for an attack type (9 Dec: replaces the flat 3 dice outside attacks too)
    ks, ws = DEFDIST[ty]; return rng.choice(ks, size=n, p=ws)

def collision(n):   # rulebook p.18: 3 damage less the dodge successes (the field's Physical defence, criticals add dice)
    d = roll(def_dice('P', n)); return np.maximum(0, 3 - okmask(d, DEF).sum(1))

# A thrown character that collides with another character: that character dodges (3 less its dodge successes, p.14). Change 35
# (14 Dec, Matthew asked): when a thrown enemy collides, it hits a character rather than terrain 40% of the time, and that character
# is another enemy three times in four (judgment calls), so 30% of collisions also damage a second enemy. Before, only the thrown
# enemy's 1 damage was counted.
THROWN_CHAR = 0.30
def thrown(n):   # damage from one collision of a thrown enemy: 1 to it, plus the dodge damage to an enemy it hits
    return 1 + np.where(rng.random(n) < THROWN_CHAR, collision(n), 0)

def extra_damage(c, n, slug=None):
    k = c['k']
    if k == 'xt': return np.where(rng.random(n) < c['n'] / 100, collision(n), 0)
    if k == 'xc': return (rng.random(n) < c['n'] / 100).astype(int)
    if k == 'xu':
        pt, q = divmod(c['n'], 100); u = rng.random(n)
        return np.where(u < pt / 100, collision(n), np.where((rng.random(n) < q / 100) & (u >= pt / 100), thrown(n), 0))
    if k == 'xg':   # a Grunt's attack: d dice against the field's defence for its type (GRUNT_TY), p% of the Parent's activations
        d, p = divmod(c['n'], 100); ty = GRUNT_TY.get(slug)
        a = okmask(roll(np.full(n, d)), ATT).sum(1); b = okmask(roll(def_dice(ty, n) if ty else np.full(n, 3)), DEF).sum(1)
        return np.where(rng.random(n) < p / 100, np.maximum(0, a - b), 0)
    if k in ('znh', 'znw', 'rtw', 'xdh', 'xdw'):
        p = {'znh': 3 / 8, 'znw': 2 / 8, 'rtw': 2 / 8, 'xdh': 4 / 8, 'xdw': 2 / 8}[k]
        return rng.binomial(c['n'], p, size=n)
    if k == 'zt': return collision(n)   # collision: 3 damage less the enemy's dodge successes
    if k in ('zf', 'xf'): return c['n'] * (rng.random(n) < .5)
    if k in ('rt', 'rta'): return np.full(n, c['n'] or 1)
    if k == 'rtf': return (rng.random(n) < 1 - (7 / 8) ** 6).astype(int)
    return np.zeros(n, int)

# ---------- own attacks ----------
NO = 60000
def parse_atk(a):
    parts = a.split(':')
    o = dict(dice=int(parts[0]), cost=int(parts[1]))
    for x in parts[2:]:
        if x == 'd': o['gain'] = 'dmg'
        elif x == '1': o['gain'] = 1
        elif x.startswith('rr'): o['rr'] = int(x[2:])
        elif re.fullmatch(r'tc\d+', x): o['tc'] = int(x[2:]) / 100
        elif re.fullmatch(r'td\d+', x): o['td'] = int(x[2:]) / 100
        elif re.fullmatch(r'sd\d', x): o['sdn'] = int(x[2:])
        elif re.fullmatch(r'sx\d', x): o['sx'] = int(x[2:])   # suffers n damage if the roll has a failure (or a wild: same chance) (16 Dec)
        elif re.fullmatch(r'hx\d+', x): o['hx'] = int(x[2:])   # one more damage removed p% of the time (a second enemy hit, Cable's Askani'Son)
        elif re.fullmatch(r'ty[PEM]+', x): o['ty'] = x[2:]
        elif re.fullmatch(r'sp[CWHBFK]*\d+', x):   # splash damage (Explosive and the like, 8 Dec): icons that trigger it, expected damage in tenths
            m_ = re.fullmatch(r'sp([CWHBFK]*)(\d+)', x); o['spi'] = m_[1]; o['spe'] = int(m_[2]) / 10
        elif re.fullmatch(r'bv\d+', x): o['bv'] = int(x[2:])   # +3 dice p% of the time (Drax's Driven by Vengeance)
        elif re.fullmatch(r'bd\d+', x): o['bd'] = int(x[2:])   # +2 dice p% of the time (an allied Hand Ninjas within Range 2 of the defender)
        elif re.fullmatch(r'rq\d+', x): o['rq'] = int(x[2:])   # the attack's rr/ra only p% of the time (e.g. within Range 2 only)
        elif re.fullmatch(r'hel\d+', x): o['hel'] = int(x[3:])   # Army of Hel / Rain of Hel (Hela)
        elif re.fullmatch(r'hs\d+', x): o['hsp'] = int(x[2:]) / 100   # Headshot: +2 damage p% of the attacks that deal damage
        elif x.startswith('p') and x[1:].isupper() or x == 'p': o['pierce'] = x[1:]
        elif x.startswith('x') and '-' in x:
            bits = x[1:].split('-'); o['xicons'] = bits[0]; o['xtgt'] = bits[1]; o['xfree'] = len(bits) > 2
        else: o[x] = True
    return o

ICON = {'C': (0,), 'W': (1,), 'H': (2, 3), 'B': (4,), 'F': (5,), 'K': (6, 7)}
# chance a Beam (d) or Area attack (a1/a2/a3, centred on the attacker) also catches a second enemy (7 Dec 2026)
XTGT_P = {'d': 0.5, 'a1': 0.3, 'a2': 0.5, 'a3': 0.7}
def trig(a, icons):
    # "[wild][hit]" needs a wild and a hit: each listed icon is counted separately (fixed 7 Dec 2026; was any mix of them)
    ok = np.ones(a.shape[0], bool)
    for ch in set(icons):
        ok &= np.isin(a, ICON[ch]).sum(1) >= icons.count(ch)
    return ok

def roll_c2(n):   # each critical adds two dice instead of one
    a = roll(n); m = a.shape[1] // 2
    crit = (a[:, :m] == 0).sum(1)
    ex = rng.integers(0, 8, size=(len(n), m))
    ex = np.where(np.arange(m)[None, :] < crit[:, None], ex, -1)
    return np.concatenate([a, ex], 1)

def _pad(x, w): return np.concatenate([x, np.full((x.shape[0], w - x.shape[1]), -1)], 1) if x.shape[1] < w else x
def hw_conv(a):   # one hit becomes a wild (Gambit's A Little Something Extra, at Modify Dice)
    h = (a == 2) | (a == 3); has = h.any(1); first = h.argmax(1); a = a.copy()
    a[np.where(has)[0], first[has]] = 1
    return a

# ---------- defence dice by attack type (8 Dec 2026, Matthew's choice) ----------
# Each attack rolls against the field's own spread of defence for its type (every base card's Healthy side, equal weight):
# Physical and Mystic average about 3.4 dice, Energy about 3.2. An attack whose type the attacker chooses (Apocalypse's Biomorphic
# Arsenal, Hawkeye's Arrow Shot...) rolls against each enemy's lowest defence of the allowed types. Before, every attack faced 3 dice.
DEFDIST = {}
def def_rows(defn):
    if not isinstance(defn, str): return np.full(NO, defn)
    inc = defn.endswith('-'); ty = defn.rstrip('-')
    ks, ws = DEFDIST[ty]
    return np.maximum(rng.choice(ks, size=NO, p=ws) - inc, 0)

def one_attack(dice, rr, ra, fs, aw2, flaw, pierce, c2, defn=3, dhex=False, rc=False, tg=False, hw=False, bh=False, hel=0, nh=False, spec=''):
    if tg:   # Time Gem (8 Dec 2026): after Modify Dice both sides reroll every die; used when the result is below average
        a1, d1, m1 = one_attack(dice, rr, ra, fs, aw2, flaw, pierce, c2, defn, dhex, rc, False, hw, bh)
        a2, d2, m2 = one_attack(dice, rr, ra, fs, aw2, flaw, pierce, c2, defn, dhex, rc, False, hw, bh)
        u = m1 < m1.mean(); wa = max(a1.shape[1], a2.shape[1]); wd = max(d1.shape[1], d2.shape[1])
        return (np.where(u[:, None], _pad(a2, wa), _pad(a1, wa)), np.where(u[:, None], _pad(d2, wd), _pad(d1, wd)), np.where(u, m2, m1))
    nd = np.full(NO, max(dice, 1))
    if hel: nd = nd + (rng.random(NO) < hel / 100)
    mb = re.search(r'bd(\d+)', spec) if spec else None
    if mb: nd = nd + 2 * (rng.random(NO) < int(mb[1]) / 100)
    mv = re.search(r'bv(\d+)', spec) if spec else None
    if mv: nd = nd + 3 * (rng.random(NO) < int(mv[1]) / 100)   # +3 dice against the enemy holding Drax's Vengeance token   # +2 dice when an allied Hand Ninjas is near the defender (Shadowland Daredevil, Elektra)   # Army of Hel (Hela, 15 Dec): a Captured Soul spent for +1 die, taken as hel% of attacks
    a = roll_c2(nd) if c2 else roll(nd)
    if nh:   # Case Prep (Sensational She-Hulk): no hits in the roll -> reroll every attack die
        no = ~((a == 2) | (a == 3)).any(1); b = roll_c2(nd) if c2 else roll(nd); w = max(a.shape[1], b.shape[1])
        a = np.where(no[:, None], _pad(b, w), _pad(a, w))
    if rc:   # Reality Gem (8 Dec 2026): one failure counts as a critical before criticals resolve, so it adds a die too
        fl = a == 5; has = fl.any(1); first = fl.argmax(1)
        a[np.where(has)[0], first[has]] = 0
        a = np.concatenate([a, np.where(has, rng.integers(0, 8, size=NO), -1)[:, None]], 1)
    tab = ATT.copy()
    if fs == 2: tab[6] = tab[7] = True   # I am a GOD! (Loki, God of Mischief): blanks count as successes
    elif fs: tab[5] = True
    if 'ral' in spec:   # reroll every attack die when the roll is below average (16 Dec)
        s0 = okmask(a, tab).sum(1); b = roll_c2(nd) if c2 else roll(nd); w = max(a.shape[1], b.shape[1])
        a = np.where((s0 < s0.mean())[:, None], _pad(b, w), _pad(a, w))
    k = 99 if ra else rr
    mq = re.search(r'rq(\d+):(\d+)', spec) if spec else None
    if mq: k = np.where(rng.random(NO) < int(mq[1]) / 100, k, int(mq[2]))   # the attack's own rerolls only when their condition holds (close range only and the like)
    a, _ = reroll(a, tab, k)
    if hw: a = hw_conv(a)
    d = roll(def_rows(defn), nocrit=np.full(NO, dhex) if dhex else None)   # defender's dice for this attack type (Incinerated: 1 fewer); Hexed: no extra dice
    if aw2 == 2:   # Warrior of Legend (Valkyrie, 14 Dec): a die becomes a hit for each critical or wild, if a die is left to change
        okm = okmask(a, tab); sa = okm.sum(1) + np.minimum(((a == 0) | (a == 1)).sum(1), ((a >= 0) & ~okm).sum(1))
    else: sa = okmask(a, tab).sum(1) + ((a == 1).sum(1) if aw2 else 0)
    if bh: sa = sa + np.maximum((a == 4).sum(1) - ((a == 2) | (a == 3)).sum(1), 0)   # count blocks instead of hits when more (Shuri, Killmonger)
    sd = okmask(d, DEF).sum(1)
    if hel: sd = sd - np.where(rng.random(NO) < hel / 100, (d == 1).sum(1), 0)   # Rain of Hel: a Bleeding defender's wilds don't count (taken as hel%)
    if dhex == 2: sd = sd - (d == 0).sum(1)   # Cruel Twist (Scarlet Witch): the defender's criticals don't count either (14 Dec)
    if 'dtd' in spec: sd = np.where(trig(a, 'CWHBF'), sd - (d == 4).sum(1), sd)   # Dust to Dust (Cosmic Ghost Rider): every icon rolled -> the defender's blocks become failures
    if pierce is not None: sd = np.maximum(0, sd - trig(a, pierce))
    if flaw: sa = sa + ((a == 5).sum(1) if flaw != 2 else 0) + (d == 5).sum(1)   # flaw 2: only the defender's failures (Moondragon)
    dm = np.maximum(sa - sd, 0)
    if 'dvr' in spec: dm = np.where(trig(a, 'CWHHFF'), 6, 0)   # Devastate Intellect (Supergiant): no damage; Devour Mind Dazes a Healthy defender (taken as 6 damage, a typical side)
    return a, d, dm

ROWS = {}
def cond_rows(a, dm, conds):
    """Per roll: bit mask of duel conditions (S I B X G) inflicted, and count of the others (T P R J L)."""
    mask = np.zeros(NO, int); other = np.zeros(NO, int)
    for icons, need, letters, mode, p in conds:
        fired = trig(a, icons) if icons else np.ones(NO, bool)
        if need: fired &= dm > 0
        if p < 1: fired &= rng.random(NO) < p
        ordered = sorted(letters, key=CPRIO.index)
        if mode == 'a': k = np.full(NO, len(ordered))
        elif mode == 'o': k = np.ones(NO, int)
        else: k = np.isin(a, ICON[icons[0]]).sum(1) if icons else np.ones(NO, int)   # one per trigger icon rolled
        for r, ch in enumerate(ordered):
            got = fired & (k > r)
            if ch in DUEL_C: mask |= np.where(got, 1 << DUEL_C.index(ch), 0)
            else: other += got
    return mask, other

def atk_pmf(dice, rr=0, ra=False, fs=False, aw2=False, flaw=False, fin=False, tw=0, cap=False, pierce=None, xicons=None, xtgt='o', xfree=0, c2=False,
            conds=(), defn=3, dhex=False, rc=False, tg=False, hw=False, bh=False, xra=False, hel=0, nh=False, spec=''):
    a, d, dm = one_attack(dice, rr, ra, fs, aw2, flaw, pierce, c2, defn, dhex, rc, tg, hw, bh, hel, nh, spec)
    if xicons is not None:   # bonus attack: same attack again (or the free attack), a second target only half the time
        go = trig(a, xicons) & ((rng.random(NO) < XTGT_P[xtgt]) if xtgt in XTGT_P else True)
        _, _, dm2 = one_attack(xfree or dice, rr, ra or xra, fs, aw2, flaw, None if xfree else pierce, False, defn, dhex)
        dm = dm + np.where(go, dm2, 0)
    pmf, ev, pf, pc, dm = _atk_tail(a, d, dm, dice, rr, fin, tw, cap, defn, dhex)
    if conds:
        mask, other = cond_rows(a, dm, conds)
        ROWS[(dice, rr, ra, fs, aw2, flaw, fin, tw, cap, pierce, xicons, xtgt, xfree, c2, conds, defn, dhex, rc, tg, hw, bh, xra, hel, nh, spec)] = (dm.astype(np.int16), mask.astype(np.int8), other.astype(np.int8))
    return pmf, ev, pf, pc

def _atk_tail(a, d, dm, dice, rr, fin, tw, cap, defn=3, dhex=False):
    nc = np.full(NO, dhex) if dhex else None
    if fin:
        trig = (a == 1).any(1) & ((a == 2) | (a == 3)).any(1)
        a2 = roll(np.full(NO, 5)); a2, _ = reroll(a2, ATT, 99); d2 = roll(def_rows(defn), nocrit=nc)
        dm = dm + np.where(trig, np.maximum(okmask(a2, ATT).sum(1) - okmask(d2, DEF).sum(1), 0), 0)
    if tw:
        a2 = roll(np.full(NO, tw)); a2, _ = reroll(a2, ATT, rr); d2 = roll(def_rows(defn), nocrit=nc)
        dm = dm + np.maximum(okmask(a2, ATT).sum(1) - okmask(d2, DEF).sum(1), 0)
    if cap: dm = np.minimum(dm, 1)
    pmf = np.bincount(dm) / NO
    return pmf, float((np.arange(len(pmf)) * pmf).sum()), float((a == 5).any(1).mean()), float((a == 0).any(1).mean()), dm

PMF_CACHE = {}
def pmf_for(**k):
    # Each attack table is rolled from its own seed (8 Dec 2026), so it is the same whichever card asks for it first:
    # attack choices between near-equal attacks no longer flip between runs.
    global rng
    key = tuple(sorted(k.items()))
    if key not in PMF_CACHE:
        saved = rng; rng = np.random.default_rng(__import__('zlib').crc32(repr(key).encode()))
        try: PMF_CACHE[key] = atk_pmf(**k)
        finally: rng = saved
    return PMF_CACHE[key]
def rows_for(**k):
    """Joint per-roll damage and conditions, for attacks that inflict conditions."""
    pmf_for(**k)
    kk = dict(dict(rr=0, ra=False, fs=False, aw2=False, flaw=False, fin=False, tw=0, cap=False, pierce=None, xicons=None, xtgt='o', xfree=0, c2=False,
                   conds=(), defn=3, dhex=False, rc=False, tg=False, hw=False, bh=False, xra=False, hel=0, nh=False, spec=''), **k)
    key = tuple(kk[x] for x in ('dice', 'rr', 'ra', 'fs', 'aw2', 'flaw', 'fin', 'tw', 'cap', 'pierce', 'xicons', 'xtgt', 'xfree', 'c2', 'conds', 'defn', 'dhex', 'rc', 'tg', 'hw', 'bh', 'xra', 'hel', 'nh', 'spec'))
    if key not in ROWS:   # cached pmf from before: roll again for the rows
        PMF_CACHE.pop(tuple(sorted(k.items()))); pmf_for(**k)
    return ROWS[key]

# Attack types from Jarvis Protocol (jarvis_cards.txt: name/type/range/dice/cost per attack, both sides and second Forms); attacks
# whose type the attacker chooses (read on Jarvis 8 Dec 2026): (slug, dice:cost) -> allowed types; Bishop's for any cost of 5+
CHOICE = {('apocalypse', '7:0'): 'PEM', ('arnim-zola', '4:0'): 'PEM', ('darkstar', '8:3'): 'PE', ('doctor-strange-sorcerer-supreme', '6:1'): 'PEM',
          ('elsa-bloodstone', '5:0'): 'PE', ('green-goblin', '*'): 'PE', ('green-goblin-night-of-the-goblin', '*'): 'PE', ('hawkeye', '*'): 'PE',
          ('iron-monger', '5:0'): 'PE', ('nick-fury-and-the-howling-commandos', '6:3'): 'PE', ('omega-red', '7:4'): 'PE', ('omega-sentinel', '*'): 'PE',
          ('psylocke', '5:0'): 'EM', ('red-skull-master-of-the-world', '5:0'): 'EM', ('rogue', '5:0'): 'PE', ('shang-chi', '6:0'): 'PM',
          ('spectrum', '8:4'): 'PE', ('ultron', '7:3'): 'PE', ('bishop', '5+'): 'PEM'}
def _jarvis_types():
    out = {}
    for line in open(os.path.join(os.path.dirname(__file__), 'jarvis_cards.txt'), encoding='utf-8'):
        parts = line.rstrip('\n').split('|')
        if len(parts) < 2: continue
        slug = parts[0]
        def atks(seg): return [tuple(x.split('/')) for x in seg.split('#')[0].split(';') if x.count('/') >= 4] if seg else []
        main = atks(parts[1]); inj = list(main)
        if len(parts) > 2 and parts[2]:   # Injured side: attacks added # superpowers added # attacks removed # superpowers removed
            segs = parts[2].split('#') + ['', '', '', '']
            rem = [tuple(x.split('/')) for x in segs[2].split(';') if x.count('/') >= 4]
            inj = [x for x in main if x not in rem] + [tuple(x.split('/')) for x in segs[0].split(';') if x.count('/') >= 4]
        second = atks(parts[3]) if len(parts) > 3 else []
        out[slug] = (main, inj, second)
    return out
UNMATCHED = []
VARIANT_TYPE = {('king-tchalla', '6:3'): 'E', ('sentinel-prime-mk4', '7:1'): 'E', ('sentinel-prime-mk4', '8:2'): 'E', ('sentinel-mk4', '6:1'): 'E',
                ('sentinel-mk4', '7:2'): 'E', ('shadowland-daredevil', '7:6'): 'M', ('thanos-the-mad-titan', '6:1'): 'E', ('thanos-the-mad-titan', '7:2'): 'E',
                ('thanos-the-mad-titan', '8:3'): 'E'}   # extra-dice variants: the attack they extend
def _assign_types():
    JT = _jarvis_types()
    for c in CARDS:
        slug = c['slug']; form = bool(c.get('form'))
        jt = JT.get(slug, ([], [], []))
        if not (jt[0] or jt[2]): continue
        sides = [c['H'], c['I']] + ([c['FH'], c['FI']] if c.get('FH') else [])
        for si, side in enumerate(sides):
            pl = jt[2] if (si >= 2 or (form and jt[2])) else jt[si]
            used = set(); new = []
            for a in side['atks']:
                bits = a.split(':'); dc = bits[0] + ':' + bits[1]
                if any(b.startswith('ty') for b in bits[2:]): new.append(a); continue
                j = next((j for j, p in enumerate(pl) if j not in used and p[3] + ':' + p[4] == dc), None)
                if j is None: j = next((j for j, p in enumerate(pl) if j not in used and p[4] == bits[1]), None)
                if j is not None: used.add(j); t = pl[j][1]
                else:   # a variant the model adds (extra dice bought with Power): the paid attack with the nearest cost below it
                    paid_ = sorted([p for p in pl if 0 < int(p[4]) <= int(bits[1])], key=lambda p: int(p[4]))
                    t = VARIANT_TYPE.get((c['slug'], dc)) or (paid_[-1][1] if paid_ else max(set(p[1] for p in pl), key=[p[1] for p in pl].count))
                    UNMATCHED.append((c['key'], si, a, t))
                ch = CHOICE.get((slug, dc)) or CHOICE.get((slug, '*')) or (CHOICE.get((slug, '5+')) if int(bits[1]) >= 5 else None)
                new.append(a + ':ty' + (ch or t))
            side['atks'] = new
    # the field's defence spread: every base card's Healthy side, equal weight
    base = [c for c in CARDS if not c.get('form') and '+' not in c['key'] and c['slug'] not in NEW_CARDS]
    vals = {t: np.array([c['H'][t] for c in base]) for t in 'PEM'}
    for combo in ('P', 'E', 'M', 'PE', 'PM', 'EM', 'PEM'):
        v = np.min(np.stack([vals[t] for t in combo]), 0)
        ks, cnt = np.unique(v, return_counts=True); DEFDIST[combo] = (ks, cnt / cnt.sum())
_assign_types()

_load_conds()
# gem loadouts are copied after every per-card table is loaded, so they keep the card's conditions and rules
for card in list(CARDS):
    if card['form'] or card['slug'] not in BEARERS: continue
    for lo in gem_loadouts(card['slug']): CARDS.append(_gem_card(card, lo))
for card in list(CARDS):   # Horsemen cards, after the per-card tables too
    if card['form'] or '+' in card['key']: continue
    for h, sl in HZ_ELIG.items():
        if card['slug'] in sl: CARDS.append(_hz_card(card, h))
    if card['slug'] == 'apocalypse': CARDS.append(_hz_card(card, 'master'))
BYKEY = {c['key']: c for c in CARDS}

SPT = {}
BHU = {}
def bh_use(dice):   # how often blocks outnumber hits on the attack roll, so the 1 Power is spent (Super Genius, Special Forces)
    if dice not in BHU:
        a = roll(np.full(20000, dice)); BHU[dice] = float(((a == 4).sum(1) > ((a == 2) | (a == 3)).sum(1)).mean())
    return BHU[dice]

def sp_trig(icons, dice, hw=False):   # chance the attack roll has the icons that trigger a splash rule (1 when it needs none)
    if not icons: return 1.0
    if (icons, dice, hw) not in SPT:
        a = roll(np.full(20000, dice)); SPT[(icons, dice, hw)] = float(trig(hw_conv(a) if hw else a, icons).mean())
    return SPT[(icons, dice, hw)]

def options(side, rules):
    """Attack options for a side: dicts with cost, pmf(s) by extra dice, gain."""
    codes = [parse_code(c) for c in side['codes']] if rules else []
    codes = [c for c in codes if c]
    ar = sum(c['n'] for c in codes if c['k'] == 'ar' and c['cost'] == 0) if rules else 0
    af = any(c['k'] == 'af' and c['cost'] == 0 for c in codes)
    aw2 = any(c['k'] == 'aw' and c['n'] == 2 for c in codes)   # 'aw2' parses as k 'aw', n 2 (8 Dec fix: before, this never matched)
    ara_free = any(c['k'] == 'ara' and c['cost'] == 0 for c in codes)
    ab_free = sum(c['n'] for c in codes if c['k'] == 'ab' and c['cost'] == 0)
    boosts = [(c['cost'], c['n'], None) for c in codes if c['k'] == 'ab' and c['cost'] > 0]
    boosts += [(c['cost'], c['n'], 'evo') for c in codes if c['k'] == 'eab' and c['cost'] > 0]   # Horsemen: paid with Evolution tokens
    boosts += [(c['cost'], 0, 'ara') for c in codes if c['k'] == 'ara' and c['cost'] > 0]
    boosts += [(c['cost'], 0, 'af') for c in codes if c['k'] == 'af' and c['cost'] > 0]
    boosts += [(c['cost'], 0, 'rc') for c in codes if c['k'] == 'arc' and c['cost'] > 0]   # Reality Gem on attack
    boosts += [(c['cost'], 0, 'tg') for c in codes if c['k'] == 'atg' and c['cost'] > 0]   # Time Gem
    boosts += [(c['cost'], 0, 'hw') for c in codes if c['k'] == 'ahw' and c['cost'] > 0]   # a hit becomes a wild (Gambit)
    boosts += [(c['cost'], 0, 'abl') for c in codes if c['k'] == 'abl' and c['cost'] > 0]   # blanks count as successes (Loki, God of Mischief)
    boosts += [(c['cost'], 0, 'wl') for c in codes if c['k'] == 'awl' and c['cost'] > 0]   # Warrior of Legend (Valkyrie)
    boosts += [(c['cost'], 0, 'apr%d' % c['n']) for c in codes if c['k'] == 'apr' and c['cost'] > 0]   # paid attack rerolls (Gwenpool): not a main spender
    rc_free = any(c['k'] == 'arc' and c['cost'] == 0 for c in codes); tg_free = any(c['k'] == 'atg' and c['cost'] == 0 for c in codes)
    fury = next((c['n'] for c in codes if c['k'] == 'afury'), 0)
    out = []
    atks = [parse_atk(a) for a in side['atks']]
    for j, a in enumerate(atks): a['conds'] = side.get('cond', {}).get(j, ()) if rules else ()
    free_dice = max([a['dice'] for a in atks if a['cost'] == 0] or [0])
    if not rules:
        atks = [a for a in atks if a['cost'] == 0][:1] or atks[:1]
    for a in atks:
        for bc, bn, bk in [(0, 0, None)] + (boosts if rules else []):
            o = dict(cost=a['cost'] + (0 if bk == 'evo' else bc), ecost=bc if bk == 'evo' else 0, gain=a.get('gain', 0) if rules else 0, fury_tok=a.get('fury', False), fury=fury,
                     h1=bool(a.get('h1')) and rules, sx=a.get('sx', 0) if rules else 0, hx=a.get('hx', 0) if rules else 0, hal=bool(a.get('hal')) and rules, gm=bool(a.get('gm')) and rules, sd2c=bool(a.get('sd2c')) and rules, dice0=a['dice'],
                     hd=bool(a.get('hd')) and rules, pl=2 if (a.get('pl2') and rules) else 0,
                     tcp=a.get('tc', 0) if rules else 0, tdp=a.get('td', 0) if rules else 0, sdn=a.get('sdn', 0) if rules else 0,
                     hsp=a.get('hsp', 0) if rules else 0, ld=bool(a.get('ld')) and rules, gsg=bool(a.get('gsg')) and rules, gsd=bool(a.get('gsd')) and rules, gsb=sp_trig('CWH', a['dice']) if rules and a.get('gsb') else 0, spe=a.get('spe', 0) if rules else 0, spt=sp_trig(a.get('spi', ''), a['dice'], bk == 'hw') if rules and a.get('spe') else 0, ddg=bool(a.get('ddg')) and rules, ddd=bool(a.get('ddd')) and rules)
            base = dict(dice=a['dice'] + bn + (ab_free if rules else 0),
                        rr=(a.get('rr', 0) + ar + (int(bk[3:]) if bk and bk.startswith('apr') else 0)) if rules else 0,
                        ra=(a.get('ra', False) or ara_free or bk == 'ara') and rules,
                        fs=(a.get('fs', False) or af or bk == 'af') and rules, aw2=(aw2 or a.get('w2', False)) and rules,
                        flaw=a.get('flaw', False) and rules, fin=a.get('fin', False) and rules,
                        tw=4 if a.get('tw4') and rules else 0, cap=a.get('cap1', False),
                        pierce=a.get('pierce') if rules else None, xicons=a.get('xicons') if rules else None,
                        xtgt=a.get('xtgt', 'o'), xfree=(free_dice if a.get('xfree') else 0), c2=a.get('c2', False) and rules,
                        defn=a.get('ty', 'P'))
            if rules and (rc_free or bk == 'rc'): base['rc'] = True
            if rules and (tg_free or bk == 'tg'): base['tg'] = True
            if rules and bk == 'hw': base['hw'] = True
            if rules and bk == 'wl': base['aw2'] = 2
            if rules and bk == 'abl': base['fs'] = 2
            if rules and a.get('hel'): base['hel'] = a['hel']
            if rules and a.get('efl'): base['flaw'] = 2   # the defender's failures add to the attack's successes (Dragon of the Moon)
            if rules and a.get('nxd'): base['dhex'] = True   # the defender adds no dice for criticals (Maximus the Mad's Neural Annihilation)
            if rules and (a.get('dtd') or a.get('dvr')): base['spec'] = 'dtd' if a.get('dtd') else 'dvr'
            if rules and a.get('rq') and bk not in ('ara',) and not ara_free:   # conditional own rerolls (15 Dec): otherwise only the card's other rerolls apply
                fb = base['rr'] if a.get('ra') else base['rr'] - a.get('rr', 0)
                base['spec'] = (base.get('spec', '') + ',' if base.get('spec') else '') + 'rq%d:%d' % (a['rq'], fb)
            if rules and a.get('bd'): base['spec'] = (base.get('spec', '') + ',' if base.get('spec') else '') + 'bd%d' % a['bd']
            if rules and a.get('ral'): base['spec'] = (base.get('spec', '') + ',' if base.get('spec') else '') + 'ral'   # may reroll all its attack dice (Darkstar, Spectrum)
            if rules and a.get('bv'): base['spec'] = (base.get('spec', '') + ',' if base.get('spec') else '') + 'bv%d' % a['bv']
            if rules and any(c['k'] == 'anh' for c in codes): base['nh'] = True
            if bk and bk.startswith('apr'): o['aux'] = True
            if rules and a.get('xra'): base['xra'] = True   # the bonus attack may reroll any of its dice (The Black Widow's Finisher)
            if rules and a.get('ctw'): base['dhex'] = 2   # Cruel Twist
            if rules and any(c['k'] == 'bsh' for c in codes): base['bh'] = True; o['bhp'] = bh_use(a['dice'] + bn)
            if a['conds']: base['conds'] = a['conds']
            if rules and any(c['k'] == 'dnc' for c in codes): base['dhex'] = True   # defender adds no dice for criticals
            # second attack on the same target this activation: Spider Technique-style +3 dice, Gwenom's rerolls, Focused on the Kill
            b2 = dict(base)
            if rules:
                b2['dice'] += 3 * bool(a.get('s3')) + 2 * bool(a.get('s2')) + bool(a.get('s1')) + 2 * any(c['k'] == 'fok' for c in codes)
                if a.get('sra'): b2['ra'] = True
            o['base2'] = b2
            o['base'] = base
            pm, ev, pf, pc = pmf_for(**base)
            if 'conds' in base:   # chance of each duel condition, for choosing between attacks
                mk = rows_for(**base)[1]
                o['cp'] = np.array([((mk >> b) & 1).mean() for b in range(len(DUEL_C))])
            o.update(pmf=pm, exp=ev, pfail=pf, pcrit=pc)
            out.append(o)
    return out


def _tb(base, x, ts):
    kb = dict(base, dice=max(1, base['dice'] + x))
    if ts & 2: kb['defn'] = (kb['defn'] + '-') if isinstance(kb.get('defn', 3), str) else 2       # target Incinerated: 1 fewer defence die
    if ts & 1: kb['dhex'] = max(kb.get('dhex', False), True)    # target Hexed (keeps Cruel Twist's 2)
    return kb

# ---------- the duel ----------
def duel(card, t, variant, close=False, N=NG, noheal=False):
    # noheal: burst toughness, where healing between activations never gets a turn (Healing Factor, start-of-activation healing, Hulkbuster rebuild)
    rules = variant != 'stats'; paid = variant in ('real', 'allin')
    sides = [card['H'], card['I']] + ([card['FH'], card['FI']] if card.get('tf') and rules else [])
    SIDES = range(len(sides)); TF = card.get('tf') if rules else None
    pc = [[parse_code(c) for c in s['codes']] for s in sides]
    pc = [[c for c in x if c] if rules else [] for x in pc]
    has = lambda sd, k: [c for c in pc[sd] if c['k'] == k]
    flags = set(c for s in sides for c in s['codes']) if rules else set()
    noinj = any('noinj' in s_['codes'] for s_ in sides); hb = 'hb' in flags; imm = 'imm' in flags; om = 'om' in flags; wk = 'wk' in flags
    opts = [options(s_, rules) for s_ in sides]
    HAS_PAID = [any(c['cost'] > 0 for c in pc[s_]) or any(o['cost'] > 0 for o in opts[s_]) for s_ in SIDES]
    main = [min([o['cost'] for o in op if o['cost'] > 0 and not o.get('aux')] or [0]) for op in opts]
    pp = [sum(c['n'] for c in pc[s] if c['k'] == 'pp') for s in SIDES]
    pq = [sum(c['n'] for c in pc[s] if c['k'] == 'pq') for s in SIDES]   # +1 Power p% of Power Phases
    SS = sum(c['n'] for c in pc[0] if c['k'] == 'ss') if rules else 0
    GEMX = {'ps': sum(c['n'] for c in pc[0] if c['k'] == 'ps'), 'bs': 0 if noheal else sum(c['n'] for c in pc[0] if c['k'] == 'bs'),
            'nopl': any(c['k'] == 'nopl' for c in pc[0])} if any(c['k'] in ('ps', 'bs', 'nopl') for c in pc[0]) else {}

    side = np.zeros(N, int); stam = np.full(N, sides[0]['st']); dmg_on = np.zeros(N, int)
    pw = np.zeros(N, int); alive = np.ones(N, bool); hits = np.zeros(N, int)
    weak = np.zeros(N, bool); weak_on = np.zeros(N, int); omcov = np.full(N, 'L')
    binary = np.zeros(N, bool); immtok = np.zeros(N, bool)
    out_dmg = np.zeros(N); acts = np.zeros(N); spends = np.zeros(N); out_extra = np.zeros(N)
    # conditions on the two enemies: activations left for Shock, Incinerate, Bleed, Hex; Stagger until its next activation
    engaged = np.zeros(N, bool); last_stg = np.zeros(N, bool)
    ec = np.zeros((N, 2, 5), int); out_cond = np.zeros(N); out_other = np.zeros(N)
    mc = np.zeros((N, len(MYC)), int)
    # Evolution tokens (Servants Horsemen, 8 Dec 2026): a pool apart from Power, spent only on the Horsemen card's superpower
    # and on defence rerolls (Master of the Horsemen); eg{n}: n/10 tokens a round on average, at most 6
    gsm = np.ones(N, int)   # Mister Sinister's Genetic Samples (DNA Database: start with 1, up to 3)
    loaded = np.ones(N, int)   # Bob's Loaded token (Muy Caliente: one at the start of the game)
    out_rld = np.zeros(N)   # Make it Spicy, Bob! uses (diagnostic)
    DDT = rules and any(c['k'] == 'ddt' for c in pc[0]); ddt = np.ones(N, int)   # Mephisto's Devil's Deal tokens
    evo = np.zeros(N, int); EG = [sum(c['n'] for c in pc[s] if c['k'] == 'eg') for s in SIDES]
    ERES = [min([c['cost'] for c in pc[s] if c['k'] in ('eab', 'exc')] or [0]) for s in SIDES]
    # Injured-side rules (8 Dec 2026): extra lives used, activations on the Injured side
    xlu = np.zeros(N, bool); injacts = np.zeros(N, int)
    imm_inj = any(c['k'] == 'immall' for c in pc[1]); kor = next((c['n'] for c in pc[1] if c['k'] == 'kor'), 0)
    myp = np.where([c in IMM_KEY.get(card['key'], IMM.get(card['slug'], set())) for c in MYC], 0.0, MYC_P) if rules else np.zeros(len(MYC))
    myp_f = np.where([c in IMM.get(card['slug'], set()) for c in MYC], 0.0, MYC_P) if rules else np.zeros(len(MYC))   # second Form (sides 2/3)
    csp = COND_SP.get(card['slug'], []) if rules else []
    def inflict(rows, en, mask):
        for b, ch in enumerate(DUEL_C):
            on = (mask >> b) & 1 == 1
            if on.any(): ec[rows[on], en[on], b] = 1 if ch == 'G' else COND_DUR
    free_pm = [max([o for o in op if o['cost'] == 0] or op[:1], key=lambda o: o['exp'])['pmf'] if op else np.array([1.0]) for op in opts]

    def pay_ok(c, p, sd_arr, before):
        if c['cost'] == 0: return np.full(len(p), variant in ('always', 'real'))
        return (p - c['cost'] >= reserve(sd_arr, before)) if variant == 'real' else np.zeros(len(p), bool)

    def hit_back(idx, sd, p, suf, f5, att):   # retaliation after an attack on it
        ok_alive = stam[idx] > 0
        for s in SIDES:
            on = (sd == s) & ok_alive
            for c in pc[s]:
                k = c['k']
                if k not in RETAL: continue
                if k == 'pw':
                    dmg = np.where(on & f5 & (suf == 0), 2, 0)
                else:
                    ok = on & pay_ok(c, p, sd, False)
                    if k in ('rt', 'rtw', 'rtf', 'ca'): ok &= rng.random(len(idx)) < .5
                    if k in ('ca', 'caa'):
                        pm = free_pm[s]; dmg = np.where(ok, rng.choice(len(pm), size=len(idx), p=pm), 0)
                    else:
                        dmg = np.where(ok, extra_damage(c, len(idx)), 0)
                    p -= np.where(ok, c['cost'], 0)
                    for kind, cost, letters, chance in csp:
                        if kind == 'rt' and k.startswith('rt'):
                            inflict(idx, att, np.where(ok, sum(1 << DUEL_C.index(x) for x in letters), 0))
                out_dmg[idx] += dmg; out_extra[idx] += dmg
        for kind, cost, letters, chance in csp:
            if kind not in ('ret', 'retd'): continue
            ok = ok_alive & (rng.random(len(idx)) < chance)
            if kind == 'retd': ok &= suf > 0
            if letters == 'X': ok &= ec[idx, att, 3] == 0   # Dormammu pays to Hex an attacker that isn't Hexed already
            if cost: ok &= pay_ok(dict(cost=cost), p, sd, False); p -= np.where(ok, cost, 0)
            bits = np.full(len(idx), sum(1 << DUEL_C.index(x) for x in letters))
            if letters == 'X':   # Dormammu: an attacker already Hexed gains Incinerate instead
                bits = np.where(ec[idx, att, 3] > 0, 1 << DUEL_C.index('I'), bits)
            inflict(idx, att, np.where(ok, bits, 0))
        return p

    def reserve(sd, before):
        if variant != 'real': return np.zeros(len(sd), int)
        m = np.array(main)[sd]
        return m if before else np.maximum(0, m - 1 - np.array(pp)[sd])

    def defend(mask, before, who, cont=False):
        idx = np.where(mask & alive)[0]
        if not len(idx): return
        att = who[idx]
        # the enemy's activation: Bleed hurts it at the end, Stagger costs it an action (no attack half the time)
        shocked = ec[idx, att, 0] > 0; hexed = ec[idx, att, 3] > 0
        if cont:   # a follow-up attack in the same activation: a Staggered enemy has no second attack
            keep = ~last_stg[idx]
        else:
            stg = ec[idx, att, 4] > 0; ec[idx, att, 4] = 0; last_stg[idx] = stg
            bl = (ec[idx, att, 2] > 0).astype(int); out_dmg[idx] += bl; out_extra[idx] += bl
            ec[idx, att, :4] = np.maximum(ec[idx, att, :4] - 1, 0)
            keep = ~(stg & (rng.random(len(idx)) < .5))
        idx, att, shocked, hexed = idx[keep], att[keep], shocked[keep], hexed[keep]
        if not len(idx): return
        n = len(idx); sd = side[idx]
        p = pw[idx].copy(); res = reserve(sd, before)
        if TF in ('emma', 'pym-ant', 'pym-wasp'):   # Diamond Form (free) / Pym Particle Control (1 Power) when targeted
            go = sd < 2
            if TF != 'emma':
                go &= (p - 1 >= res) if variant == 'real' else (np.ones(n, bool) if variant == 'allin' else np.zeros(n, bool))
                p -= go.astype(int)
            sd = np.where(go, sd + 2, sd); side[idx] = sd
        if rules:   # av{n}: the attack goes to an ally instead, n% of the time (an ally within range); paid or free
            avm = np.zeros(n, bool)
            for s_ in SIDES:
                for c in pc[s_]:
                    if c['k'] not in ('av', 'avt') or (c['cost'] and not paid): continue
                    ok = (sd == s_) & ~avm & (rng.random(n) < c['n'] / 100) & ((p - c['cost'] >= res) if c['cost'] else True)
                    if c['k'] == 'avt':   # Meet my Associate: needs a Devil's Deal token; used with a spare one or when nearly KO'd
                        ok &= (ddt[idx] >= 2) | ((ddt[idx] >= 1) & (stam[idx] <= 3)); ddt[idx] -= ok
                    p -= np.where(ok, c['cost'], 0); avm |= ok
            if avm.any():
                pw[idx[avm]] = np.minimum(p[avm], 10); hits[idx[avm]] += 1
                kk = ~avm; idx, att, shocked, hexed, sd, p = idx[kk], att[kk], shocked[kk], hexed[kk], sd[kk], p[kk]
                res = res[kk] if np.ndim(res) else res
                n = len(idx)
                if not n: return
        base = np.array([[s['P'], s['E'], s['M']] for s in sides])[sd, 'PEM'.index(t)]
        mval = np.array([s['M'] for s in sides])[sd]
        bonus = np.zeros(n, int); attn = np.full(n, ENEMY)
        tabs_bl = np.zeros(n, bool); tabs_fs = np.zeros(n, bool); w2 = np.zeros(n, bool); wc = np.zeros(n, bool)
        nocrit = np.zeros(n, bool); wb = np.zeros(n, bool); ef = np.zeros(n, bool); echo = np.zeros(n, bool)
        f5 = np.zeros(n, bool)
        for s in SIDES:
            on = sd == s
            if not on.any(): continue
            for c in pc[s]:
                if c['cost'] or not applies(c, t, close): continue
                k = c['k']
                if k == 'db':
                    add = c['n'] if c['C'] != 'h' else c['n'] * (rng.random(n) < .5)
                    bonus += np.where(on, add, 0)
                elif k == 'bl': tabs_bl |= on
                elif k == 'fs': tabs_fs |= on
                elif k == 'w': w2 |= on
                elif k == 'wc': wc |= on
                elif k == 'nc': nocrit |= on
                elif k == 'wb': wb |= on
                elif k == 'ef': ef |= on
                elif k == 'echo': echo |= on
                elif k == 'myst' and t != 'M':
                    base = np.where(on & (rng.random(n) < .5), np.maximum(base, mval), base)
                elif k == 'ad': attn -= np.where(on, c['n'], 0)
                elif k == 'dw': bonus -= np.where(on & (rng.random(n) < c['n'] / 100), 1, 0)   # Savagery Protocols: 1 die fewer near a Secure objective (p%)
                elif k == 'dbs' and cont: bonus += np.where(on, c['n'], 0)   # Intuitive Pattern Recognition
        if binary.any(): bonus += np.where(binary[idx], 2, 0)
        # pre-roll paid
        if paid:
            for s in SIDES:
                on = sd == s
                for c in pc[s]:
                    if not c['cost'] or not applies(c, t, close): continue
                    k = c['k']
                    if k in ('db', 'dba', 'bl', 'f', 'mbl') or (k == 'rr' and c['n'] == 99 and False):
                        if k == 'f' and c['n'] == 5:
                            want = on & (5 > base + bonus)
                        else:
                            want = on.copy()
                        ok = want & (p - c['cost'] >= res)
                        p -= np.where(ok, c['cost'], 0)
                        if k == 'db': bonus += np.where(ok, c['n'], 0)
                        elif k == 'dba': bonus += np.where(ok, c['n'] + (0 if before else 1 + cont), 0)   # Adaptation Protocol: +1 die per earlier use this round (taken as used on each earlier attack)
                        elif k == 'bl': tabs_bl |= ok
                        elif k == 'f': f5 |= ok
                        elif k == 'mbl': base = np.where(ok, mval, base); tabs_bl |= ok
        if om and t in 'PE':
            cov = omcov[idx]
            if paid:
                sw = (cov != t) & (p - 2 >= res); p -= np.where(sw, 2, 0); cov = np.where(sw, t, cov); omcov[idx] = cov
            bonus += np.where(cov == t, 2, 0)
        attacker = att; attn = attn - shocked.astype(int); nocrit = nocrit | hexed
        if wk:
            w = weak[idx] & (weak_on[idx] == attacker); bonus += np.where(w, 3, 0); weak[idx] &= ~w
        dn = np.where(f5, 5, base) + bonus - (mc[idx, 1] > 0)
        a = roll(np.maximum(attn, 1), nocrit=nocrit)
        d = roll(np.maximum(dn, 1), nocrit=mc[idx, 3] > 0)
        # gT: gained when targeted
        for s in SIDES:
            if any(c['k'] == 'gT' and applies(dict(c, T='PE'), t, close) for c in pc[s]): p += (sd == s)
        def dok(d):
            return okmask(d, DEF) | (tabs_bl[:, None] & ((d == 6) | (d == 7))) | (tabs_fs[:, None] & (d == 5))
        def dcount(d):
            return dok(d).sum(1) + np.where(w2, (d == 1).sum(1), 0)
        def rrd(d, k, allow_fail=False):
            k = np.broadcast_to(np.asarray(k), (d.shape[0],))
            can = (d >= 0) & ~dok(d)
            if not allow_fail: can &= d != 5
            pick = can & (np.cumsum(can, 1) <= k[:, None])
            return np.where(pick, rng.integers(0, 8, size=d.shape), d), pick.sum(1)
        TAB = DEF.copy()
        # free rerolls (own dice)
        for s in SIDES:
            on = sd == s
            for c in pc[s]:
                if c['cost'] or not applies(c, t, close): continue
                if c['k'] == 'rr' and c['n']:
                    d2, _ = rrd(d, c['n'], c['f']); d = np.where(on[:, None], d2, d)
                elif c['k'] in ('rrall', 'rrnb'):
                    cond = (dcount(d) < 0.45 * dn) if c['k'] == 'rrall' else ~(d == 4).any(1)
                    d2 = np.where(d >= 0, rng.integers(0, 8, size=d.shape), -1)
                    d = np.where((on & cond)[:, None], d2, d)
        sa = okmask(a, ATT).sum(1)
        sa -= np.where(wb, (a == 1).sum(1), 0)
        ppm_add = np.zeros(n, int)
        def total_def(d, a):
            return (ppm_add + dcount(d) + np.where(ef, (a == 5).sum(1), 0)
                    + np.where(echo, np.minimum((a == 0).sum(1), (~dok(d) & (d >= 0)).sum(1)), 0))
        sdd = total_def(d, a)
        cancel = np.where(wc, np.minimum((d == 1).sum(1), sa), 0)
        if any(any(c['k'] == 'wc' and applies(c, t, close) for c in pc[s]) for s in SIDES):
            sa = sa - cancel; p += cancel
        # post-roll paid
        if paid:
            for s in SIDES:
                on = sd == s
                for c in pc[s]:
                    if not applies(c, t, close): continue
                    k = c['k']; need = on & (sa > sdd)
                    if k == 'pr':
                        kk = np.where(need, np.clip(p - res, 0, c['n']), 0)
                        d, used = rrd(d, kk); p -= used
                    elif k == 'erd':   # Master of the Horsemen: up to 3 Evolution tokens, 1 reroll each (tokens beyond the card's superpower)
                        kk = np.where(need, np.clip(evo[idx] - np.array(ERES)[sd], 0, c['n']), 0)
                        d, used = rrd(d, kk); evo[idx] -= used
                    elif k == 'pwb':
                        wil = (a == 1).sum(1); kk = np.where(need, np.minimum(np.clip(p - res, 0, 10), wil), 0)
                        sa = sa - kk; p -= kk
                    elif k == 'rc':   # Reality Gem: one failure counts as a critical (and adds a die)
                        ok = need & (d == 5).any(1) & (p - c['cost'] >= res)
                        extra = roll(ok.astype(int)); ppm_add = ppm_add + ok + okmask(extra, DEF).sum(1); p -= np.where(ok, c['cost'], 0)
                    elif k == 'ppm':
                        fl = (d == 5).sum(1); kk = np.where(need, np.minimum(np.clip(p - res, 0, 10), fl), 0)
                        extra = roll(kk); ppm_add = ppm_add + kk + okmask(extra, DEF).sum(1); p -= kk
                    elif (c['cost'] or k == 'er') and k in ('rr', 'rrall', 'er', 'fs'):
                        ok = need & (p - c['cost'] >= res)
                        if k == 'er' and c['C'] == 'h': ok &= rng.random(n) < .5
                        if not ok.any(): continue
                        p -= np.where(ok, c['cost'], 0)
                        if k == 'rr':
                            d2, _ = rrd(d, c['n'] or 99, c['f']); d = np.where(ok[:, None], d2, d)
                        elif k == 'rrall':
                            d2, _ = rrd(d, 99, True); d = np.where(ok[:, None], d2, d)
                        elif k == 'er':
                            a2, _ = reroll(a, ATT, c['n'], want_success=True); a = np.where(ok[:, None], a2, a)
                            sa = okmask(a, ATT).sum(1) - np.where(wb, (a == 1).sum(1), 0) - cancel
                        elif k == 'fs':
                            tabs_fs |= ok
                    sdd = total_def(d, a)
        dm = np.maximum(sa - sdd, 0)
        if rules:
            for s in SIDES:
                on = sd == s
                for c in pc[s]:
                    if not applies(c, t, close): continue
                    k = c['k']
                    if k == 'eth' and t == 'P': dm = np.where(on & (dm >= 2), 1, dm)
                    if k == 'mreg':   # Molecular Regeneration: 1 less damage per Genetic Sample spent (keeps one for his attack while healthy enough)
                        keep = (stam[idx] - dm > 2).astype(int)
                        use = np.where(on & (dm > 0), np.minimum(np.maximum(gsm[idx] - keep, 0), dm), 0)
                        dm = dm - use; gsm[idx] -= use
                    if k == 'dr':
                        use = on & (dm > 0)
                        if c['cost']:
                            use = use & (p - c['cost'] >= res) if paid else np.zeros(n, bool)
                            p -= np.where(use, c['cost'], 0)
                        dm = np.where(use, np.maximum(0 if c['z'] else 1, dm - c['n']), dm)
        suf = np.minimum(dm, stam[idx])
        stam[idx] -= suf; dmg_on[idx] += suf
        if TF == 'hood':   # Possessed by Nisanti after enemy damage; a Mystic attack that damages him turns him Normal
            side[idx] = np.where(suf > 0, np.where(t == 'M', sd % 2, sd % 2 + 2), sd)
        g_suf = np.minimum(suf, 1) if 'gone' in flags else suf
        g_suf = np.where(mc[idx, 6] > 0, np.minimum(g_suf, 1), g_suf)   # Stunned: no more than 1 Power from one effect
        p += np.where(mc[idx, 7] > 0, 0, g_suf)                         # Judgment: no Power from damage
        if rules:   # the enemy's attack may leave a condition on it
            draw = rng.random((len(idx), len(MYC))) < np.where((sd >= 2)[:, None], myp_f[None, :], myp[None, :])
            if imm_inj: draw &= (sd % 2 != 1)[:, None]   # immall: immune to all special conditions on the Injured side
            new = draw & (mc[idx] == 0)
            mc[idx] = np.where(new, np.where(np.arange(len(MYC))[None, :] == 4, 1, COND_DUR), mc[idx])
        if rules:
            for s in SIDES:
                on = sd == s
                for c in pc[s]:
                    k = c['k']
                    if k == 'gD': p += on & (suf > 0)
                    elif k == 'gC': p += on & (d == 0).any(1)
                    elif k == 'gF': p += on & (d == 5).any(1)
                    elif k == 'gB': p += on & (d == 4).any(1)
                    elif k == 'gK': p += on & ((d == 6) | (d == 7)).any(1)
                    elif k == 'gEF': p += on & (a == 5).any(1)
                    elif k == 'gEC': p += on & (a == 0).any(1)
                    elif k == 'heal' and (c['cost'] == 0 or (paid and True)):
                        h = on & (suf > 0) & (stam[idx] > 0)
                        if c['cost']:
                            h &= (p - c['cost'] >= res); p -= np.where(h, c['cost'], 0)
                        stam[idx] += h; dmg_on[idx] -= h
        if imm:
            heal = immtok[idx] & (stam[idx] > 0)
            stam[idx] += heal; dmg_on[idx] -= heal
            immtok[idx] &= dmg_on[idx] > 0
        if rules: p = hit_back(idx, sd, p, suf, f5, att)
        if wk and paid:
            pl = (~weak[idx] | (weak_on[idx] != attacker)) & (p - 2 >= res)
            weak[idx] |= pl; weak_on[idx] = np.where(pl, attacker, weak_on[idx]); p -= np.where(pl, 2, 0)
        pw[idx] = np.minimum(p, 10)
        hits[idx] += 1
        down = stam[idx] == 0
        ko = down if noinj else (down & immtok[idx]) if imm else (down & (sd % 2 == 1))
        if rules and ko.any():
            for c in pc[1]:
                k = c['k']
                if k == 'bh' and before:   # But HOW!?: not yet activated, so Dazed instead; stays Injured, loses 3 Power
                    sv = ko & (sd % 2 == 1); r_ = idx[sv]
                    stam[r_] = sides[1]['st']; dmg_on[r_] = 0; pw[r_] = np.maximum(pw[r_] - 3, 0); ko = ko & ~sv
                elif k in ('xl', 'xlf'):   # an extra life once: remove 1 damage (xl) or all of it, n% of the time (xlf)
                    sv = ko & (sd % 2 == 1) & ~xlu[idx]
                    if k == 'xlf': sv &= rng.random(len(idx)) < c['n'] / 100
                    r_ = idx[sv]; xlu[r_] = True
                    if k == 'xl': stam[r_] = 1; dmg_on[r_] -= 1
                    else: stam[r_] = sides[1]['st']; dmg_on[r_] = 0
                    ko = ko & ~sv
        alive[idx[ko]] = False

    rounds = 0
    while alive.any() and rounds < 40:
        rounds += 1
        sdv = side
        gain_pp = (np.array(pp)[sdv] + (rng.random(N) < np.array(pq)[sdv] / 100)) if rules else 0
        ph = 1 + (gain_pp if rules else 0) + np.zeros(N, int)
        if rules and GEMX:
            ph = ph + (rng.random(N) < GEMX['ps'] / 100)
        ph = np.where(mc[:, 6] > 0, np.minimum(ph, 1), ph) - ((mc[:, 5] > 0) & (not GEMX.get('nopl', False)))   # Stun caps the gain at 1; Poison loses 1
        if rules and GEMX.get('bs'):   # Bonded Soul: when a character is Dazed or KO'd, heal 1 (or gain 1 Power if undamaged)
            ev = alive & (rng.random(N) < GEMX['bs'] / 100); hurt = ev & (dmg_on > 0)
            stam[hurt] += 1; dmg_on[hurt] -= 1; ph = ph + (ev & ~hurt)
        pw[alive] = np.clip(pw[alive] + ph[alive], 0, 10)
        if DDT: pw[alive] = np.clip(pw[alive] + ddt[alive], 0, 10)   # Demonic Contract: 1 more Power per token
        if rules and any(EG):
            eg = np.array(EG)[sdv]; evo[alive] = np.clip(evo[alive] + (eg // 10 + (rng.random(N) < (eg % 10) / 10))[alive], 0, 6)
        if rules:
            for c in pc[1]:
                if c['k'] == 'spd':   # Overloading Power Core: 1 damage in the Power Phase when any of 5 dice fails (49%)
                    hit_ = alive & (side % 2 == 1) & (stam > 0) & (rng.random(N) < c['n'] / 100)
                    stam[hit_] -= 1; dmg_on[hit_] += 1; alive[hit_ & (stam == 0)] = False
        if om:   # Adaptive Nano-Shifting Protocols, chosen in the Power Phase (8 Dec, card read again): against Physical or Energy
            # attackers the matching defence (Hardened Carapace / Plasmatic Cloaking) half the time, a judgment call for a mixed enemy squad,
            # otherwise Electrostatic Pole (2 attack rerolls); against Mystic, Pole. Omega Cycle (2 Power) switches when targeted.
            omcov[:] = np.where((t in 'PE') & (rng.random(N) < 0.5), t, 'L')
        binary_keep = binary.copy()
        up = alive.copy()
        if rules:
            zi = np.where(alive & (stam > 0))[0]
            if len(zi):
                zsd = side[zi]; zp = pw[zi].copy()
                for s in SIDES:
                    on = zsd == s
                    for c in pc[s]:
                        if c['k'] not in ZONE: continue
                        ok = on & pay_ok(c, zp, zsd, True)
                        if c['k'] == 'zca':
                            pm = free_pm[s]; dmg = np.where(ok, rng.choice(len(pm), size=len(zi), p=pm), 0)
                        else:
                            dmg = np.where(ok, extra_damage(c, len(zi)), 0)
                        zp -= np.where(ok, c['cost'], 0); out_dmg[zi] += dmg; out_extra[zi] += dmg
                pw[zi] = zp
        first = rng.integers(0, 2, N)   # each enemy activates once a round, in random order
        defend(up, True, first)
        up &= stam > 0
        # activation
        ai = np.where(up & alive)[0]
        binary[:] = False
        if len(ai):
            n = len(ai); sd = side[ai]; p = pw[ai].copy()
            if TF == 'cm': sd = np.where((sd < 2) & (p >= 6), sd + 2, sd)   # Binary with 6+ Power
            if TF == 'msm':   # Embiggen (3 Power) when she has it
                go = (sd < 2) & ((p >= 3) if variant == 'real' else np.zeros(n, bool)); p -= 3 * go; sd = np.where(go, sd + 2, sd)
            sd0 = sd.copy(); p_start = p.copy(); side[ai] = sd
            if SS:   # Create Sand Construct: suffers 2 damage to place another
                hs = (rng.random(n) < SS / 100) & (stam[ai] > 2)
                stam[ai] -= 2 * hs; dmg_on[ai] += 2 * hs
            if rules:   # Rooted: 1 Power before each active or reactive superpower, taken as 1 lost an activation if it has any to pay for
                rooted = (mc[ai, 8] > 0) & np.array(HAS_PAID)[sd]
                p = np.maximum(p - rooted, 0)
            if rules:
                for s in SIDES:
                    on = sd == s
                    for c in pc[s]:
                        if c['k'] == 'gS': p += np.where(on, c['n'], 0)
                        if c['k'] == 'hact' and not noheal:
                            h = on & (dmg_on[ai] > 0); stam[ai] += h; dmg_on[ai] -= h
                        if c['k'] == 'hmv' and paid and not noheal:   # Dracula's Mist: when it starts a move action (taken as half its activations), remove up to n damage
                            use = on & (dmg_on[ai] >= 1) & (rng.random(n) < .5) & ((p >= c['cost']) if variant == 'allin' else (p - c['cost'] >= main[s]))
                            h = np.where(use, np.minimum(c['n'], dmg_on[ai]), 0); p -= np.where(use, c['cost'], 0)
                            stam[ai] += h; dmg_on[ai] -= h
                        if c['k'] == 'hpay' and paid and not noheal:
                            use = on & (dmg_on[ai] >= 2) & ((p >= c['cost']) if variant == 'allin' else (p - c['cost'] >= main[s]))
                            if c['C'] == 'h': use &= rng.random(n) < .6   # needs an ally piece in place (Multiple Man's Duplicate, 60%)
                            h = np.where(use, np.minimum(c['n'], dmg_on[ai]), 0); p -= np.where(use, c['cost'], 0)
                            stam[ai] += h; dmg_on[ai] -= h
            reb = np.zeros(n, bool)
            if hb and paid and not noheal:
                reb = (sd == 1) & (p >= 10)
                side[ai[reb]] = 0; stam[ai[reb]] = sides[0]['st']; dmg_on[ai[reb]] = 0; p = np.where(reb, 0, p)
            if rules and paid:
                for s in SIDES:
                    on = (sd == s) & ~reb
                    for c in pc[s]:
                        if c['k'] in ('gA', 'gAx'):
                            use = on if variant == 'allin' else on & (p < main[s]) & (p + c['n'] >= main[s])
                            p += np.where(use, c['n'], 0)
                            if c['k'] == 'gAx':   # Descendant of the Faltine / Cosmic Cube: roll 5 dice, 2 damage to itself on any failure
                                hurt = np.where(use & (rng.random(n) < 1 - (7 / 8) ** 5), np.minimum(2, stam[ai]), 0); stam[ai] -= hurt; dmg_on[ai] += hurt
                        if c['k'] == 'bf' and c['cost']:
                            buy = on & ((p >= c['cost']) if variant == 'allin' else (p - c['cost'] >= main[s]))
                            p -= np.where(buy, c['cost'], 0); binary[ai[buy]] = True
            tgt = rng.integers(0, 2, n)
            for kind, cost, letters, chance in csp:
                if kind == 'pre' and variant == 'real':
                    use = ~reb & (p - cost >= np.array(main)[sd]) & (rng.random(n) < chance)
                    bits = sum(1 << DUEL_C.index(x) for x in letters if x in DUEL_C)
                    if bits: p -= np.where(use, cost, 0); inflict(ai, tgt, np.where(use, bits, 0))   # conditions the duel doesn't track: counted only, no Power spent
                    out_cond[ai] += use * len(letters)
                if kind == 'gr':   # its Grunt's attack: Hand Ninjas' Bleed, Duplicates' Slow (counted only)
                    use = ~reb & (rng.random(n) < chance); bits = sum(1 << DUEL_C.index(x) for x in letters if x in DUEL_C)
                    if bits: inflict(ai, tgt, np.where(use, bits, 0))
                    out_cond[ai] += use * len(letters)
            dealt = np.zeros(n); gain = np.zeros(n); used = np.zeros(n, bool)
            def strike(act, second, chk=None):
                """One attack by the rows in act on tgt. second: it already attacked that target this activation.
                chk: a Charge-type superpower's limits and bonuses for this attack."""
                nonlocal p, dealt
                t_inc = ec[ai, tgt, 1] > 0; t_hex = ec[ai, tgt, 3] > 0
                me_shock = (mc[ai, 0] > 0).astype(int); me_stun = mc[ai, 6] > 0
                tstate = t_inc.astype(int) * 2 + t_hex.astype(int)
                imask = np.zeros(n, int); got = np.zeros(n)
                w = (weak[ai] & (weak_on[ai] == tgt) & act) if wk else np.zeros(n, bool)
                def bb(o):
                    b = o['base2'] if second else o['base']
                    if chk and chk.get('rr'): b = dict(b, rr=b['rr'] + chk['rr'])
                    if chk and chk.get('w2'): b = dict(b, aw2=True)
                    return b
                for s in SIDES:
                    on = (sd == s) & act
                    if not on.any(): continue
                    op = opts[s]
                    EV = np.full((n, len(op)), -1e9)
                    for j, o in enumerate(op):
                        afford = (p >= o['cost']) if (variant == 'real') else np.full(n, o['cost'] == 0)
                        if variant != 'real' and not any(x['cost'] == 0 for x in op):
                            afford = np.full(n, j == 0)
                        if chk and chk.get('free') and o['cost'] > 0: afford = np.zeros(n, bool)
                        if o['ld']: afford = afford & (loaded[ai] > 0)
                        if o['ecost']: afford = afford & (evo[ai] >= o['ecost']) if variant in ('real', 'allin') else np.zeros(n, bool)
                        extra = np.zeros(n, int)
                        if o['fury_tok']: extra = dmg_on[ai]
                        if o['fury']: extra = extra + dmg_on[ai] // o['fury']
                        if o['ddd']: extra = extra + ddt[ai]
                        if om and rules: extra = extra + 2 * (omcov[ai] == 'L')   # Electrostatic Pole: 2 attack rerolls, taken as +2 dice
                        if o['gsd']: extra = extra + 2 * (gsm[ai] >= 2)
                        extra = extra + np.where(w, 3, 0) + np.where(binary[ai], 2, 0) - me_shock
                        extra = np.clip(extra, -1, 12); ev = np.zeros(n)
                        for x in np.unique(extra[on]):
                            for ts in np.unique(tstate[on & (extra == x)]):
                                mm = (extra == x) & (tstate == ts)
                                ev[mm] = pmf_for(**_tb(bb(o), int(x), ts))[1]
                        if 'cp' in o:   # a condition the target doesn't have yet is worth about this much damage (see COND_VALUE)
                            ev = ev + sum(o['cp'][b] * np.where(ec[ai, tgt, b] > 0, COND_VALUE[cl][1], COND_VALUE[cl][0]) for b, cl in enumerate(DUEL_C))
                        if o.get('sx'): ev = ev - o['sx'] * (1 - (7 / 8) ** o['dice0'])
                        if o.get('sd2c'): ev = ev - 2 * (1 - (7 / 8) ** o['dice0'])   # expected self-damage counts against it
                        if o['hsp']: ev = ev + 2 * o['hsp'] * (1 - o['pmf'][0])
                        if o['spe']: ev = ev + o['spt'] * o['spe']
                        if o['gsd']: ev = ev + 1.0 * (gsm[ai] >= 2)   # +2 dice for a spare Genetic Sample
                        if o['ddg']: ev = ev + 0.8 * (ddt[ai] < 3) * (1 - o['pmf'][0])   # a token: Power each round and a Devil's Due
                        ev = ev + o.get('pl', 0) + o.get('tcp', 0) * (1 + 1.4 * THROWN_CHAR) + 1.4 * o.get('tdp', 0) - o.get('sdn', 0)   # throws: collision damage; Bob's 3 to himself
                        EV[:, j] = np.where(on & afford, ev - 0.01 * (o['cost'] + o['ecost']), -1e9)   # paying only when it is really better (sampling noise between equal attacks)
                    ch = EV.argmax(1)
                    for j, o in enumerate(op):
                        m = on & (ch == j)
                        if not m.any(): continue
                        extra = np.zeros(n, int)
                        if o['fury_tok']: extra = dmg_on[ai]
                        if o['fury']: extra = extra + dmg_on[ai] // o['fury']
                        if o['ddd']: extra = extra + ddt[ai]
                        if om and rules: extra = extra + 2 * (omcov[ai] == 'L')
                        gu = (gsm[ai] >= 2) if o['gsd'] else np.zeros(n, bool)
                        extra = extra + 2 * gu
                        extra = np.clip(extra + np.where(w, 3, 0) + np.where(binary[ai], 2, 0) - me_shock, -1, 12)
                        for x in np.unique(extra[m]):
                            for ts in np.unique(tstate[m & (extra == x)]):
                                mm = m & (extra == x) & (tstate == ts)
                                kb = _tb(bb(o), int(x), ts)
                                if 'conds' in kb:
                                    dmr, mkr, otr = rows_for(**kb); r = rng.integers(0, NO, mm.sum())
                                    got[mm] = dmr[r]; imask[mm] = mkr[r]; out_other[ai[mm]] += otr[r]
                                else:
                                    pm = pmf_for(**kb)[0]
                                    got[mm] = rng.choice(len(pm), size=mm.sum(), p=pm)
                        if o.get('pl'): got[m] += o['pl']   # Atomic Singularity: the defender suffers 2 more after the attack
                        if o.get('tcp'): got[m] += np.where(rng.random(n) < o['tcp'], thrown(n), 0)[m]   # the thrown defender hits terrain or a character (and maybe another enemy)
                        if o['hsp']: got[m] += np.where((got > 0) & (rng.random(n) < o['hsp']), 2, 0)[m]
                        if o['spe']: got[m] += np.where(rng.random(n) < o['spt'], int(o['spe']) + (rng.random(n) < o['spe'] % 1), 0)[m]
                        if o['ddg']: gg = m & (got > 0); ddt[ai[gg]] = np.minimum(ddt[ai[gg]] + 1, 3)   # Infernal Bargain: a Devil's Deal token
                        if o.get('tdp'): got[m] += np.where(rng.random(n) < o['tdp'], collision(n), 0)[m]   # something thrown into it
                        if o['ld']: loaded[ai[m]] = 0
                        if o.get('bhp'): p -= m & (p >= 1) & (rng.random(n) < o['bhp'])   # 1 Power when blocks are counted instead of hits
                        if o['gsd']: gsm[ai[m & gu]] -= 1                                    # Genetic Sample spent for +2 dice
                        if o['gsb']: gsm[ai[m]] = np.minimum(gsm[ai[m]] + (rng.random(m.sum()) < o['gsb']), 3)   # Genetic Burst
                        if o['gsg']: gsm[ai[m]] = np.minimum(gsm[ai[m]] + 1, 3)              # Genetic Splicing
                        if o.get('sdn'):   # Excessive Violence: suffers 3 damage after the attack
                            hurt = np.where(m, np.minimum(o['sdn'], stam[ai]), 0); stam[ai] -= hurt; dmg_on[ai] += hurt
                        g = o['gain']
                        gain[m] += np.where(me_stun[m], np.minimum(got[m], 1), got[m]) if g == 'dmg' else g
                        if o.get('h1') and not noheal:   # removes 1 damage from itself if the attack dealt damage
                            hh = m & (got > 0) & (dmg_on[ai] > 0); stam[ai] += hh; dmg_on[ai] -= hh
                        if o.get('hx') and not noheal:   # Askani'Son: heals again when the second enemy is damaged too
                            hh = m & (rng.random(n) < o['hx'] / 100) & (dmg_on[ai] > 0); stam[ai] += hh; dmg_on[ai] -= hh
                        if o.get('hal') and not noheal:   # Firestorm: allies in range (she is one) remove 1 damage
                            hh = m & (dmg_on[ai] > 0); stam[ai] += hh; dmg_on[ai] -= hh
                        if o.get('gm'): gain[m] += got[m] == 0   # 1 Power if the attack dealt no damage (Hulkbuster, Invincible Iron Man)
                        if o.get('sx'):   # Sadistic Glee, Plasma Leak: suffers n damage on a failure / wild
                            sxm = m & (rng.random(n) < 1 - (7 / 8) ** o['dice0']); hurt = np.minimum(o['sx'] * sxm, stam[ai])
                            stam[ai] -= hurt; dmg_on[ai] += hurt
                        if o.get('hd') and not noheal:   # Maximum Gwenom: removes damage equal to the damage dealt
                            hh = np.where(m, np.minimum(got, dmg_on[ai]), 0).astype(int); stam[ai] += hh; dmg_on[ai] -= hh
                        if o.get('sd2c'):   # suffers 2 damage if the roll had a critical
                            sdm = m & (rng.random(n) < 1 - (7 / 8) ** o['dice0']); hurt = np.minimum(2 * sdm, stam[ai])
                            stam[ai] -= hurt; dmg_on[ai] += hurt
                        if rules:
                            for c in pc[s]:
                                if c['k'] == 'nm' and paid:   # I Never Miss (Bullseye): the defender suffers 1 after an attack that dealt no damage
                                    nm = m & (got == 0) & (p - o['cost'] >= c['cost']); got[nm] += 1; p[nm] -= c['cost']
                                if c['k'] == 'gO': gain[m] += got[m] > 0
                                if c['k'] == 'gF': gain[m] += rng.random(m.sum()) < o['pfail']
                                if c['k'] == 'gC': gain[m] += rng.random(m.sum()) < o['pcrit']
                        p[m] -= o['cost']; used[m] |= o['cost'] > 0
                        if o['ecost']: evo[ai[m]] -= o['ecost']
                        for kind, cost, letters, chance in csp:
                            if kind == 'atkd':
                                imask |= np.where(m & (got > 0) & (rng.random(n) < chance), sum(1 << DUEL_C.index(x) for x in letters), 0)
                        if chk and chk.get('G'):   # Imperius Rex / For Asgard!: Stagger if it deals damage
                            imask |= np.where(m & (got > 0), 1 << DUEL_C.index('G'), 0)
                dealt = dealt + got
                if rules and imask.any():
                    inflict(ai, tgt, imask)
                    out_cond[ai] += np.array([bin(v).count('1') for v in range(32)])[imask]
                if wk: weak[ai] &= ~w
            # Two actions: if it is already in range (reach, then engagement) it attacks twice; otherwise it moves and attacks once,
            # unless a Charge-type superpower lets it move and attack with one action (then it attacks twice).
            act0 = ~reb
            stg = mc[ai, 4] > 0; mc[ai, 4] = 0   # Staggered: its first action is a Shake, so one attack at most
            pin = P_IN.get(card['slug'], 0.5)
            in_range = rng.random(n) < np.where(engaged[ai], pin + (1 - pin) * STAY, pin)
            # Slowed (Short movement tool only): out of range, half the time it can't get there this activation
            go = act0 & ~((mc[ai, 9] > 0) & ~in_range & (rng.random(n) < .5)) if rules else act0
            chk = CHARGE.get(card['key'].split('+')[0]) if rules else None
            chg = np.zeros(n, bool); rl = np.zeros(n, bool)
            if chk:
                if variant == 'real': chg = go & ~in_range & (p >= chk['cost'])
                elif chk['cost'] == 0: chg = go & ~in_range
                p -= np.where(chg, chk['cost'], 0)
                strike(chg, False, chk); strike(go & ~chg & ~(stg & ~in_range), False)
            else:
                # Make it Spicy, Bob! (9 Dec): with 8 Power, no Loaded token and in range for both actions, the first action
                # reloads and the second fires Excessive Violence (if the attack choice still prefers it)
                if rules and variant == 'real':
                    for s in SIDES:
                        for c in pc[s]:
                            if c['k'] == 'rld': rl |= (sd == s) & go & in_range & ~stg & (loaded[ai] == 0) & (p >= c['cost'])
                    if rl.any():
                        p -= np.where(rl, 8, 0); loaded[ai[rl]] = 1; out_rld[ai[rl]] += 1
                strike(go & ~(stg & ~in_range) & ~rl, False)
            p = np.minimum(p + gain, 10); gain[:] = 0
            strike(rl, False)
            strike(go & (in_range | chg) & ~stg & ~rl, True)
            if rules and paid:   # superpowers that buy one more attack after its actions (7 Dec card check)
                for s in SIDES:
                    for c in pc[s]:
                        if c['k'] not in ('xa', 'xas', 'xaa', 'xak'): continue
                        p = np.minimum(p + gain, 10); gain[:] = 0
                        xo = (sd == s) & act0 & ((p >= c['cost']) if variant == 'allin' else (p - c['cost'] >= 0))
                        if c['k'] == 'xas': xo &= stam[ai] > 2   # not when the self-damage could finish it
                        if c['k'] == 'xak': xo &= rng.random(n) < c['n'] / 100   # only after it Dazes or KOs an enemy (Angela, 14 Dec)
                        if not xo.any(): continue
                        p -= np.where(xo, c['cost'], 0)
                        strike(xo, True, None if c['k'] == 'xaa' else {'free': True})
                        if c['k'] == 'xas':   # 1 damage to itself if the attack roll had a failure
                            fd = max([o['dice0'] for o in opts[s] if o['cost'] == 0] or [5])
                            hurt = np.minimum(xo & (rng.random(n) < 1 - (7 / 8) ** fd), stam[ai]).astype(int)
                            stam[ai] -= hurt; dmg_on[ai] += hurt
            engaged[ai] |= act0
            if wk:
                if paid:
                    pl = ~reb & (~weak[ai] | (weak_on[ai] != tgt)) & (p + gain - 2 >= reserve(sd, False))
                    weak[ai] |= pl; weak_on[ai] = np.where(pl, tgt, weak_on[ai]); p -= np.where(pl, 2, 0)
            if rules:
                for s in SIDES:
                    on = (sd == s) & ~reb
                    for c in pc[s]:
                        if c['k'] in ACTIVE:
                            ok = on & ((p >= c['cost']) if variant == 'real' else np.full(n, c['cost'] == 0 and variant == 'always'))
                            if c['k'] in ('xt', 'xc', 'xu'):   # throws: Power spent only when there is something to throw at it
                                pt = (c['n'] // 100 + c['n'] % 100 * (1 - c['n'] // 100 / 100)) / 100 if c['k'] == 'xu' else c['n'] / 100
                                use = ok & (rng.random(n) < pt); cc = dict(c, n=100) if c['k'] != 'xu' else dict(c, n=c['n'] // 100 * 100 + 0)
                                if c['k'] == 'xu':
                                    ter = rng.random(n) < (c['n'] // 100) / max(pt * 100, 1e-9)
                                    dmg = np.where(use, np.where(ter, collision(n), thrown(n)), 0)
                                elif c['k'] == 'xc':
                                    dmg = np.where(use, thrown(n), 0)
                                else:
                                    dmg = np.where(use, extra_damage(cc, n), 0)
                                p -= np.where(use, c['cost'], 0)
                            else:
                                dmg = np.where(ok, extra_damage(c, n, card['slug']), 0); p -= np.where(ok, c['cost'], 0)
                            dealt += dmg; out_extra[ai] += dmg
                            if 'xheal' in flags and not noheal:
                                h = np.minimum(dmg, dmg_on[ai]); stam[ai] += h; dmg_on[ai] -= h
                    for c in pc[s]:
                        if c['k'] in ('xdd', 'xib') and variant in ('real', 'allin'):
                            if c['k'] == 'xdd':   # Devil's Due: spend a token (keeping one), 5 dice: 1 damage per hit, 1 Power per wild
                                ok = on & (ddt[ai] >= 2) & (p >= c['cost'])
                                f = rng.integers(0, 8, size=(n, 5)); dmg = np.where(ok, ((f == 2) | (f == 3)).sum(1), 0)
                                p += np.where(ok, (f == 1).sum(1), 0); ddt[ai] -= ok
                                out_extra[ai] += dmg
                            else:   # How Can I be of Service?: Place, then an Infernal Bargain (1 damage at most; a token if it damages)
                                ok = on & (p >= c['cost'])
                                a_ = okmask(roll(np.full(n, 6)), ATT).sum(1); d_ = okmask(roll(def_dice('M', n)), DEF).sum(1)   # Infernal Bargain is Mystic
                                dmg = np.where(ok & (a_ > d_), 1, 0); ddt[ai] = np.minimum(ddt[ai] + dmg, 3)
                            p -= np.where(ok, c['cost'], 0); dealt += dmg
                        if c['k'] == 'exc':   # Consuming Blight, paid with Evolution tokens
                            ok = on & (evo[ai] >= c['cost']) if variant in ('real', 'allin') else np.zeros(n, bool)
                            dmg = np.where(ok, extra_damage(dict(c, k='xc'), n), 0); evo[ai] -= np.where(ok, c['cost'], 0)
                            dealt += dmg; out_extra[ai] += dmg
                for s in SIDES:
                    for c in pc[s]:
                        if c['k'] == 'gE': p += np.where(sd == s, c['n'], 0)
                        if c['k'] == 'vamp' and not noheal:   # 1 per Bleeding enemy, each within Range 3 half the time
                            nb = ((ec[ai, 0, 2] > 0) & (rng.random(n) < .5)).astype(int) + ((ec[ai, 1, 2] > 0) & (rng.random(n) < .5)).astype(int)
                            h = np.where((sd == s) & ~reb, np.minimum(nb, dmg_on[ai]), 0); stam[ai] += h; dmg_on[ai] -= h
                            p += np.where((sd == s) & ~reb, nb, 0)
                        if c['k'] == 'hf' and not noheal:   # Healing Factor: remove damage at the end of its activation
                            h = np.where((sd == s) & ~reb, np.minimum(c['n'], dmg_on[ai]), 0)
                            stam[ai] += h; dmg_on[ai] -= h
            if TF:
                spent = p_start - p
                if TF == 'emma': sd = np.where(sd0 >= 2, sd0 % 2, sd)
                elif TF == 'msm': sd = sd % 2
                elif TF == 'cm': sd = np.where((sd >= 2) & (p <= 3), sd % 2, sd)
                elif TF == 'pym-ant': sd = np.where(reb, sd, np.where(sd0 >= 2, sd0 % 2, sd0 % 2 + 2))
                elif TF == 'pym-wasp': sd = np.where(reb, sd, sd0 % 2 + 2)
                elif TF == 'hood': sd = np.where((sd0 >= 2) & (spent >= 4), sd0 % 2, sd)
                side[ai] = np.where(stam[ai] > 0, sd % 2 + (sd >= 2) * 2, side[ai]) | (side[ai] % 2)
            pw[ai] = np.minimum(p + gain, 10)
            bl = (mc[ai, 2] > 0) & (stam[ai] > 0); stam[ai] -= bl; dmg_on[ai] += bl   # Bleed: 1 damage at the end of its activation
            mc[ai] = np.maximum(mc[ai] - (np.arange(len(MYC)) != 4), 0)
            out_dmg[ai] += dealt; acts[ai] += ~reb; spends[ai] += used
            if kor:   # Untamed Cosmic Entity: 5 Phoenix tokens at the end of an activation, then it is KO'd
                injacts[ai] += (side[ai] % 2 == 1) & ~reb; alive[ai[(injacts[ai] >= kor)]] = False
        defend(up & alive & (stam > 0), False, 1 - first)
        # Focus (8 Dec 2026): the second enemy follows up with another attack in the same activation, so it takes three a round
        defend(up & alive & (stam > 0), False, 1 - first, cont=True)
        # cleanup
        dz = alive & (stam == 0)
        di = np.where(dz)[0]
        if imm:
            hl = np.minimum(pw[di], dmg_on[di]); stam[di] += hl; dmg_on[di] -= hl; pw[di] = 0; immtok[di] = True
            alive[di[stam[di] == 0]] = False
        else:
            # 8 Dec fix: an Injured character at 0 stamina here (its own self-damage, or Bleed at the end of its activation) is KO'd,
            # not given a fresh Injured side; But HOW!? (Bob) keeps him in, Dazed, losing 3 Power (no Activated token yet)
            inj = di[side[di] % 2 == 1]
            if rules and any(c['k'] == 'bh' for c in pc[1]): pw[inj] = np.maximum(pw[inj] - 3, 0)
            else: alive[inj] = False; di = di[side[di] % 2 == 0]
            side[di] = side[di] | 1; stam[di] = sides[1]['st']; dmg_on[di] = 0   # Injured; a transformed character keeps its Form
            if hb: pw[di] = 0
    A = max(acts.sum(), 1)
    return hits.mean(), out_dmg.sum() / A, spends.sum() / A, out_extra.sum() / A, out_cond.sum() / A, out_other.sum() / A


def needs_close(card):
    return card.get('stealth') or any(('~c' in c or '~f' in c) for s in (card['H'], card['I']) for c in s['codes'])

HEALING = ('hf', 'hact', 'hb', 'hpay', 'hmv', 'vamp', 'xheal', 'bs')
def heals(card):
    return (any(parse_code(c) and parse_code(c)['k'] in HEALING for s in (card['H'], card['I']) for c in s['codes'])
            or any(':h1' in a or ':hx' in a or ':hd' in a or ':hal' in a for s in (card['H'], card['I']) for a in s['atks']))

def burst_main(only=()):
    out = {}
    for card in CARDS:
        if not heals(card) or (only and card['key'] not in only) or (not only and '+' in card['key']): continue
        r = {}
        for t in 'PEM':
            r[t] = duel(card, t, 'real', noheal=True)[0]
        r['avg'] = sum(r[t] for t in 'PEM') / 3
        if needs_close(card):
            r['close'] = {t: duel(card, t, 'real', close=True, noheal=True)[0] for t in 'PEM'}
            r['avg_close'] = sum(r['close'].values()) / 3
        out[card['key']] = r
        print(card['key'], round(r['avg'], 2), flush=True)
    json.dump(out, open('field_burst_part.json' if only else 'field_burst.json', 'w'), indent=0)

if __name__ == '__main__' and 'burst' in sys.argv:
    burst_main([a for a in sys.argv[1:] if a not in ('burst',) and not a.isdigit()]); sys.exit()
if __name__ == '__main__':
    only = [a for a in sys.argv[1:] if not a.isdigit()]
    res = {}
    for card in CARDS:
        if (only and card['key'] not in only) or (not only and '+' in card['key']): continue
        r = {}
        for v in ('stats', 'always', 'real', 'allin'):
            tt = {}; dd = []; ss = []; xx = []; cc = []; oo = []
            for t in 'PEM':
                h, dpa, spr, ex, cd, ot = duel(card, t, v)
                tt[t] = h; dd.append(dpa); ss.append(spr); xx.append(ex); cc.append(cd); oo.append(ot)
            r[v] = dict(tough=tt, avg=sum(tt.values()) / 3, dpa=sum(dd) / 3, spend_rate=sum(ss) / 3, extra=sum(xx) / 3,
                        conds=sum(cc) / 3, conds_other=sum(oo) / 3)
            if needs_close(card) and v != 'stats':
                tc = {t: duel(card, t, v, close=True)[0] for t in 'PEM'}
                r[v]['close'] = tc; r[v]['avg_close'] = sum(tc.values()) / 3
        res[card['key']] = r
        print(f"{card['key']:36} T{card['threat']} {r['stats']['avg']:5.2f} {r['always']['avg']:5.2f} {r['real']['avg']:5.2f} {r['allin']['avg']:5.2f}"
              f" | dpa {r['always']['dpa']:.2f} {r['real']['dpa']:.2f}" + (f" | close {r['real']['avg_close']:.2f}" if 'avg_close' in r['real'] else ''), flush=True)
    json.dump(res, open('field_part.json' if only else 'field.json', 'w'), indent=0)
