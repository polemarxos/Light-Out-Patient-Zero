// The six strains. One line per trait:
// icon ; cost ; infectivity,severity,lethality ; name Greek|English ; fact Greek|English ; extra effects
// A line that starts with / begins a new chain: it does not need the trait before it.
// Combos: two icons ; infectivity,lethality ; name Greek|English. sources: overviews for further reading, shown in the encyclopedia.
const RAW = {
virus: { n: 'Ιός|Virus', org: 'Γρίπη και κορονοϊοί|Influenza and coronaviruses', def: 'Κορόνα|Crown', inf: 1.32, mut: .004, cure: .75, hard: 0.71,
d: 'Περνάει γρήγορα από τον έναν στον άλλο και ξεφεύγει όταν πλησιάζει η θεραπεία.|Passes quickly from one person to the next and slips away as the cure closes in.',
pw: ['coat', 130, 'Νέα παραλλαγή|New variant', 'Θεραπεία −14%. Οι θεραπευμένοι ξανακολλάνε.|Cure −14%. The cured can catch it again.'],
rows: {
'Είσοδος στο κύτταρο|Cell entry': `
spike;6;3,0,0;Πρωτεΐνη ακίδα|Spike protein;Κουμπώνει σε υποδοχέα του κυττάρου και ανοίγει τον δρόμο.|It docks with a receptor on the cell and opens the way in.
key;9;3,0,0;Υποδοχέας ACE2|ACE2 receptor;Από εδώ μπαίνει ο SARS-CoV-2. Υπάρχει σε πνεύμονες, έντερο και αγγεία.|SARS-CoV-2 enters here. It is found in the lungs, gut and blood vessels.
sciss;13;4,0,0;Σημείο φουρίνης|Furin site;Ένζυμο του ίδιου του σώματος κόβει την ακίδα και την ενεργοποιεί.|One of the body’s own enzymes cuts the spike and arms it.
/cell;8;3,0,0;Σύντηξη μεμβρανών|Membrane fusion;Ο ιός ενώνει το περίβλημά του με το κύτταρο και αδειάζει μέσα.|The virus merges its envelope with the cell and empties itself inside.
/coat;9;3,0,0;Πρωτεΐνη H|H protein;Η αιμοσυγκολλητίνη, το H στο H1N1. Πιάνεται από σιαλικά οξέα στην αναπνευστική οδό.|Haemagglutinin, the H in H1N1. It grips sialic acids in the airway.
fold;12;3,0,0;Πρωτεΐνη N|N protein;Η νευραμινιδάση, το N στο H1N1. Ελευθερώνει τους νέους ιούς από το κύτταρο.|Neuraminidase, the N in H1N1. It frees new viruses from the cell.;air.4
petri;14;5,0,0;Υψηλό ιικό φορτίο|High viral load;Περισσότεροι ιοί σε κάθε ανάσα σημαίνουν ευκολότερη μετάδοση.|More virus in every breath means easier spread.`,
'Μετάδοση|Transmission': `
drop;7;3,0,0;Σταγονίδια|Droplets;Βγαίνουν με τον βήχα και πέφτουν σε κοντινή απόσταση.|They leave with a cough and land close by.;air.6
wind;12;4,0,0;Αεροζόλ|Aerosols;Μικροσκοπικά σωματίδια που αιωρούνται σε κλειστούς χώρους.|Tiny particles that hang in closed rooms.;air1 rich.1
mask;15;3,0,0;Μέσα από τη μάσκα|Around the mask;Μια μάσκα που δεν εφαρμόζει αφήνει τον αέρα να περνά από τα πλάγια.|A loose mask lets air in at the sides.;rich.18
/chain;8;2,0,0;Μολυσμένες επιφάνειες|Contaminated surfaces;Ο ιός της γρίπης ζει ώρες πάνω σε χερούλια και κέρματα.|Flu virus survives for hours on handles and coins.;sea1.5
/hour;9;3,0,0;Φορείς χωρίς συμπτώματα|Silent carriers;Πολλοί μεταδίδουν πριν νιώσουν άρρωστοι.|Many people pass it on before they feel ill.;hide.8 air.6
crowd;13;5,0,0;Υπερμετάδοση|Superspreading;Λίγοι άνθρωποι προκαλούν τα περισσότερα κρούσματα.|A few people cause most of the cases.
plane;16;2,0,0;Διεθνείς πτήσεις|International flights;Ένας ιός κάνει τον γύρο του κόσμου σε λίγες μέρες.|A virus can circle the world in days.;air2`,
'Άμυνα και γονίδια|Defence and genes': `
rna;7;1,0,0;Λάθη αντιγραφής|Copying errors;Οι ιοί RNA κάνουν συχνά λάθη. Έτσι ο στόχος του εμβολίου μετακινείται.|RNA viruses often make mistakes. So the target of the vaccine keeps moving.;slow.06
moon;11;2,0,0;Αντιγονική ολίσθηση|Antigenic drift;Μικρές αλλαγές κάθε χρόνο. Γι’ αυτό αλλάζει το εμβόλιο της γρίπης.|Small changes every year. That is why the flu vaccine changes.;slow.09 reinf.01
dna;16;3,0,0;Αντιγονική μετατόπιση|Antigenic shift;Δύο ιοί γρίπης ανταλλάσσουν γονίδια και βγαίνει ένας νέος.|Two flu viruses swap genes and a new one appears.;slow.1 back10
/lock;9;2,0,0;Φρένο στην ιντερφερόνη|Interferon block;Σιωπά ο πρώτος συναγερμός του κυττάρου.|The cell’s first alarm falls silent.;hide.85 slow.05
anti;13;3,0,0;Διαφυγή από αντισώματα|Antibody escape;Παραλλαγές που τα παλιά αντισώματα δεν αναγνωρίζουν πια.|Variants that old antibodies no longer recognise.;reinf.02 slow.07
/syr;12;1,0,0;Κενά στον εμβολιασμό|Vaccine gaps;Όπου λίγοι έχουν ανοσία, ο ιός βρίσκει δρόμο.|Where few are immune, the virus finds a way.;poor.12 slow.06
pill;17;1,0,0;Αντοχή στα αντιιικά|Antiviral resistance;Το 2008 η οσελταμιβίρη δεν έπιανε πια σε στελέχη H1N1.|In 2008 some H1N1 strains stopped responding to oseltamivir.;rich.35 slow.08`,
'Ζώα και κλίμα|Animals and climate': `
feather;8;2,0,0;Υδρόβια πουλιά|Water birds;Η φυσική δεξαμενή των ιών γρίπης Α.|The natural reservoir of influenza A viruses.;land1
meat;11;3,0,0;Χοίροι|Pigs;Κολλάνε γρίπη πουλιών και ανθρώπων, οπότε οι ιοί ανακατεύονται.|They catch both bird and human flu, so the viruses mix.;land.8 poor.1
/neur;10;2,0,0;Νυχτερίδες|Bats;Φιλοξενούν πολλούς κορονοϊούς χωρίς να αρρωσταίνουν βαριά.|They host many coronaviruses without falling badly ill.;hot.15 back4
/ice;8;0,0,0;Χειμερινό κύμα|Winter wave;Στις εύκρατες χώρες η γρίπη κορυφώνεται τον χειμώνα.|In temperate countries flu peaks in winter.;cold.4
cryst;13;1,0,0;Ξηρός αέρας|Dry air;Σε χαμηλή υγρασία τα σταγονίδια στεγνώνουν και αιωρούνται.|In low humidity droplets dry out and stay aloft.;cold.35 dry.3
/sun;8;0,0,0;Τροπική γρίπη|Tropical flu;Στους τροπικούς κυκλοφορεί όλο τον χρόνο.|In the tropics it circulates all year.;hot.35
water;13;2,0,0;Λύματα|Sewage;Κορονοϊοί εντοπίζονται στα λύματα πριν γεμίσουν τα νοσοκομεία.|Coronaviruses show up in sewage before hospitals fill.;hot.2 wet.2`,
'Αναπνοή|Breath': `
temp;4;2,1,0;Πυρετός|Fever;Το σώμα ανεβάζει θερμοκρασία για να δυσκολέψει τον ιό.|The body raises its temperature to slow the virus.
eye;6;3,2,0;Επιπεφυκίτιδα|Conjunctivitis;Κόκκινα μάτια που τρέχουν.|Red, running eyes.
/lung;11;3,6,4;Ιογενής πνευμονία|Viral pneumonia;Οι κυψελίδες γεμίζουν υγρό.|The air sacs fill with fluid.;cold.1
tube;16;1,8,7;Οξεία δύσπνοια|Lung failure;Το οξυγόνο δεν περνά πια στο αίμα.|Oxygen no longer reaches the blood.
biof;20;3,10,11;Δευτερογενής λοίμωξη|Secondary infection;Το 1918 πολλοί πέθαναν από βακτήρια που ήρθαν μετά τον ιό.|In 1918 many died from bacteria that followed the virus.
/tooth;5;2,2,0;Απώλεια γεύσης|Loss of taste;Συχνό σύμπτωμα της COVID-19.|A common symptom of COVID-19.`,
'Όλο το σώμα|Whole body': `
gut;6;3,2,0;Διάρροια|Stomach upset;Οι κορονοϊοί μολύνουν και το έντερο.|Coronaviruses infect the gut too.
/blood;12;0,8,7;Θρόμβοι|Blood clots;Η βαριά COVID-19 πήζει το αίμα σε μικρά αγγεία.|Severe COVID-19 clots blood in small vessels.
heart;18;0,11,12;Μυοκαρδίτιδα|Myocarditis;Φλεγμονή του καρδιακού μυός.|Inflammation of the heart muscle.
/brain;11;0,8,4;Εγκεφαλίτιδα|Encephalitis;Σπάνια, η γρίπη φτάνει ως τον εγκέφαλο.|Rarely, flu reaches the brain.;slow.09
/kid;14;0,9,9;Νεφρική ανεπάρκεια|Kidney failure;Συχνή στις μονάδες εντατικής.|Common in intensive care.
sun2;24;2,15,18;Καταιγίδα κυτταροκινών|Cytokine storm;Το ανοσοποιητικό υπεραντιδρά και καταστρέφει το ίδιο το σώμα.|The immune system overreacts and damages the body itself.` },
combos: `spike+key;3,0;Τέλειο ταίριασμα|Perfect fit
key+sciss;3,0;Έτοιμη ακίδα|Primed spike
coat+fold;4,0;H και N|H and N
petri+plane;4,0;Φορτωμένη πτήση|Loaded flight
drop+wind;4,0;Κλειστό δωμάτιο|Closed room
hour+crowd;5,0;Το πάρτι|The party
feather+meat;4,0;Δοχείο ανάμειξης|Mixing vessel
dna+meat;5,0;Πανδημική γρίπη|Pandemic flu
moon+anti;4,0;Μάταιο εμβόλιο|Outdated vaccine
ice+cryst;4,0;Κλειστά παράθυρα|Closed windows
lung+biof;0,6;Φθινόπωρο του 1918|Autumn 1918
blood+heart;0,6;Έμφραγμα|Heart attack
tube+sun2;0,8;Λευκοί πνεύμονες|White lungs`,
sources: [['Flerlage κ.ά., Nature Reviews Microbiology 2021', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC8023351'], ['PLOS Biology: influenza and coronaviruses', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC8718010'], ['CDC: 1918 pandemic', 'https://archive.cdc.gov/www_cdc_gov/flu/pandemic-resources/1918-pandemic-h1n1.html']] },

bact: { n: 'Βακτήριο|Bacterium', org: 'Yersinia pestis, η πανώλη|Yersinia pestis, plague', def: 'Πανώλη|Plague', inf: 1.14, mut: .0015, cure: .62, hard: 0.77,
d: 'Το βακτήριο του Μαύρου Θανάτου. Όσο προχωρά η θεραπεία, τόσο δυναμώνει.|The bacterium of the Black Death. The further the cure gets, the stronger it grows.',
pw: ['plas', 140, 'Ανθεκτικότητα|Resistance', 'Παγώνει τη θεραπεία για 35 μέρες.|Freezes the cure for 35 days.'],
rows: {
'Φορείς|Carriers': `
flea;6;3,0,0;Ψύλλοι|Fleas;Μεταφέρουν το βακτήριο από τον αρουραίο στον άνθρωπο.|They carry the bacterium from rat to human.;hot.1
biof;10;4,0,0;Βιοφίλμ στον ψύλλο|Biofilm in the flea;Φράζει τον πεπτικό σωλήνα του ψύλλου, που πεινασμένος τσιμπά ξανά.|It blocks the flea’s gut, and the starving flea bites again.
/rat;8;3,0,0;Αρουραίοι|Rats;Ζουν δίπλα στον άνθρωπο και πεθαίνουν πρώτοι.|They live beside people and die first.;poor.15 land.6
ship;12;2,0,0;Αμπάρια πλοίων|Ships’ holds;Το 1347 η πανώλη μπήκε στη Μεσόγειο με εμπορικά πλοία.|In 1347 plague entered the Mediterranean on trading ships.;sea3
/wheat;9;2,0,0;Άγρια τρωκτικά|Wild rodents;Μαρμότες και γερβίλοι κρατούν την πανώλη ζωντανή ως σήμερα.|Marmots and gerbils keep plague alive to this day.;dry.35 cold.2 land.8
/tick;9;3,0,0;Ψείρες σώματος|Body lice;Ερευνητές πιστεύουν ότι βοήθησαν στις μεσαιωνικές επιδημίες.|Researchers suspect they helped medieval epidemics.;cold.2
fly;14;3,0,0;Κατοικίδια|Pets;Γάτες που κυνηγούν μολυσμένα τρωκτικά αρρωσταίνουν και μεταδίδουν.|Cats that hunt infected rodents fall ill and pass it on.;rich.3`,
'Από άνθρωπο σε άνθρωπο|Person to person': `
crowd;7;3,0,0;Στενή επαφή|Close contact;Η πνευμονική πανώλη θέλει κοντινή απόσταση.|Pneumonic plague passes only at close range.
drop;11;4,0,0;Σταγονίδια|Droplets;Ο βήχας του ασθενούς φτάνει για να κολλήσεις.|A patient’s cough is enough.;air1
plane;15;2,0,0;Ταξίδια|Travel;Λίγες μέρες επώασης φτάνουν για μια πτήση.|A few days of incubation are enough for a flight.;air2
/meat;8;3,0,0;Μολυσμένο κρέας|Infected meat;Έχουν κολλήσει άνθρωποι από κρέας καμήλας και μαρμότας.|People have caught it from camel and marmot meat.;dry.2 land.6
/mask;10;2,0,0;Ρούχα και κουβέρτες|Clothes and blankets;Ψύλλοι ταξιδεύουν μέσα σε υφάσματα.|Fleas travel inside cloth.;sea1.5 cold.2
/hour;9;2,0,0;Χρόνος επώασης|Incubation;Μία έως επτά μέρες χωρίς κανένα σημάδι.|One to seven days without a sign.;hide.8 air.6
soil;13;1,0,0;Επιβίωση στο χώμα|Survival in soil;Έχει βρεθεί ζωντανό σε χώμα όπου ψόφησαν άρρωστα ζώα.|It has been found alive in soil where sick animals died.;relapse.03 corpse.03`,
'Άμυνα|Defence': `
caps;7;2,0,0;Κάψα F1|F1 capsule;Σαν γλίτσα γύρω από το κύτταρο: τα μακροφάγα δεν το πιάνουν.|A slime coat: macrophages cannot get a grip.;cold.15 hot.15
syr;12;3,0,0;Σύστημα Yop|Yop system;Μια μοριακή σύριγγα που παραλύει τα κύτταρα της άμυνας.|A molecular syringe that paralyses defence cells.;slow.06
/iron;8;2,0,0;Κλοπή σιδήρου|Iron theft;Με τη γερσινιαβακτίνη αρπάζει τον σίδηρο του ξενιστή.|With yersiniabactin it steals the host’s iron.
cell;12;3,0,0;Μέσα στα μακροφάγα|Inside macrophages;Στην αρχή κρύβεται μέσα στα κύτταρα που έρχονται να το φάνε.|At first it hides inside the very cells that come to eat it.;hide.85 rich.12
/coat;9;1,0,0;Αθέατη μεμβράνη|Stealth membrane;Στους 37°C αλλάζει τον λιποπολυσακχαρίτη του και δεν χτυπά συναγερμός.|At 37°C it changes its lipopolysaccharide and no alarm sounds.;hide.75 hot.1
/sciss;11;3,0,0;Πρωτεάση Pla|Pla protease;Διαλύει θρόμβους και απλώνεται στους ιστούς.|It dissolves clots and spreads through tissue.
stom;13;2,0,0;Τοξίνη Ymt|Ymt toxin;Το προστατεύει μέσα στο έντερο του ψύλλου.|It protects the bacterium inside the flea’s gut.;hot.3 wet.1`,
'Αντοχή στα φάρμακα|Drug resistance': `
plas;8;1,0,0;Πλασμίδια|Plasmids;Μικροί κύκλοι DNA με γονίδια λοιμογόνου δράσης.|Small circles of DNA that carry virulence genes.;feed.2
fold;12;2,0,0;Σύζευξη|Conjugation;Δύο βακτήρια ενώνονται και μοιράζονται πλασμίδια.|Two bacteria join and share plasmids.;feed.2 slow.05
pill;17;2,0,0;Πολυανθεκτικό στέλεχος|Multidrug-resistant strain;Το 1995 βρέθηκε ένα στη Μαδαγασκάρη.|One was found in Madagascar in 1995.;rich.35 slow.1 back10
/bottle;9;1,0,0;Διάσπαση αντιβιοτικών|Breaking antibiotics;Ένζυμα που κόβουν το φάρμακο πριν δράσει.|Enzymes that cut the drug before it works.;rich.3
gut;12;1,0,0;Αντλίες εκροής|Efflux pumps;Πετάνε το φάρμακο έξω από το κύτταρο.|They throw the drug out of the cell.;rich.2 slow.06
/egg;10;1,0,0;Επίμονα κύτταρα|Persister cells;Μερικά κοιμούνται, και το φάρμακο δεν πιάνει όσα κοιμούνται.|Some go to sleep, and the drug misses sleepers.;relapse.02 slow.07
neur;13;3,0,0;Αίσθηση απαρτίας|Quorum sensing;Μιλούν με μόρια και δρουν όταν είναι πολλά.|They talk with molecules and act when they are many.;feed.15`,
'Βουβωνική πανώλη|Bubonic plague': `
temp;4;2,1,0;Ρίγος και πυρετός|Chills and fever;Ξεκινά ξαφνικά, μέσα σε ώρες.|It starts suddenly, within hours.
skin;7;2,3,1;Βουβώνες|Buboes;Πρησμένοι λεμφαδένες, μεγάλοι σαν αυγό.|Swollen lymph nodes, as big as an egg.
blood;14;0,8,8;Σηψαιμία|Septicaemia;Το βακτήριο περνά στο αίμα και φτάνει παντού.|The bacterium enters the blood and reaches everywhere.
bone;20;0,11,12;Γάγγραινα|Gangrene;Δάχτυλα και μύτη μαυρίζουν. Ίσως από εκεί βγήκε το «Μαύρος».|Fingers and nose turn black, one possible reason for the name.
/liver;12;0,7,6;Ηπατική βλάβη|Liver damage;Συκώτι και σπλήνα γεμίζουν νεκρωτικές εστίες.|Liver and spleen fill with dead patches.
/brain;12;0,8,5;Πανωλική μηνιγγίτιδα|Plague meningitis;Σπάνια αλλά βαριά επιπλοκή.|A rare but severe complication.;slow.08`,
'Πνευμονική και σήψη|Pneumonic and sepsis': `
lung;12;5,8,8;Πνευμονική πανώλη|Pneumonic plague;Χωρίς αγωγή είναι σχεδόν πάντα θανατηφόρα.|Without treatment it is almost always fatal.
tube;18;2,11,11;Αιμόπτυση|Coughing blood;Ο πνεύμονας καταστρέφεται σε μία ως δύο μέρες.|The lung is destroyed in a day or two.
/tox;11;0,7,7;Ενδοτοξίνη|Endotoxin;Κομμάτια νεκρών βακτηρίων που ρίχνουν την πίεση.|Pieces of dead bacteria that make blood pressure fall.
heart;17;0,10,11;Θρόμβοι παντού|Clots everywhere;Το αίμα πήζει στα μικρά αγγεία, και μετά δεν πήζει πουθενά.|Blood clots in small vessels, then nowhere at all.
kid;23;0,14,17;Σηπτικό σοκ|Septic shock;Τα όργανα σταματούν ένα ένα.|Organs stop one after another.
/eye;5;1,3,0;Παραλήρημα|Delirium;Ο πυρετός μπορεί να φέρει σύγχυση και περιπλάνηση.|Fever can bring confusion and wandering.;ctrl.12` },
combos: `flea+biof;4,0;Μπλοκαρισμένος ψύλλος|Blocked flea
flea+rat;3,0;Αρουραίος και ψύλλος|Rat and flea
rat+ship;5,0;Το λιμάνι της Μεσσίνας|The port of Messina
wheat+soil;4,0;Αιώνια δεξαμενή|Endless reservoir
crowd+drop;4,0;Κοινή ανάσα|Shared breath
caps+syr;3,0;Ανίκητο στα μακροφάγα|Beyond the macrophages
iron+cell;3,0;Τροφή από μέσα|Fed from within
biof+stom;4,0;Σπίτι στον ψύλλο|At home in the flea
plas+fold;4,0;Διάδοση γονιδίων|Gene sharing
gut+bottle;4,0;Διπλή άμυνα|Double defence
skin+blood;0,5;Από τον βουβώνα στο αίμα|From bubo to blood
sciss+lung;4,5;Καταιγιστική πνευμονία|Fulminant pneumonia
tox+heart;0,6;Πήξη χωρίς τέλος|Endless clotting
blood+bone;0,6;Μαύρος Θάνατος|Black Death`,
sources: [['Yersinia pestis and plague: an updated view', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6760536'], ['Yersinia virulence factors, F1000Research 2016', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC4909105'], ['Spyrou κ.ά., Nature 2022', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC9217749']] },

fung: { n: 'Μύκητας|Fungus', org: 'Aspergillus, Candida auris, εργότιο|Aspergillus, Candida auris, ergot', def: 'Μούχλα|Mould', inf: 1.02, mut: .0015, trip: .5, cure: 1.12, hard: 0.52,
d: 'Ταξιδεύει δύσκολα, αλλά οι μολυσμένες χώρες που συνορεύουν δυναμώνουν η μία την άλλη.|Travels badly, but infected neighbours make each other stronger.',
pw: ['wind', 42, 'Νέφος σπορίων|Spore cloud', 'Μολύνει τη χώρα που θα διαλέξεις και ίσως τους γείτονές της.|Infects the country you choose, and perhaps its neighbours.', 1],
rows: {
'Σπόρια|Spores': `
wind;6;3,0,0;Κονίδια στον αέρα|Airborne conidia;Εισπνέουμε σπόρια Aspergillus κάθε μέρα χωρίς να το ξέρουμε.|We breathe in Aspergillus spores every day without knowing.;burst2
spor;11;3,0,0;Ως τις κυψελίδες|Small enough for the air sacs;Δύο με τρία χιλιοστά του χιλιοστού: φτάνουν ως τον βυθό του πνεύμονα.|Two to three thousandths of a millimetre: they reach the depths of the lung.;burst3
plaq;17;2,0,0;Αμέτρητα σπόρια|Countless spores;Ένα κεφάλι Aspergillus βγάζει χιλιάδες σπόρια.|One Aspergillus head makes thousands of spores.;burst7
/feather;9;2,0,0;Περιττώματα περιστεριών|Pigeon droppings;Εκεί ευδοκιμεί ο Cryptococcus.|Cryptococcus thrives there.;land1.2
/snail;10;2,0,0;Σπηλιές|Caves;Το Histoplasma ζει στο γκουανό των νυχτερίδων.|Histoplasma lives in bat guano.;wet.15 land.6
/drop;9;2,0,0;Σκόνη της ερήμου|Desert dust;Ο Coccidioides ταξιδεύει με αμμοθύελλες και φέρνει τον πυρετό της κοιλάδας.|Coccidioides rides dust storms and causes valley fever.;dry.4
plane;14;2,0,0;Ασθενείς που ταξιδεύουν|Travelling patients;Έτσι πέρασε η Candida auris από ήπειρο σε ήπειρο.|This is how Candida auris moved between continents.;air3 sea1.5`,
'Μυκήλιο|Mycelium': `
myc;7;2,0,0;Υφές|Hyphae;Νήματα που τρυπούν τον ιστό καθώς μεγαλώνουν.|Threads that pierce tissue as they grow.;net.2 land.5
chain;11;2,0,0;Διμορφισμός|Dimorphism;Κάποιοι μύκητες αλλάζουν από νήμα σε ζύμη μέσα στο σώμα.|Some fungi switch from thread to yeast inside the body.;net.2 hide.88
/biof;9;3,0,0;Βιοφίλμ|Biofilm;Η Candida στρώνεται πάνω σε καθετήρες και βαλβίδες.|Candida coats catheters and valves.;rich.2
bone;13;3,0,0;Κολλάει παντού|Sticks to everything;Η C. auris επιβιώνει εβδομάδες σε κρεβάτια και οθόνες νοσοκομείων.|C. auris survives for weeks on hospital beds and screens.;rich.2 net.15
/mush;9;3,0,0;Υγρά κτίρια|Damp buildings;Η μούχλα αγαπά τους τοίχους μετά από πλημμύρα.|Mould loves walls after a flood.;wet.25
soil;12;2,0,0;Κομπόστ και χώμα|Compost and soil;Το φυσικό σπίτι του Aspergillus fumigatus.|The natural home of Aspergillus fumigatus.;net.25 land.8
/crowd;10;4,0,0;Θάλαμοι νοσοκομείων|Hospital wards;Η C. auris περνά από ασθενή σε ασθενή.|C. auris passes from patient to patient.;rich.1`,
'Προσαρμογή|Adaptation': `
temp;8;1,0,0;Αντοχή στους 37°C|Survives 37°C;Οι περισσότεροι μύκητες δεν αντέχουν τους 37°C. Λίγοι τα καταφέρνουν.|Most fungi cannot stand 37°C. A few can.;hot.3
sun;12;1,0,0;Κλιματική αλλαγή|Climate change;Επιστήμονες εξετάζουν αν η ζέστη «εκπαίδευσε» τη C. auris.|Scientists are asking whether warming trained C. auris.;hot.35 dry.2
/ice;9;0,0,0;Αντοχή στο ψύχος|Cold hardiness;Μούχλες μεγαλώνουν και μέσα στο ψυγείο.|Moulds grow even inside a fridge.;cold.45
/moon;9;1,0,0;Μελανίνη|Melanin;Σκούρα χρωστική που προστατεύει από την ακτινοβολία και την άμυνα.|A dark pigment that shields it from radiation and immunity.;hide.85 dry.1
coat;12;2,0,0;Κρυμμένη β-γλυκάνη|Hidden beta-glucan;Σκεπάζει το σήμα που αναγνωρίζουν τα μακροφάγα.|It covers the signal macrophages look for.;hide.8 slow.05
/caps;10;2,0,0;Κάψα σακχάρων|Polysaccharide capsule;Το σήμα κατατεθέν του Cryptococcus.|The hallmark of Cryptococcus.;cold.25
iron;12;2,0,0;Σιδηροφόρα|Siderophores;Μόρια που αρπάζουν σίδηρο. Χωρίς αυτά δεν μολύνει.|Molecules that grab iron. Without them it cannot infect.`,
'Φάρμακα και αγροί|Drugs and fields': `
leaf;8;1,0,0;Μυκητοκτόνα στα χωράφια|Fungicides in the fields;Μοιάζουν με τα φάρμακά μας, και ο μύκητας τα μαθαίνει εκεί.|They resemble our medicines, and the fungus learns there.;slow.07
pill;12;2,0,0;Αντοχή στις αζόλες|Azole resistance;Εμφανίστηκε σε ασθενείς που δεν είχαν πάρει ποτέ φάρμακο.|It has appeared in patients who never took the drug.;rich.35 slow.06
bottle;17;1,0,0;Πολυανθεκτική ζύμη|Multidrug-resistant yeast;Στελέχη C. auris αντέχουν σε τρεις κατηγορίες φαρμάκων.|Some C. auris strains resist three classes of drugs.;rich.3 slow.12 back10
/wheat;8;2,0,0;Εργότιο στη σίκαλη|Ergot on rye;Μαύρα κέρατα στη θέση των σπόρων.|Black horns where the grains should be.;poor.12 cold.15
/syr;10;1,0,0;Λάθος διάγνωση|Misdiagnosis;Μοιάζει με φυματίωση ή καρκίνο.|It looks like tuberculosis or cancer.;hide.8 slow.06`,
'Όργανα|Organs': `
tooth;4;2,1,0;Στοματίτιδα|Oral thrush;Λευκές πλάκες από Candida.|White patches of Candida.
/lung;10;3,6,4;Μυκήτωμα|Fungus ball;Μπάλα από υφές μέσα σε παλιά κοιλότητα.|A ball of threads inside an old cavity.
tube;16;1,9,8;Διηθητική ασπεργίλλωση|Invasive aspergillosis;Οι υφές περνούν μέσα στα αγγεία του πνεύμονα.|Threads grow into the lung’s blood vessels.
blood;22;1,13,15;Μυκηταιμία|Fungaemia;Ο μύκητας κυκλοφορεί στο αίμα.|The fungus circulates in the blood.
/heart;17;0,10,10;Ενδοκαρδίτιδα|Endocarditis;Εγκαθίσταται πάνω στις βαλβίδες της καρδιάς.|It settles on the valves of the heart.
/brain;18;0,11,11;Μηνιγγίτιδα|Cryptococcal meningitis;Από τον Cryptococcus. Σκοτώνει κυρίως ανθρώπους με αδύναμο ανοσοποιητικό.|It mostly kills people with weak immunity.;slow.06
/kid;12;0,8,7;Νεφρικά αποστήματα|Kidney abscesses;Συχνός στόχος της Candida.|A frequent target of Candida.`,
'Τοξίνες και δέρμα|Toxins and skin': `
skin;4;3,1,0;Τριχοφυτία|Ringworm;Κόκκινα δαχτυλίδια που κολλάνε με την επαφή.|Red rings, contagious on contact.
/bread;12;2,2,2;Μολυσμένο ψωμί|Poisoned bread;Το αλεύρι με εργότιο έφερε τη «φωτιά του Αγίου Αντωνίου».|Flour with ergot brought Saint Anthony’s fire.;poor.15 sea1
apple;16;1,5,3;Χαμένες σοδειές|Lost harvests;Μυκητιάσεις καταστρέφουν μεγάλο μέρος των καλλιεργειών κάθε χρόνο.|Fungal disease destroys a large share of crops every year.;famine.0012 sea1.5
/eye;8;1,5,1;Παραισθήσεις|Hallucinations;Τα αλκαλοειδή του εργοτίου είναι συγγενικά με το LSD.|Ergot alkaloids are related to LSD.;slow.1
larva;15;0,9,8;Γάγγραινα από εργότιο|Ergot gangrene;Τα αγγεία κλείνουν και τα άκρα νεκρώνονται.|Vessels close and the limbs die.
/tox;11;0,7,6;Γλιοτοξίνη|Gliotoxin;Σκοτώνει τα κύτταρα της άμυνας.|It kills defence cells.;slow.05
liver;18;0,11,12;Αφλατοξίνη|Aflatoxin;Από τα ισχυρότερα φυσικά καρκινογόνα.|One of the most potent natural carcinogens.` },
combos: `wind+spor;4,0;Βαθιά ανάσα|Deep breath
feather+caps;4,0;Περιστέρια της πόλης|City pigeons
drop+sun;4,0;Πυρετός της κοιλάδας|Valley fever
myc+chain;4,0;Δύο πρόσωπα|Two faces
biof+bone;4,0;Κρεβάτι 12|Bed 12
bone+crowd;5,0;Κλειστός θάλαμος|Closed ward
moon+coat;3,0;Αόρατη μούχλα|Unseen mould
temp+sun;4,0;Πυρετός του πλανήτη|Fever of the planet
leaf+pill;5,0;Μαθήματα στο χωράφι|Lessons in the field
wheat+bread;4,3;Φωτιά του Αγίου Αντωνίου|Saint Anthony’s fire
bread+larva;0,7;Χρονιά 944|The year 944
lung+tube;0,5;Ρίζες στον πνεύμονα|Roots in the lung
tox+liver;0,6;Δηλητηριασμένη αποθήκη|Poisoned granary
blood+heart;0,6;Μούχλα στην καρδιά|Mould in the heart`,
sources: [['Lockhart κ.ά., Nature Reviews Microbiology 2023', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC10859884'], ['Tackling antifungal resistance, 2022', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC9466305'], ['World History Encyclopedia: St. Anthony’s Fire', 'https://www.worldhistory.org/St_Anthony%27s_Fire/']] },

para: { n: 'Παράσιτο|Parasite', org: 'Τρυπανόσωμα, τοξόπλασμα, ελονοσία|Trypanosoma, Toxoplasma, malaria', def: 'Τρυπάνι|Borer', inf: 1, mut: .0012, dna: .95, cure: .7, hard: 0.85,
d: 'Κρύβεται σε αυγά και εκκολάπτεται παντού μαζί. Στο τέλος κυβερνάει τους φορείς του.|Hides as eggs and hatches everywhere at once. In the end it rules its hosts.',
pw: ['pupp', 48, 'Μαριονέτες|Puppets', 'Μια χώρα ανοίγει όλα της τα σύνορα και μολύνεται.|A country opens all its borders and is infected.', 2],
rows: {
'Φορείς|Vectors': `
fly;6;3,0,0;Μύγα τσε-τσε|Tsetse fly;Μεταδίδει την ασθένεια του ύπνου στην υποσαχάρια Αφρική.|It spreads sleeping sickness in sub-Saharan Africa.;hot.15 dry.15
mosq;10;4,0,0;Ανωφελή κουνούπια|Anopheles mosquitoes;Μόνο τα θηλυκά τσιμπούν και μεταδίδουν ελονοσία.|Only females bite and spread malaria.;hot.25
temp;14;2,0,0;Τσίμπημα τη νύχτα|Biting at night;Ο ασθενής με πυρετό τραβά περισσότερο τα κουνούπια.|A feverish patient attracts more mosquitoes.;hot.15 wet.15
/tick;9;3,0,0;Τριατόμα|Kissing bugs;Τσιμπούν το πρόσωπο και αφήνουν το παράσιτο του Chagas.|They bite the face and leave the Chagas parasite.;poor.15 cold.15
/snail;9;3,0,0;Σαλιγκάρια γλυκού νερού|Freshwater snails;Μέσα τους μεγαλώνει το σχιστόσωμα πριν τρυπήσει το δέρμα μας.|Schistosomes grow inside them before piercing our skin.;wet.25
fish;12;3,0,0;Ωμό ψάρι|Raw fish;Με τον Anisakis και τον βοθριοκέφαλο στο πιάτο.|With Anisakis and the fish tapeworm on the plate.;rich.25 sea1.5
/flea;9;3,0,0;Γάτες|Cats;Μόνο στις γάτες ολοκληρώνει τον κύκλο του το τοξόπλασμα.|Only in cats does Toxoplasma complete its cycle.;rich.25 cold.2`,
'Κύκλος ζωής|Life cycle': `
egg;8;2,0,0;Αυγά|Eggs;Μια ασκαρίδα γεννά ως 200.000 αυγά τη μέρα.|An Ascaris female lays up to 200,000 eggs a day.;hatch.4
larva;12;2,0,0;Προνύμφες|Larvae;Ταξιδεύουν από το έντερο στον πνεύμονα και πίσω.|They travel from gut to lung and back.;hatch.6
worm;16;3,0,0;Ενήλικα|Adults;Η ταινία φτάνει τα δέκα μέτρα.|A tapeworm can reach ten metres.;hatch.8
/liver;10;2,0,0;Υπνοζωίτες|Hypnozoites;Το Plasmodium vivax κοιμάται μήνες μέσα στο συκώτι.|Plasmodium vivax sleeps for months in the liver.;relapse.03 cold.15
/soil;8;3,0,0;Γυμνά πόδια|Bare feet;Τα αγκυλόστομα μπαίνουν από το δέρμα.|Hookworms enter through the skin.;poor.2 dry.1
/water;9;3,0,0;Μολυσμένο νερό|Contaminated water;Κύστεις Giardia αντέχουν στο χλώριο.|Giardia cysts tolerate chlorine.;wet.15 rich.15
hour;13;2,0,0;Χρόνια λοίμωξη|Chronic infection;Μπορεί να ζει μέσα σου για δεκαετίες.|It can live inside you for decades.;hide.8`,
'Καμουφλάζ|Camouflage': `
coat;8;2,0,0;Αλλαγή μανδύα VSG|VSG coat switching;Το τρυπανόσωμα αλλάζει συνεχώς την πρωτεΐνη που φορά.|The trypanosome keeps changing the protein it wears.;hide.8 slow.05
moon;13;2,0,0;Κύματα στο αίμα|Waves in the blood;Κάθε φορά που η άμυνα κερδίζει, ξεκινά νέο κύμα.|Each time immunity wins, a new wave begins.;reinf.015 slow.06
/cell;9;2,0,0;Μέσα στα ερυθρά|Inside red cells;Το ερυθρό δεν έχει πυρήνα ούτε τρόπο να ζητήσει βοήθεια.|A red cell has no nucleus and no way to call for help.;hide.85
chain;12;3,0,0;Προσκόλληση στα αγγεία|Sticking to vessels;Τα μολυσμένα ερυθρά κολλούν στα τοιχώματα και αποφεύγουν τη σπλήνα.|Infected cells stick to vessel walls and avoid the spleen.
/lock;10;1,0,0;Κύστεις στον ιστό|Tissue cysts;Το τοξόπλασμα κλειδώνεται σε μυς και εγκέφαλο.|Toxoplasma locks itself in muscle and brain.;hide.8 rich.2
/pill;13;2,0,0;Αντοχή στην αρτεμισινίνη|Artemisinin resistance;Βρέθηκε πρώτα στη νοτιοανατολική Ασία.|It was first found in South-East Asia.;rich.3 slow.09
bottle;17;1,0,0;Αντοχή στη χλωροκίνη|Chloroquine resistance;Έκανε άχρηστο το φάρμακο σε μεγάλο μέρος του κόσμου.|It made the drug useless in much of the world.;rich.25 slow.08 back8`,
'Ταξίδι|Journey': `
meat;7;3,0,0;Ωμό κρέας|Raw meat;Τριχινέλλα και τοξόπλασμα περιμένουν μέσα στον μυ.|Trichinella and Toxoplasma wait inside the muscle.;land.8 air.6
/rat;8;2,0,0;Τρωκτικά|Rodents;Δεξαμενή για δεκάδες παράσιτα.|A reservoir for dozens of parasites.;poor.1 land.8
ship;12;1,0,0;Λιμάνια|Ports;Κουνούπια και αυγά ταξιδεύουν μέσα σε εμπορεύματα.|Mosquitoes and eggs travel with cargo.;sea3
/ice;9;0,0,0;Αντοχή στο ψύχος|Cold survival;Αυγά ασκαρίδας αντέχουν χρόνια στο χώμα.|Ascaris eggs last for years in soil.;cold.55
/syr;10;2,0,0;Μεταγγίσεις|Transfusions;Chagas και ελονοσία περνούν και με το αίμα.|Chagas and malaria also pass through blood.;air1.5 rich.12
/plane;12;2,0,0;Ελονοσία των αεροδρομίων|Airport malaria;Κουνούπια κατεβαίνουν από αεροπλάνα και τσιμπούν όσους μένουν κοντά.|Mosquitoes step off planes and bite people nearby.;air2
/leaf;9;1,0,0;Αποψίλωση|Deforestation;Οι άνθρωποι μπαίνουν στο δάσος και συναντούν νέους φορείς.|People enter the forest and meet new vectors.;land1 dry.25`,
'Μυαλό|Mind': `
neur;8;2,1,0;Χωρίς φόβο|Without fear;Ποντίκια με τοξόπλασμα παύουν να φοβούνται τη γάτα.|Rodents with Toxoplasma stop fearing cats.;ctrl.2 air.6
/brain;13;0,6,2;Μέσα στον εγκέφαλο|Into the brain;Το τρυπανόσωμα περνά τον αιματοεγκεφαλικό φραγμό.|The trypanosome crosses the blood–brain barrier.;ctrl.25 slow.07
eye;17;0,8,5;Ασθένεια του ύπνου|Sleeping sickness;Μέρα και νύχτα αντιστρέφονται, ώσπου δεν ξυπνάς.|Day and night reverse, until you no longer wake.;ctrl.2 slow.08
heart;22;0,12,14;Κώμα|Coma;Χωρίς αγωγή, η ασθένεια του ύπνου είναι σχεδόν πάντα θανατηφόρα.|Without treatment, sleeping sickness is almost always fatal.
/pupp;18;1,8,4;Έλεγχος συμπεριφοράς|Behaviour control;Αληθινό σε τρωκτικά και έντομα. Στους ανθρώπους είναι φαντασία.|Real in rodents and insects. In humans it is fiction.;sab.02 ctrl.2
/spor;11;0,6,3;Κύστεις στον εγκέφαλο|Brain cysts;Νευροκυστικέρκωση: προνύμφες ταινίας, συχνή αιτία επιληψίας.|Neurocysticercosis: tapeworm larvae in the brain, a common cause of epilepsy.;slow.05`,
'Σώμα|Body': `
gut;4;2,1,0;Κολικοί|Cramps;Φταίει το χθεσινό φαγητό, λένε.|Last night’s dinner, they say.
stom;8;3,3,1;Δυσεντερία|Dysentery;Η αμοιβάδα τρώει το τοίχωμα του εντέρου.|The amoeba eats the wall of the gut.;poor.1
/blood;12;0,7,7;Βαριά αναιμία|Severe anaemia;Τα ερυθρά σκάνε όλα μαζί.|Red cells burst all at once.
kid;18;0,11,11;Μαύρα ούρα|Blackwater fever;Επιπλοκή της ελονοσίας: νεφρά γεμάτα αιμοσφαιρίνη.|A malaria complication: kidneys full of haemoglobin.
bone;24;0,14,18;Εγκεφαλική ελονοσία|Cerebral malaria;Φράζουν τα αγγεία του εγκεφάλου.|The vessels of the brain are blocked.
/lung;13;1,8,7;Πνευμονικό οίδημα|Fluid in the lungs;Στη βαριά ελονοσία ο πνεύμονας γεμίζει υγρό.|In severe malaria the lungs fill with fluid.` },
combos: `mosq+temp;4,0;Πυρετός που καλεί|A fever that calls
fly+coat;4,0;Κύματα του ύπνου|Waves of sleep
snail+water;4,0;Λίμνη χωρίς κολύμπι|No swimming
egg+larva;4,0;Σμήνος|Swarm
flea+neur;5,0;Γάτα και ποντίκι|Cat and mouse
rat+flea;3,0;Επιστροφή στη γάτα|Back to the cat
liver+hour;4,0;Ο κοιμώμενος|The sleeper
cell+chain;4,0;Κρυμμένο στα τοιχώματα|Hidden in the walls
rat+ship;4,0;Κάτω από το κατάστρωμα|Below deck
pill+bottle;4,0;Άδειο φαρμακείο|Empty pharmacy
brain+eye;0,6;Αντίστροφες νύχτες|Reversed nights
pupp+heart;0,6;Βασιλιάς των ανθρώπων|King of men
blood+kid;0,6;Μαύρο νερό|Black water
chain+bone;0,8;Φραγμένα αγγεία|Blocked vessels`,
sources: [['Mugnier κ.ά., PLOS Pathogens 2016', 'https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5008768/'], ['Parasites across the blood–brain barrier, 2012', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC3396699'], ['Tissue tropism of trypanosomes, 2019', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6544988']] },

prion: { n: 'Πρίον|Prion', org: 'Κρόιτσφελντ-Γιάκομπ, τρελές αγελάδες, κούρου|Creutzfeldt–Jakob, mad cow disease, kuru', def: 'Λήθη|Oblivion', inf: .97, mut: 0, cure: 2.1, hard: 1.05,
d: 'Μια λάθος διπλωμένη πρωτεΐνη. Κανένα σύμπτωμα δεν φαίνεται, ώσπου να την ξυπνήσεις.|A misfolded protein. No symptom shows until you wake it.',
pw: ['brain', 1, 'Ξύπνημα|Awakening', 'Όλα τα συμπτώματα ξεκινούν μαζί. Δεν γυρίζει πίσω.|Every symptom begins at once. There is no going back.', 0, 1],
rows: {
'Αναδίπλωση|Folding': `
fold;7;3,0,0;Λάθος αναδίπλωση|Wrong fold;Η πρωτεΐνη PrP αλλάζει σχήμα και γίνεται επικίνδυνη.|The PrP protein changes shape and becomes dangerous.
chain;11;4,0,0;Αλυσιδωτή μετατροπή|Chain conversion;Κάθε λάθος πρωτεΐνη χαλά την επόμενη.|Each bad protein spoils the next.
petri;16;5,0,0;Σπόροι|Seeding;Μικρά κομμάτια σπάνε και ξεκινούν νέες αλυσίδες.|Small pieces break off and start new chains.
/plaq;9;3,0,0;Αμυλοειδείς πλάκες|Amyloid plaques;Στη νέα μορφή της νόσου μοιάζουν με λουλούδια.|In the variant form they look like flowers.
/moon;10;2,0,0;Στελέχη χωρίς γονίδια|Strains without genes;Ίδια πρωτεΐνη, άλλο σχήμα, άλλη ασθένεια.|Same protein, other shape, other disease.;slow.07
key;13;4,0,0;Κωδικόνιο 129|Codon 129;Μια θέση στο γονίδιο που επηρεάζει ποιος αρρωσταίνει.|One position in the gene that affects who falls ill.
/cell;9;3,0,0;Από νεύρο σε νεύρο|Nerve to nerve;Ταξιδεύει από το έντερο ως τον εγκέφαλο μέσα από νεύρα.|It travels from gut to brain along nerves.`,
'Τροφική αλυσίδα|Food chain': `
meat;6;3,0,0;Μολυσμένο βοδινό|Contaminated beef;Έτσι πέρασε στους ανθρώπους η νόσος των τρελών αγελάδων.|This is how mad cow disease reached people.;rich.15
wheat;10;3,0,0;Αλεύρι από κρέας|Meat-and-bone meal;Αγελάδες που έφαγαν αγελάδες.|Cows that were fed cows.;sea2 dry.15
ship;14;2,0,0;Εξαγωγές ζωοτροφών|Feed exports;Η επιδημία βγήκε από τη Βρετανία μαζί με το εμπόριο.|The epidemic left Britain with the trade.;sea2.5
/leaf;9;2,0,0;Ελάφια με CWD|Deer with CWD;Χρόνια νόσος που απλώνεται σε άγρια ελάφια της Β. Αμερικής.|A wasting disease spreading in wild North American deer.;land1.2 cold.25
soil;12;3,0,0;Στο χώμα|In the soil;Κολλά στον πηλό και μένει μολυσματικό για χρόνια.|It binds to clay and stays infectious for years.;dry.25 wet.15
/skin;9;3,0,0;Άρρωστα πρόβατα|Scrapie in sheep;Η τρομώδης νόσος (scrapie), γνωστή από τον 18ο αιώνα.|Known since the 18th century.;poor.15 land.8
/tooth;11;3,0,0;Κούρου|Kuru;Μεταδιδόταν με νεκρικά έθιμα στην Παπούα Νέα Γουινέα.|It spread through funeral rites in Papua New Guinea.;hot.3 corpse.03`,
'Ιατρείο|Clinic': `
sciss;7;2,0,0;Χειρουργικά εργαλεία|Surgical instruments;Η συνηθισμένη αποστείρωση δεν αρκεί.|Ordinary sterilisation is not enough.;rich.25
/syr;8;3,0,0;Αυξητική ορμόνη|Growth hormone;Πάνω από 220 κρούσματα από ορμόνη που βγήκε από πτώματα.|More than 220 cases from hormone taken from cadavers.;rich.2 air.6
bone;12;3,0,0;Μοσχεύματα μήνιγγας|Dura mater grafts;Άλλα τόσα κρούσματα, τα περισσότερα στην Ιαπωνία.|As many cases again, most of them in Japan.;air1.5
/blood;9;3,0,0;Μετάγγιση|Transfusion;Λίγα κρούσματα της νέας μορφής πέρασαν με αίμα.|A few variant cases passed through blood.;air1.5
plane;14;1,0,0;Δότες που ταξιδεύουν|Travelling donors;Χώρες απέκλεισαν αιμοδότες που είχαν ζήσει στη Βρετανία.|Countries turned away donors who had lived in Britain.;air2.5
/eye;10;2,0,0;Μοσχεύματα κερατοειδούς|Corneal grafts;Σπάνιος αλλά καταγεγραμμένος δρόμος.|A rare but recorded route.;rich.15 air.8
/crowd;10;4,0,0;Σιωπηλοί φορείς|Silent carriers;Κανείς δεν ξέρει πόσοι το κουβαλούν.|Nobody knows how many carry it.;hide.8`,
'Άφθαρτο|Indestructible': `
cryst;8;1,0,0;Αντέχει στον πάγο|Survives freezing;Η κατάψυξη δεν το πειράζει.|Freezing does not harm it.;cold.45
sun;12;1,0,0;Αντέχει στη φωτιά|Survives fire;Ίχνη έμειναν μολυσματικά και μετά από καύση στους 600°C.|Traces stayed infectious even after burning at 600°C.;hot.35 dry.2
/bottle;9;1,0,0;Αντέχει στη φορμόλη|Survives formalin;Το συντηρητικό των εργαστηρίων το σταθεροποιεί.|The laboratory preservative stabilises it.;cold.2 slow.06
/dna;12;0,0,0;Χωρίς DNA|No DNA;Κανένα γονίδιο για να στοχεύσει ένα φάρμακο.|No gene for a drug to target.;slow.16 back8
anti;16;1,0,0;Χωρίς ανοσία|No immune response;Το σώμα το θεωρεί δικό του και δεν βγάζει αντισώματα.|The body takes it for its own and makes no antibodies.;slow.12 rich.2
/hour;10;2,0,0;Δεκαετίες επώασης|Decades of incubation;Στο κούρου ξεπέρασε σε κάποιους τα 50 χρόνια.|In kuru it passed 50 years in some people.;hide.75
/pill;13;1,0,0;Κανένα φάρμακο|No treatment;Ως σήμερα δεν υπάρχει αγωγή που να το σταματά.|To this day no treatment stops it.;rich.3 slow.1`,
'Λήθη|Oblivion': `
neur;5;0,4,1;Κατάθλιψη|Depression;Συχνά το πρώτο σημάδι της νέας μορφής.|Often the first sign of the variant form.;slow.04
lock;9;0,7,3;Άνοια|Dementia;Εξελίσσεται σε εβδομάδες, όχι σε χρόνια.|It advances in weeks, not years.;slow.08
brain;18;0,13,14;Σπογγώδης εγκέφαλος|Spongiform brain;Ο εγκέφαλος γεμίζει μικροσκοπικές τρύπες.|The brain fills with microscopic holes.;slow.1
/spor;8;0,6,4;Μοιραία αϋπνία|Fatal insomnia;Κληρονομική νόσος: ο ύπνος χάνεται για πάντα.|An inherited disease: sleep is lost for good.;slow.07
heart;17;0,10,13;Κατάρρευση αυτόνομου|Autonomic collapse;Το αυτόνομο νευρικό σύστημα χάνει τον έλεγχο: ιδρώτας, ταχυκαρδία, πίεση.|Sweating, racing heart, pressure out of control.
/pupp;10;0,7,4;Αλλαγή χαρακτήρα|Personality change;Οι δικοί σου δεν σε αναγνωρίζουν.|Your own people do not recognise you.;ctrl.2`,
'Κίνηση|Movement': `
tube;5;0,4,1;Αστάθεια|Unsteadiness;Χάνεται ο συντονισμός στο βάδισμα.|Coordination is lost when walking.
worm;9;0,6,4;Μυόκλονος|Myoclonus;Απότομα τινάγματα των μυών.|Sudden jerks of the muscles.
larva;15;0,10,10;Ακινησία και σιωπή|Akinetic mutism;Ο ασθενής ούτε μιλά ούτε κινείται.|The patient neither speaks nor moves.
/temp;8;0,5,3;Το γέλιο του κούρου|The laughter of kuru;Κρίσεις γέλιου που έδωσαν στη νόσο το όνομα «γελαστός θάνατος».|Fits of laughter that gave it the name “laughing death”.
/lung;13;0,8,9;Πνευμονία από κατάποση|Aspiration pneumonia;Συχνή τελική αιτία θανάτου.|A frequent final cause of death.
kid;22;0,14,18;Τελικό στάδιο|Final stage;Οι περισσότεροι ασθενείς πεθαίνουν μέσα σε έναν χρόνο.|Most patients die within a year.` },
combos: `fold+chain;4,0;Ντόμινο|Dominoes
chain+petri;4,0;Σπασμένες αλυσίδες|Broken chains
fold+plaq;3,0;Φλοριδικές πλάκες|Florid plaques
meat+wheat;5,0;Τρελές αγελάδες|Mad cows
wheat+ship;4,0;Μολυσμένο φορτίο|Tainted cargo
leaf+soil;4,0;Μολυσμένο δάσος|Tainted forest
sciss+bone;4,0;Το επόμενο χειρουργείο|The next operation
blood+crowd;5,0;Τράπεζα αίματος|Blood bank
cryst+sun;4,0;Ούτε φωτιά ούτε πάγος|Neither fire nor ice
dna+anti;4,0;Τίποτα να χτυπήσεις|Nothing to hit
hour+moon;4,0;Χαμένες δεκαετίες|Lost decades
lock+brain;0,6;Σβησμένες μνήμες|Erased memories
spor+heart;0,7;Χωρίς ύπνο|No sleep
larva+kid;0,8;Σιωπή|Silence`,
sources: [['Brown κ.ά., Emerging Infectious Diseases 2012', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC3358170'], ['CDC: BSE', 'https://www.cdc.gov/prions/bse/index.html'], ['CDC: CJD infection control', 'https://www.cdc.gov/prions/cjd/infection-control.html']] },

ice: { n: 'Αρχαίος ιός|Ancient virus', org: 'Pithovirus sibericum, από το μόνιμα παγωμένο έδαφος|Pithovirus sibericum, from the permafrost', def: 'Παγετός|Frost', inf: 1.12, mut: .0015, cure: .82, hard: 0.58,
note: 'Ο Pithovirus είναι πραγματικός, αλλά μολύνει μόνο αμοιβάδες. Οι κλάδοι «Στον άνθρωπο» και «Χειμώνας» είναι φαντασία, και το λένε.|Pithovirus is real, but it infects only amoebae. The branches “In humans” and “Winter” are fiction, and say so.',
d: 'Κοιμόταν 30.000 χρόνια στους πάγους. Λατρεύει το κρύο και υποφέρει στη ζέστη.|It slept in the ice for 30,000 years. It loves the cold and suffers in the heat.',
pw: ['cryst', 120, 'Μεγάλος παγετός|The great freeze', 'Για 50 μέρες όλος ο κόσμος είναι παγωμένος.|For 50 days the whole world is frozen.'],
rows: {
'Πάγος|Ice': `
perm;6;3,0,0;Μόνιμα παγωμένο έδαφος|Permafrost;Κρύο, σκοτεινό, χωρίς οξυγόνο: το τέλειο ψυγείο.|Cold, dark, without oxygen: the perfect freezer.;cold.25
moon;10;3,0,0;30.000 χρόνια ύπνου|30,000 years asleep;Ερευνητές τον ξύπνησαν το 2014 από δείγμα της Σιβηρίας.|Researchers woke it in 2014 from a Siberian sample.;cold.25
cryst;14;3,0,0;Παχύ κέλυφος|Thick shell;Το περίβλημα προστατεύει το DNA από τον χρόνο.|The envelope protects its DNA from time.;cold.3 rich.15
/water;8;2,0,0;Λιώσιμο|Thaw;Κάθε καλοκαίρι λιώνει όλο και βαθύτερο στρώμα.|Every summer a deeper layer thaws.;sea1.2 wet.1
soil;12;3,0,0;Διάβρωση ακτών|Coastal erosion;Η παγωμένη ακτή γκρεμίζεται στη θάλασσα.|The frozen coast is falling into the sea.;sea2
/iron;9;3,0,0;Ορυχεία της Αρκτικής|Arctic mines;Τρυπάνια φέρνουν στην επιφάνεια ό,τι έμεινε θαμμένο.|Drills bring up whatever was buried.;land.8 cold.1
/rat;11;2,0,0;Κουφάρι ταράνδου|Reindeer carcass;Το 2016 άνθρακας ξύπνησε στη Γιαμάλ, πιθανότατα από παλιό κουφάρι.|In 2016 anthrax woke in Yamal, probably from an old carcass.;corpse.03 cold.15 poor.1`,
'Γίγας ιός|Giant virus': `
caps;7;3,0,0;Ορατός στο μικροσκόπιο|Visible under a microscope;Μήκος ενάμισι μικρόμετρο, όσο ένα βακτήριο.|One and a half micrometres long, the size of a bacterium.
bottle;11;4,0,0;Σαν αμφορέας|Like an amphora;Το όνομά του έρχεται από τον πίθο των αρχαίων.|Its name comes from the ancient Greek storage jar, pithos.
/dna;8;2,0,0;500 γονίδια|500 genes;Η γρίπη έχει λιγότερα από είκοσι.|Influenza has fewer than twenty.;slow.06
key;13;1,0,0;Άγνωστες πρωτεΐνες|Unknown proteins;Τα περισσότερα γονίδιά του δεν μοιάζουν με κανένα γνωστό.|Most of its genes resemble nothing known.;slow.12 back6
/spike;9;3,0,0;Φελλός στην άκρη|A cork at the tip;Ανοίγει σαν πώμα και αδειάζει μέσα στο κύτταρο.|It opens like a stopper and empties into the cell.
petri;12;4,0,0;Ιικό εργοστάσιο|Viral factory;Πολλαπλασιάζεται στο κυτταρόπλασμα, όχι στον πυρήνα.|It multiplies in the cytoplasm, not in the nucleus.
/cell;8;3,0,0;Αμοιβάδες|Amoebae;Ο πραγματικός του ξενιστής: τον καταπίνουν σαν τροφή.|Its real host: they swallow it as food.;wet.15`,
'Ταξίδι|Journey': `
feather;8;3,0,0;Αρκτικά πουλιά|Arctic birds;Το αρκτικό γλαρόνι πετά από πόλο σε πόλο κάθε χρόνο.|The Arctic tern flies from pole to pole each year.;land1.2 air.5
/fish;9;2,0,0;Κρύα ρεύματα|Cold currents;Το νερό των πόλων ταξιδεύει στον βυθό όλων των ωκεανών.|Polar water travels along the floor of every ocean.;sea2
ship;13;2,0,0;Βορειοδυτικό πέρασμα|Northwest Passage;Ο πάγος λιώνει και ανοίγουν νέοι δρόμοι για πλοία.|The ice melts and new shipping routes open.;sea2.5
/drop;8;3,0,0;Παγωμένη ανάσα|Frozen breath;Στο κρύο βλέπεις κάθε ανάσα.|In the cold you can see every breath.;air.8 cold.1
plane;13;2,0,0;Ψυχρός αέρας καμπίνας|Cold cabin air;Κρύος και ξηρός, όπως του αρέσει.|Cold and dry, just as it likes.;air2 dry.1
/meat;9;3,0,0;Κατεψυγμένα|Frozen food;Η ψυκτική αλυσίδα φτάνει σε κάθε χώρα.|The cold chain reaches every country.;rich.2 hot.15
/crowd;10;4,0,0;Χωρίς ανοσία|No immunity;Κανείς ζωντανός δεν τον έχει ξανασυναντήσει.|Nobody alive has met it before.;reinf.01`,
'Προσαρμογή|Adaptation': `
sun;8;1,0,0;Ανοχή στη ζέστη|Heat tolerance;Οι ιοί των πάγων πρέπει πρώτα να μάθουν τους 37°C.|Viruses from ice must first learn to live at 37°C.;hot.4
snail;12;2,0,0;Τροπικό στέλεχος|Tropical strain;Ξέχασε από πού ήρθε.|It has forgotten where it came from.;hot.35 wet.15
/wind;9;1,0,0;Αρκτική αφυδάτωση|Freeze-drying;Το ψύχος και ο ξηρός αέρας συντηρούν ό,τι ζει.|Cold and dry air preserve living things.;dry.4 cold.15
/coat;10;2,0,0;Ξένος για την άμυνα|A stranger to immunity;Κανένα αντίσωμα δεν ταιριάζει.|No antibody fits.;rich.25 hide.88
anti;14;2,0,0;Μωσαϊκό γονιδίων|Gene mosaic;Οι γίγαντες ιοί κλέβουν γονίδια από τους ξενιστές τους.|Giant viruses steal genes from their hosts.;slow.08 rich.2
/plaq;10;1,0,0;Ιοφάγοι|Virophages;Ιοί που μολύνουν γίγαντες ιούς. Εδώ έγιναν σύμμαχοι.|Viruses that infect giant viruses. Here they became allies.;feed.25
/pill;13;1,0,0;Χωρίς φάρμακο|No drug;Κανείς δεν έφτιαξε ποτέ κάτι εναντίον του.|Nobody ever made anything against it.;rich.3 slow.09`,
'Στον άνθρωπο (φαντασία)|In humans (fiction)': `
skin;4;3,1,0;Γαλάζιο δέρμα|Blue skin;Φαντασία. Στην πραγματικότητα η κυάνωση δείχνει έλλειψη οξυγόνου.|Fiction. In reality blue skin is a sign of too little oxygen.
/temp;5;2,2,0;Υποθερμία|Hypothermia;Φαντασία. Κάτω από τους 35°C η καρδιά κινδυνεύει.|Fiction. Below 35°C the heart is at risk.
lung;11;3,7,5;Πάγος στα πνευμόνια|Ice on the lungs;Φαντασία. Ο παγωμένος αέρας στενεύει τους βρόγχους.|Fiction. Freezing air does narrow the airways.
tube;17;1,10,10;Κρύσταλλοι στο αίμα|Crystals in the blood;Φαντασία. Οι κρύσταλλοι πάγου σκίζουν κύτταρα.|Fiction. Ice crystals do tear cells.
/bone;12;0,7,7;Κρυοπαγήματα|Frostbite;Φαντασία εδώ. Στο πραγματικό κρυοπάγημα ο ιστός νεκρώνεται.|Fiction here. In real frostbite the tissue dies.
/neur;11;0,7,4;Σύγχυση|Confusion;Φαντασία. Στην υποθερμία άνθρωποι βγάζουν τα ρούχα τους.|Fiction. In hypothermia people take off their clothes.;slow.08`,
'Χειμώνας (φαντασία)|Winter (fiction)': `
eye;5;1,3,0;Χιονοτύφλωση|Snow blindness;Φαντασία εδώ. Στ’ αλήθεια την προκαλεί το υπεριώδες φως.|Fiction here. In reality ultraviolet light causes it.
/kid;11;0,7,6;Κρύα νεφρά|Cold kidneys;Φαντασία. Το κρύο αυξάνει την παραγωγή ούρων.|Fiction. Cold does increase urine output.
heart;18;0,11,12;Παγωμένη καρδιά|Frozen heart;Φαντασία. Η βαριά υποθερμία φέρνει μαρμαρυγή.|Fiction. Severe hypothermia causes fibrillation.
blood;24;1,14,18;Αιώνιος ύπνος|Eternal sleep;Φαντασία. Κανείς δεν είναι νεκρός πριν ζεσταθεί, λένε οι γιατροί.|Fiction. Nobody is dead until warm and dead, doctors say.
/brain;14;0,9,7;Χειμερία νάρκη|Hibernation;Φαντασία. Οι αρκούδες ρίχνουν τον μεταβολισμό τους για μήνες.|Fiction. Bears lower their metabolism for months.;slow.08 ctrl.15
/wheat;14;1,6,4;Χρονιά χωρίς καλοκαίρι|Year without a summer;Αληθινό: το 1816 η σοδειά πάγωσε μετά την έκρηξη του Ταμπόρα.|True: in 1816 harvests froze after Tambora erupted.;famine.0011` },
combos: `perm+moon;4,0;Ξύπνημα|Waking
perm+water;4,0;Μεγάλο λιώσιμο|The great thaw
iron+rat;4,0;Ό,τι έμεινε θαμμένο|What was buried
caps+bottle;3,0;Ο πίθος|The jar
dna+key;4,0;Βιβλίο χωρίς λεξικό|A book with no dictionary
spike+petri;4,0;Ανοιχτό πώμα|Open stopper
soil+fish;5,0;Ακτή στη θάλασσα|Coast into sea
feather+drop;4,0;Από πόλο σε πόλο|Pole to pole
sun+snail;4,0;Λιωμένος|Melted
coat+crowd;4,0;Πρώτη συνάντηση|First contact
temp+lung;2,3;Ανάσα από πάγο|Breath of ice
tube+blood;0,7;Παγωμένες φλέβες|Frozen veins
kid+heart;0,6;Αργός χτύπος|Slow beat
heart+blood;0,6;Εποχή των παγετώνων|Ice age`,
sources: [['Legendre κ.ά., PNAS 2014', 'https://pubmed.ncbi.nlm.nih.gov/24591590/'], ['Nature News: giant virus from the ice', 'https://www.nature.com/articles/nature.2014.14801'], ['National Geographic 2014', 'https://www.nationalgeographic.com/news/2014/3/140303-giant-virus-permafrost-siberia-pithovirus-pandoravirus-science/']] },
};
// unpack
const STRAINS = {};
for (const [k, s] of Object.entries(RAW)) {
  const S = STRAINS[k] = { inf: s.inf, mut: s.mut, dna: s.dna, cure: s.cure, hard: s.hard, trip: s.trip, n: tr(s.n), org: tr(s.org), def: tr(s.def), d: tr(s.d), note: s.note && tr(s.note), sources: s.sources, nodes: {}, pw: { ic: s.pw[0], cd: s.pw[1], n: tr(s.pw[2]), d: tr(s.pw[3]), aim: s.pw[4] || 0, once: s.pw[5] || 0 } };
  S.b = Object.entries(s.rows).map(([name, txt], b) => {
    const row = []; let prev = null;
    for (let line of txt.trim().split('\n')) {
      const fresh = line[0] === '/'; if (fresh) line = line.slice(1);
      const [ic, cost, st, nm, fact, f = ''] = line.split(';'), [inf, sev, lt] = st.split(',').map(Number), fx = {};
      for (const e of f.split(' ')) { const m = e.match(/^([a-z]+)([\d.]+)$/); if (m) fx[m[1]] = +m[2]; }
      const n = S.nodes[ic] = { id: ic, ic: ic.replace('2', ''), b, c: row.length, cost: +cost, inf, sev, let: lt, n: tr(nm), d: tr(fact), fx, sym: sev > 1 || lt > 0, prev: fresh || !prev ? null : prev.id, next: null, combos: [] };
      if (n.prev) S.nodes[n.prev].next = ic; prev = n; row.push(n);
    }
    return { n: tr(name), t: row };
  });
  S.c = s.combos.split('\n').map((l, id) => { const [p, st, nm] = l.split(';'), need = p.split('+'), [inf, lt] = st.split(',').map(Number), c = { id, need, inf, let: lt, n: tr(nm) }; for (const q of need) S.nodes[q].combos.push(c); return c; });
}
