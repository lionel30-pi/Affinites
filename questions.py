CATS = {"amour": "Amour", "couple": "Vie de couple", "reflexion": "Réflexion",
        "vie": "Style de vie", "amitie": "Amitié"}

def q(id, cat, kind, text, opts, modes="ca"):
    # kind "scale": options ordonnées (points partiels) ; "pick": même choix = point
    return dict(id=id, cat=cat, kind=kind, text=text, options=opts, modes=modes)

Q = [
 # Amour (couple)
 q("l1","amour","pick","Quelle déclaration d'amour te touche le plus ?",["Des mots écrits à la main","Un geste inattendu","Du temps rien qu'à nous","Un cadeau qui a du sens"],"c"),
 q("l2","amour","pick","Ton langage de l'amour principal ?",["Les mots doux","Les moments à deux","Les cadeaux","Les services rendus","Le contact physique"],"c"),
 q("l3","amour","scale","À quelle fréquence aimes-tu entendre « je t'aime » ?",["Tous les jours","Souvent","De temps en temps","Rarement, mais avec poids"],"c"),
 q("l4","amour","scale","La jalousie dans un couple, c'est…",["Une preuve d'amour","Un peu normal","À éviter","Un poison"],"c"),
 # Vie de couple
 q("c1","couple","scale","Le temps libre d'un couple, il se passe…",["Toujours ensemble","Surtout ensemble","Moitié-moitié","Surtout chacun de son côté"],"c"),
 q("c2","couple","pick","Après une dispute, tu préfères…",["En parler tout de suite","Me calmer puis en parler","Écrire un message","Laisser passer du temps"],"c"),
 q("c3","couple","scale","L'argent dans le couple",["Tout en commun","Un compte commun et un perso","Chacun le sien, dépenses partagées","Chacun indépendant"],"c"),
 q("c4","couple","scale","Vivre ensemble, c'est pour…",["Dès que possible","Après environ un an","Après le mariage","Pas forcément un jour"],"c"),
 q("c5","couple","scale","Les enfants",["Oui, vite","Oui, plus tard","Je ne sais pas encore","Non"],"c"),
 q("c6","couple","pick","Soirée idéale à deux",["Film à la maison","Restaurant","Sortie avec des amis","Balade improvisée"],"c"),
 q("c7","couple","scale","Le couple sur les réseaux sociaux",["On montre tout","On montre un peu","Très discret","Vie privée totale"],"c"),
 q("c8","couple","scale","Le téléphone de l'autre",["Libre accès","Confiance, mais intimité","Jamais touche"],"c"),
 # Réflexion (tous)
 q("r1","reflexion","pick","Ce qui compte le plus pour réussir sa vie",["L'amour","La famille","La réussite pro","La liberté","La foi"]),
 q("r2","reflexion","scale","On peut changer profondément la personne qu'on aime",["Tout à fait","Plutôt oui","Plutôt non","Jamais"]),
 q("r3","reflexion","pick","Face à un problème, tu…",["Planifies","Agis tout de suite","En parles à quelqu'un","Attends que ça passe"]),
 q("r4","reflexion","scale","Pardonner une trahison",["Jamais","Peut-être, avec du temps","Oui, si le repentir est sincère","Oui, toujours"]),
 q("r5","reflexion","pick","Dans 10 ans, tu te vois…",["Près de ma famille, au pays","À l'étranger","À la tête de mon entreprise","Peu importe, avec ceux que j'aime"]),
 # Style de vie (tous)
 q("v1","vie","scale","Ton rythme",["Lève-tôt","Ça dépend des jours","Couche-tard"]),
 q("v2","vie","pick","Un week-end parfait",["Nature et calme","Fête et musique","Grasse matinée et séries","Découvrir un nouvel endroit"]),
 q("v3","vie","scale","Ta ponctualité",["Toujours en avance","À l'heure","Souvent un peu en retard","Jamais à l'heure"]),
 q("v4","vie","scale","Ton rapport à l'ordre",["Maniaque","Rangé","Un peu bazar","Chaos créatif"]),
 q("v5","vie","pick","La cuisine",["J'adore cuisiner","Chacun son tour","Je préfère manger","Livraison ou restaurant"]),
 # Amitié
 q("a1","amitie","scale","Tu aimes voir tes amis…",["Tous les jours","Chaque semaine","Chaque mois","Quelques fois par an"],"a"),
 q("a2","amitie","pick","Un ami va mal, tu…",["Fonces l'aider","L'écoutes longuement","Donnes des conseils directs","Lui laisses de l'espace"],"a"),
 q("a3","amitie","scale","La franchise entre amis",["Toute la vérité, même dure","La vérité avec tact","Parfois ménager l'autre","Ne jamais blesser"],"a"),
 q("a4","amitie","scale","Garder un secret",["Je suis une tombe","Sauf en cas de danger","Je risque de lâcher une info","Je ne sais pas me taire"],"a"),
 q("a5","amitie","pick","Sortie idéale entre amis",["Soirée","Restaurant","Sport ou jeux","Discussion tranquille à la maison"],"a"),
 q("a6","amitie","scale","Prêter de l'argent à un ami",["Sans hésiter","Selon le montant","Rarement","Jamais"],"a"),
 q("a7","amitie","scale","Un ami oublie ton anniversaire",["Pas grave","Un peu triste","Je lui en veux","Ça change notre amitié"],"a"),
 q("a8","amitie","scale","Les amis de tes amis",["Plus on est de fous, mieux c'est","Bienvenus avec modération","Petit cercle","Entre nous seulement"],"a"),
 q("a9","amitie","pick","Ce que tu apprécies le plus chez un ami",["La loyauté","L'humour","L'écoute","L'ambition","L'honnêteté"],"a"),
 q("a10","amitie","scale","Après une fâcherie, tu fais le premier pas…",["Toujours","Souvent","Rarement","Jamais"],"a"),
]

PLAN = {"couple": {"amour":3,"couple":4,"reflexion":3,"vie":2},
        "amis": {"amitie":6,"reflexion":3,"vie":3}}

def pick(mode, rng):
    out = []
    for cat, n in PLAN[mode].items():
        pool = [x for x in Q if x["cat"] == cat and mode[0] in x["modes"]]
        out += rng.sample(pool, n)
    rng.shuffle(out)
    return out
