// Scenarios from history, country reactions, achievements and news
Object.assign(T, Object.fromEntries(Object.entries({
  order: 'Κοινωνία|Society', c0: 'Σε τάξη|In order', c1: 'Γεμάτα νοσοκομεία|Hospitals full', c2: 'Ταραχές|Riots', c3: 'Στρατός|Army in the streets', c4: 'Σιωπή|Silence', d1: 'Πεθαίνουν περισσότεροι.|More of the sick die.', d2: 'Ανοιχτά σύνορα, αργή έρευνα.|Open borders, slow research.', d3: 'Κλειστά όλα, πιο αργή μετάδοση.|All shut, slower spread.', d4: 'Κανείς δεν απαντά πια.|Nobody answers any more.',
  zero: 'Ποιος είναι ο Patient Zero;|Who is Patient Zero?', zerosub: 'Ο πρώτος άνθρωπος που αρρωσταίνει. Αλλάζει πώς ξεκινά η επιδημία.|The first person to fall ill. It changes how the outbreak begins.', winter: 'Χειμώνας|Winter', summer: 'Καλοκαίρι|Summer', spring: 'Άνοιξη|Spring', autumn: 'Φθινόπωρο|Autumn', easier: 'πιο εύκολη μετάδοση|spreads more easily', harder: 'πιο δύσκολη μετάδοση|spreads less easily',
  credits: 'Εικόνες της Γης: NASA (Black Marble, Blue Marble, GIBS). Ανάγλυφο: Mapzen Terrain Tiles σε AWS. Δρόμοι: Natural Earth. Φωνή: Kokoro. Η μελωδία του Ring Around the Rosie είναι παραδοσιακή.|Pictures of the Earth: NASA (Black Marble, Blue Marble, GIBS). Relief: Mapzen Terrain Tiles on AWS. Roads: Natural Earth. Voice: Kokoro. The tune of Ring Around the Rosie is traditional.',
  exit: 'Έξοδος|Exit',
  betaT: 'Έκδοση beta|Beta version', betaOk: 'Το κατάλαβα|Got it',
  betaW: 'Η παλιά σου πρόοδος σβήστηκε με αυτή την ενημέρωση.|This update erased your old progress.',
  beta1: 'Το παιχνίδι είναι ακόμα σε δοκιμή.|The game is still being tested.',
  beta2: 'Κάθε ενημέρωση σβήνει την πρόοδό σου:|Every update erases your progress:',
  beta3: 'τα στελέχη που άνοιξες, τα επιτεύγματα, τα ρεκόρ και την παρτίδα που έχεις στη μέση.|the strains you opened, your achievements, your best scores and the game you left halfway.',
  beta4: 'Η γλώσσα και οι ρυθμίσεις ήχου μένουν. Όταν τελειώσει η beta, οι ενημερώσεις δεν θα σβήνουν πια την πρόοδο.|Your language and sound settings stay. Once the beta ends, updates will no longer erase progress.',
  gotit: 'Εντάξει|Got it', skipall: 'Χωρίς οδηγό|Skip the guide', guide: 'Οδηγός από την αρχή|Restart the guide', guideon: 'Θα τον δεις στην επόμενη παρτίδα.|You will see it in your next game.',
  needwin: 'Κέρδισε πρώτα με|Win first with', opened: 'Άνοιξε νέο στέλεχος|New strain open',
  hist: 'Από την ιστορία|From history', rules: 'Ειδικοί κανόνες|Special rules', book: 'Εγκυκλοπαίδεια|Encyclopaedia', ach: 'Επιτεύγματα|Achievements', music: 'Μουσική|Music', fxs: 'Εφέ|Effects', react: 'Αντίδραση|Reaction', with: 'Συνδυάζεται με|Combines with', active: 'ενεργό|active', sources: 'Για περισσότερα|Read more', fact: 'Στην πραγματικότητα|In reality', newach: 'Νέο επίτευγμα|New achievement',
  tapnode: 'Άγγιξε μια ιδιότητα. Οι κίτρινες γραμμές δείχνουν ποιες συνδυάζονται για μετάδοση, οι κόκκινες για θάνατο.|Tap a trait. Yellow lines show which ones combine to spread, red lines which combine to kill.',
  r1: 'Καραντίνα|Quarantine', r2: 'Μάσκες|Masks', r3: 'Άρνηση|Denial', r4: 'Ενημέρωση|Public advice', bookhint: 'Κάθε ιδιότητα βασίζεται σε πραγματική βιολογία. Το παιχνίδι υπερβάλλει στους αριθμούς.|Every trait is based on real biology. The game exaggerates the numbers.',
}).map(([k, v]) => [k, tr(v)])));
// type: the strain it forces. year, pop: how many people lived then, against today. from: where history began
const HIST = {
  h944: { ic: 'bread', type: 'fung', year: 944, pop: .035, from: 'FR', n: '944: Φωτιά του Αγίου Αντωνίου|944: Saint Anthony’s fire', d: 'Σίκαλη με εργότιο δηλητηριάζει την Ακουιτανία. Χωρίς αεροπλάνα, λίγα πλοία.|Rye with ergot poisons Aquitaine. No planes, few ships.', x: 1.35, sea: .6, cure: .72 },
  h1347: { ic: 'rat', type: 'bact', year: 1347, pop: .055, from: 'KG', n: '1347: Μαύρος Θάνατος|1347: Black Death', d: 'Η πανώλη ξεκινά από την Κεντρική Ασία και φτάνει στη Μεσόγειο με πλοία.|Plague leaves Central Asia and reaches the Mediterranean by ship.', x: 1.3, sea: .8, cure: .72 },
  h1832: { ic: 'ship', type: 'bact', year: 1832, pop: .15, from: 'IN', n: '1832: Τα χρόνια της χολέρας|1832: The cholera years', d: 'Η Yersinia παίζει τον ρόλο της χολέρας. Ατμόπλοια παντού, πόλεις χωρίς υπονόμους.|Yersinia stands in for cholera. Steamships everywhere, cities without sewers.', x: 1.2, sea: 1.6, cure: .85, wet: .2 },
  h1900: { ic: 'fly', type: 'para', year: 1900, pop: .21, from: 'UG', n: '1900: Ασθένεια του ύπνου|1900: Sleeping sickness', d: 'Η μύγα τσε-τσε σαρώνει την Ουγκάντα και το Κονγκό.|The tsetse fly sweeps Uganda and the Congo.', x: 1.25, sea: 1.2, cure: .85 },
  h1918: { ic: 'lung', type: 'virus', year: 1918, pop: .235, from: 'US', n: '1918: Η μεγάλη γρίπη|1918: The great flu', d: 'Στρατιώτες γυρίζουν από τον πόλεμο. Κανένα εμβόλιο, κανένα αντιβιοτικό.|Soldiers come home from the war. No vaccine, no antibiotics.', x: 1.2, sea: 2.2, cure: .8 },
  h1986: { ic: 'meat', type: 'prion', year: 1986, pop: .65, from: 'GB', n: '1986: Τρελές αγελάδες|1986: Mad cows', d: 'Μια νέα νόσος σε βρετανικά βοοειδή. Κανείς δεν ξέρει ότι περνά στον άνθρωπο.|A new disease in British cattle. Nobody knows it can pass to people.', x: 1.15, sea: 1.3, cure: .95, air: 1 },
};
for (const [k, h] of Object.entries(HIST)) { h.n = tr(h.n); h.d = tr(h.d); SCENS[k] = h; }
const ACH = [
  ['first', 'drop', 'Πρώτο κρούσμα|First case', 'Ξεκίνα μια επιδημία.|Start an outbreak.'], ['c50', 'plane', 'Ταξιδιώτης|Traveller', 'Μόλυνε 50 χώρες σε μία παρτίδα.|Infect 50 countries in one game.'], ['all', 'crowd', 'Παντού|Everywhere', 'Μόλυνε και τις 173 χώρες.|Infect all 173 countries.'], ['bn', 'cell', 'Δισεκατομμύριο|A billion', 'Ένα στα οκτώ άτομα της Γης μολυσμένο μαζί.|One in eight people on Earth infected at once.'],
  ['win', 'moon', 'Σβηστά φώτα|Lights out', 'Κέρδισε μία φορά.|Win once.'], ['brutal', 'sun', 'Χωρίς έλεος|No mercy', 'Κέρδισε στη Βάναυση.|Win on Brutal.'], ['fast', 'hour', 'Βιαστικός|In a hurry', 'Κέρδισε πριν από τη μέρα 700.|Win before day 700.'], ['quiet', 'mask', 'Αθόρυβα|Quietly', 'Μόλυνε 100 χώρες πριν σε προσέξουν.|Infect 100 countries before anyone notices.'], ['late', 'syr', 'Στο παρά πέντε|At the last moment', 'Κέρδισε με τη θεραπεία πάνω από 90%.|Win with the cure above 90%.'],
  ['lab5', 'flask', 'Εχθρός της AEGIS|Enemy of AEGIS', 'Χάλασε 5 εργαστήρια σε μία παρτίδα.|Wreck 5 labs in one game.'], ['combo6', 'chain', 'Χημεία|Chemistry', 'Κάνε 6 συνδυασμούς σε μία παρτίδα.|Make 6 combos in one game.'], ['form3', 'coat', 'Μεταμόρφωση|Metamorphosis', 'Φτάσε στην τρίτη μορφή.|Reach the third form.'], ['pure', 'egg', 'Σιωπηλός φονιάς|Silent killer', 'Κέρδισε με το πολύ 12 ιδιότητες.|Win with 12 traits or fewer.'], ['gl', 'ice', 'Επιτέλους, Γροιλανδία|Greenland at last', 'Μόλυνε τη Γροιλανδία.|Infect Greenland.'],
  ['hist', 'rat', 'Ιστορικός|Historian', 'Κέρδισε ένα ιστορικό σενάριο.|Win a scenario from history.'], ['hist6', 'bread', 'Χίλια χρόνια|A thousand years', 'Κέρδισε και τα 6 ιστορικά σενάρια.|Win all 6 scenarios from history.'], ['six', 'petri', 'Συλλέκτης|Collector', 'Κέρδισε και με τα 6 στελέχη.|Win with all 6 strains.'], ['lose', 'pill', 'Έχασες;|You lost?', 'Άσε τον κόσμο να σωθεί.|Let the world be saved.'],
].map(([id, ic, n, d]) => ({ id, ic, n: tr(n), d: tr(d) }));
// headlines by stage. {c} country, {n} the name of the disease
const HEAD = {
  early: ['Παράξενη γρίπη σε νοσοκομείο: {c}|Strange flu in a hospital: {c}', 'Κλειστό σχολείο για προληπτικούς λόγους: {c}|School closed as a precaution: {c}', 'Γιατρός προειδοποιεί στο διαδίκτυο. Κανείς δεν απαντά|A doctor posts a warning online. Nobody replies', 'Φαρμακεία ξεμένουν από θερμόμετρα: {c}|Pharmacies run out of thermometers: {c}'],
  mid: ['Άδεια ράφια, γεμάτοι διάδρομοι νοσοκομείων: {c}|Empty shelves, full hospital corridors: {c}', 'Οι καμπάνες χτυπούν όλη μέρα: {c}|The bells ring all day: {c}', 'Εκδρομικά λεωφορεία γίνονται ασθενοφόρα: {c}|Tour buses become ambulances: {c}', 'Κάποιος έγραψε στον τοίχο: «{n}»|Someone wrote on the wall: “{n}”', 'Τα παιδιά έφτιαξαν τραγουδάκι για την «{n}»|Children have made up a rhyme about “{n}”'],
  late: ['Το δελτίο ειδήσεων δεν βγήκε απόψε: {c}|There was no evening news tonight: {c}', 'Κανείς δεν σηκώνει το τηλέφωνο: {c}|Nobody picks up the phone: {c}', 'Δορυφόρος: άλλη μια πόλη χωρίς φώτα, {c}|Satellite: another city without lights, {c}', 'Οι κούνιες κουνιούνται μόνες τους: {c}|The swings are moving by themselves: {c}', 'Κάποιος τραγουδάει ακόμα στον ασύρματο: {c}|Someone is still singing on the radio: {c}'],
};
for (const k in HEAD) HEAD[k] = HEAD[k].map(tr);

// The first person to fall ill. Each one has a good side and a bad side; the effects are applied in stats() and newGame()
const ZERO = [
  { id: 'trav', ic: 'plane', n: 'Ταξιδιώτης|Traveller', d: 'Τα αεροπλάνα μεταφέρουν την αρρώστια πιο συχνά.|Planes carry the disease more often.', b: 'Η αρρώστια γίνεται αντιληπτή νωρίτερα.|The disease is noticed sooner.', fx: { air: 1.6, land: 1.1, show: 1.25 } },
  { id: 'doc', ic: 'syr', n: 'Γιατρός|Doctor', d: 'Η αρρώστια κρύβεται και η έρευνα αργεί 8%.|The disease stays hidden and research is 8% slower.', b: 'Μεταδοτικότητα −5%.|Infectivity −5%.', fx: { hide: .75, slow: .08, mul: .95 } },
  { id: 'farm', ic: 'wheat', n: 'Αγρότης|Farmer', d: 'Πιο εύκολη μετάδοση σε φτωχές χώρες και μέσα από τα σύνορα.|Spreads better in poor countries and across borders.', b: 'Πιο δύσκολη μετάδοση σε πλούσιες χώρες.|Spreads worse in rich countries.', fx: { poor: .12, land: 1.4, rich: -.08 } },
  { id: 'sold', ic: 'helm', n: 'Στρατιώτης|Soldier', d: 'Τα σύνορα κλείνουν πιο αργά και οι ταραχές έρχονται νωρίτερα.|Borders close later and riots come sooner.', b: 'Ξεκινάς με 3 DNA αντί για 6.|You start with 3 DNA instead of 6.', fx: { riot: 1.6 } },
  { id: 'sail', ic: 'ship', n: 'Ναύτης|Sailor', d: 'Τα πλοία μεταφέρουν την αρρώστια πολύ πιο συχνά.|Ships carry the disease far more often.', b: 'Τα αεροπλάνα τη μεταφέρουν πιο σπάνια.|Planes carry it less often.', fx: { sea: 2, air: .65 } }
];
// Months matter: +1 is deep winter, -1 is high summer, 0 near the equator
const SEASON = { virus: .14, bact: -.10, fung: -.06, para: -.16, prion: 0, ice: .20 };
const GUIDE = [
  ['pick', 'Εδώ είναι όλος ο κόσμος. Διάλεξε τη χώρα του Patient Zero. Οι πυκνές και φτωχές χώρες με πολλούς γείτονες είναι καλή αρχή.|This is the whole world. Pick the country of Patient Zero. Crowded, poor countries with many neighbours are a good start.'],
  ['orb', 'Αυτή η κόκκινη φυσαλίδα είναι DNA. Πάτα την πριν χαθεί. Βγαίνουν όσο μολύνεις καινούριους ανθρώπους και χώρες.|This red bubble is DNA. Tap it before it fades. They appear while you infect new people and countries.'],
  ['evo', 'Έχεις αρκετό DNA. Άνοιξε την Εξέλιξη και διάλεξε την πρώτη σου ιδιότητα.|You have enough DNA. Open Evolve and choose your first trait.'],
  ['tree', 'Η γκρίζα γραμμή δείχνει τη σειρά. Οι κίτρινες και οι κόκκινες δείχνουν ποιες ιδιότητες δυναμώνουν μαζί. Πάρε πρώτα μεταδοτικότητα.|The grey line shows the order. Yellow and red lines show which traits are stronger together. Take infectivity first.'],
  ['power', 'Η δύναμη του στελέχους σου είναι έτοιμη. Πάτα το στρογγυλό κουμπί για να τη χρησιμοποιήσεις.|The power of your strain is ready. Tap the round button to use it.'],
  ['seen', 'Σε ανακάλυψαν. Από τώρα τρέχει η θεραπεία, η πράσινη μπάρα. Αν φτάσει το 100%, έχασες.|They have found you. The cure is now running: the green bar. If it reaches 100%, you lose.'],
  ['lab', 'Η AEGIS άνοιξε εργαστήριο. Επιταχύνει τη θεραπεία. Πάτα το φιαλίδιο για να το μολύνεις, αν η χώρα έχει κρούσματα.|AEGIS has opened a lab. It speeds up the cure. Tap the flask to infect it, if the country has cases.'],
  ['kill', 'Έφτασες σχεδόν παντού. Τώρα πάρε ιδιότητες με θνησιμότητα. Κερδίζεις μόνο αν δεν μείνει κανείς.|You have reached almost everywhere. Now take traits with lethality. You win only when nobody is left.']
].map(([id, s]) => ({ id, s: tr(s) }));
ZERO.forEach(z => { z.n = tr(z.n); z.d = tr(z.d); z.b = tr(z.b); });
