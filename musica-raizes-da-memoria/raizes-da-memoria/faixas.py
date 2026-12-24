"""Faixas-base do briefing por mapa (24/12). Ordem = ordem de geração. id: (título, bpm, tom, descrição, estrutura)"""
COMUM = (" Original instrumental chamber music for a rural folk-fantasy storybook game, delicate Brazilian soul, nostalgic, comforting and quietly magical."
         " Real acoustic instruments, close, human phrasing with breath, pauses and natural dynamics, simple memorable melody, lots of space."
         " No vocals, no drum kit, no synths, not epic, not childish. Pristine high fidelity, warm natural room, not bass heavy.")
def E_(*s): return "\n\n".join(f"[{x}]" for x in s)
FAIXAS = {
 "06_bosque_da_nascente": ("Raízes da Memória", 62, "D major",
  "A solo harp opens intimately, then a felt piano sings a tender, unforgettable lead melody, upfront and clear; a wooden recorder answers it, a warm cello replies, and very soft strings bloom slowly. Quiet wonder, a spring being born from an ancient tree, the origin of life and memory.",
  E_("Intro - solo harp, intimate, sparse","Verse - felt piano melody over harp","Verse - wooden recorder answers the piano, warm cello","Chorus - gentle discovery and wonder, soft strings, melody blooms","Bridge - cello and harp, very quiet","Verse - piano melody returns, recorder replies","Outro - solo harp, same mood as the beginning")),
 "05_campos_dos_ventos": ("Onde o Vento Descansa", 76, "G major",
  "Fingerpicked nylon guitar and ringing ten-string viola caipira flow together under a long, singing wooden flute melody, upfront; a delicate mandolin answers, with light warm strings. Freedom, golden summer, rolling Italian hills, happy nostalgia, long flowing phrases like tall grass in the breeze. Very warm.",
  E_("Intro - nylon guitar, flowing arpeggios","Verse - wooden flute long melody over guitar","Verse - viola caipira and mandolin answer the flute","Chorus - warm, open, light strings, soaring flute","Bridge - viola caipira alone with guitar, tender","Verse - flute melody returns, softer","Outro - nylon guitar arpeggios, gentle")),
 "07_povo_da_raiz": ("Canção da Madeira Antiga", 68, "A minor",
  "Earthy viola caipira plays a rustic, solid, warm lead melody, upfront; a gritty, tender rabeca folk fiddle answers, with hammered dulcimer, deep cello and a softly hand-played skin drum. Ancestral, cozy, organic, the feeling of wood, soil and patient handcraft.",
  E_("Intro - solo viola caipira, earthy","Verse - viola caipira melody, soft hand drum","Verse - rabeca answers, cello underneath","Chorus - viola caipira, rabeca and dulcimer together, warm","Bridge - cello and dulcimer, ancient, quiet","Verse - viola caipira melody returns","Outro - solo viola caipira")),
 "08_bom_povo": ("Jardim do Invisível", 56, "E minor",
  "Weightless harp and glassy celesta trade slow, delicate phrases; a breathy wooden flute floats a mysterious, beautiful lead melody, upfront; tiny bronze bells shimmer rarely over very soft sustained high strings. Airy, mystical, enchanted, a secret forest outside of time. No low drums, no percussion beat.",
  E_("Intro - harp, distant bronze bells","Verse - wooden flute melody, airy, over harp","Verse - celesta answers the flute","Chorus - soft sustained strings, enchanted, floating","Bridge - celesta and bells, very sparse","Verse - flute melody returns, quieter","Outro - harp and one bell, still")),
 "02_vila_dravoks": ("Pedra e Brasa", 72, "D minor",
  "Plucked folk lute-viola carries an old, handmade, welcoming lead melody, upfront; hammered dulcimer answers with a warm glow, low cello hums, a wooden flute replies, light wooden percussion taps softly like distant careful craft. Miners and blacksmiths who care for each other, firelight on stone. Not a march, not tavern music.",
  E_("Intro - plucked viola, warm and old","Verse - plucked viola melody, soft wooden taps","Verse - hammered dulcimer answers, cello","Chorus - wooden flute joins, glowing, welcoming","Bridge - cello and dulcimer, embers, quiet","Verse - plucked viola melody returns","Outro - plucked viola alone")),
 "03_vila_pescorins": ("Abraço do Rio", 70, "F major",
  "Gently rocking nylon guitar in a slow, boat-like sway carries the music; a transverse flute sings a light, friendly lead melody, upfront; a mellow clarinet answers, and a discreet soft accordion breathes long notes behind. Friendship and daily life by the river. Fluid, not dance music.",
  E_("Intro - nylon guitar, gentle rocking","Verse - flute melody over guitar","Verse - clarinet answers, soft accordion","Chorus - flute and clarinet in dialogue, warm","Bridge - accordion and guitar, tender, quiet","Verse - flute melody returns","Outro - nylon guitar rocking, soft")),
 "04_vila_cururitos": ("Pequeno Refúgio", 64, "C major",
  "A soft kalimba plays a small, affectionate, memorable lead melody, upfront; a warm clarinet answers in long phrases, with light string pizzicato and rare touches of wooden marimba. Finding a hidden community that lives in peace. Enchanting and tender, mature and calm.",
  E_("Intro - solo kalimba, sparse","Verse - kalimba melody, soft pizzicato","Verse - clarinet answers, tender","Chorus - clarinet and kalimba together, marimba touches","Bridge - clarinet and pizzicato, quiet","Verse - kalimba melody returns","Outro - solo kalimba")),
 "01_caverna_andar1": ("Ecos da Terra, andar 1", 62, "B minor",
  "A soft cello sings a slow, serene, mysterious lead melody, upfront; felt piano answers with sparse notes, a bass clarinet murmurs low, wooden marimba ripples gently, and very rare celesta touches glint like crystal. Natural cave reverberation, depth and wonder. Peaceful, never horror, never combat.",
  E_("Intro - felt piano, sparse, echoing","Verse - cello melody, serene","Verse - bass clarinet answers, soft marimba","Chorus - cello and piano, wonder, celesta glints","Bridge - marimba and bass clarinet, very quiet","Verse - cello melody returns","Outro - felt piano, echoing, calm")),
 "09_ilha_chegada": ("As Seis Memórias, chegada", 60, "D minor",
  "Very discreet and misty: a lone soft piano states a short, haunting, unmistakable melody, upfront, with long silences; harp and a breathy alto flute answer from far away over barely audible strings. Arriving by boat at an unknown island in the fog, calm, nostalgic, a new world.",
  E_("Intro - solo piano, short clear motif, long pauses","Verse - piano motif, distant harp","Verse - alto flute answers the motif","Chorus - motif in piano and flute, soft strings","Bridge - harp alone, mist","Verse - piano motif returns","Outro - solo piano motif, fading into calm")),
}
