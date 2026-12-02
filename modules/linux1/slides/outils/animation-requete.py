"""Génère l'animation « une requête de bout en bout » de 02-rappels-reseau.md.

Chaque étape est une diapo avec le même schéma ; seules les flèches actives et le détail du paquet changent.
Le résultat est écrit entre <!-- debut-animation --> et <!-- fin-animation --> dans le deck : modifier ce
script puis le relancer, plutôt que d'éditer les SVG à la main.

    python modules/linux1/slides/outils/animation-requete.py

Adresses réelles relevées le 30/11/2026 : www.esiea.fr = 149.62.158.57, certificat *.esiea.fr (Sectigo),
DNS délégué à Cloudflare. Adresses internes de l'école : FICTIVES (10.60.x, 10.61.x, 203.0.113.10).
"""

from pathlib import Path

DECK = Path(__file__).resolve().parent.parent / '02-rappels-reseau.md'

NUIT, MOYEN, PALE, AMBRE, AMBRE_F, AMBRE_P, GRIS, ECRU, FILET = (
    '#0c3542', '#3d5f68', '#e7eef0', '#f2a93b', '#b0700e', '#fdf1dd', '#5f6f75', '#f3f5f2', '#d6dfe1')
TITRE = "font-family:Jost,sans-serif;font-weight:600"
TEXTE = "font-family:InterVar,sans-serif"
CODE = "font-family:'JetBrains Mono',monospace"

# Boîtes : x, y, largeur, hauteur, titre, sous-titre, style
Y = 178
NOEUDS = {
    'poste':  (0,   Y, 170, 64, 'Portable', '10.60.14.27', 'blanc'),
    'ap':     (222, Y, 130, 64, 'Wi-Fi', "point d'accès", 'blanc'),
    'rtr':    (404, Y, 200, 64, 'Routeur pare-feu', 'NAT · 10.60.0.1', 'nuit'),
    'inet':   (656, Y, 160, 64, 'Internet', '', 'nuage'),
    'web':    (868, Y, 252, 64, 'www.esiea.fr', '149.62.158.57', 'blanc'),
    'dhcp':   (200, 40, 174, 60, 'Serveur DHCP', "de l'école", 'pale'),
    'dns':    (404, 40, 200, 60, 'Résolveur DNS', '10.61.0.53', 'pale'),
    'dnsnet': (656, 40, 464, 60, 'Serveurs DNS', 'racine · .fr · esiea.fr (Cloudflare)', 'pale'),
}
LIENS = [('poste', 'ap'), ('ap', 'rtr'), ('rtr', 'inet'), ('inet', 'web'),
         ('ap', 'dhcp'), ('rtr', 'dns'), ('inet', 'dnsnet')]


def port(a: str, b: str) -> tuple[int, int]:
    """Point de sortie de la boîte a en direction de b (bord droit/gauche, ou haut/bas)."""
    xa, ya, la, ha, *_ = NOEUDS[a]
    xb, yb, lb, hb, *_ = NOEUDS[b]
    if ya == yb:
        return (xa + la, ya + ha // 2) if xb > xa else (xa, ya + ha // 2)
    cx = (max(xa, xb) + min(xa + la, xb + lb)) // 2      # verticale commune aux deux boîtes
    return (cx, ya) if yb < ya else (cx, ya + ha)


def chemin(*noeuds: str) -> list[tuple[int, int]]:
    pts = []
    for a, b in zip(noeuds, noeuds[1:]):
        pts += [port(a, b), port(b, a)]
    return pts


def decaler(pts, d):
    """Décale un chemin perpendiculairement à chaque segment (réponse dessinée à côté de la requête)."""
    res = []
    for i, (x, y) in enumerate(pts):
        j = i + 1 if i + 1 < len(pts) else i - 1
        horizontal = abs(pts[j][1] - y) < abs(pts[j][0] - x)
        res.append((x, y + d) if horizontal else (x + d, y))
    return res


def fleche(pts, couleur, etiquette, pos_etiquette):
    s = f'<polyline points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="none" stroke="{couleur}" stroke-width="5" stroke-linejoin="round"/>'
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    if abs(x2 - x1) >= abs(y2 - y1):
        sens = 1 if x2 > x1 else -1
        tete = f'{x2},{y2} {x2 - 16 * sens},{y2 - 9} {x2 - 16 * sens},{y2 + 9}'
    else:
        sens = 1 if y2 > y1 else -1
        tete = f'{x2},{y2} {x2 - 9},{y2 - 16 * sens} {x2 + 9},{y2 - 16 * sens}'
    s += f'<polygon points="{tete}" fill="{couleur}"/>'
    if etiquette:
        x, y, ancre = pos_etiquette
        s += (f'<text x="{x}" y="{y}" text-anchor="{ancre}" style="{TEXTE};font-size:16px;font-weight:600" '
              f'fill="{couleur}">{etiquette}</text>')
    return s


def boite(nom, actifs):
    x, y, l, h, titre, sous, style = NOEUDS[nom]
    contour = AMBRE if nom in actifs else (NUIT if style != 'nuage' else GRIS)
    epaisseur = 4 if nom in actifs else 1.5
    if style == 'nuit':
        fond, c_titre, c_sous = NUIT, AMBRE, ECRU
    elif style == 'pale':
        fond, c_titre, c_sous = PALE, NUIT, GRIS
    else:
        fond, c_titre, c_sous = '#fff', NUIT if style != 'nuage' else GRIS, GRIS
    rx = ' rx="30"' if style == 'nuage' else ''
    tiret = ' stroke-dasharray="6 5"' if style == 'nuage' else ''
    s = f'<rect x="{x}" y="{y}" width="{l}" height="{h}"{rx} fill="{fond}" stroke="{contour}" stroke-width="{epaisseur}"{tiret}/>'
    ty = y + (h // 2 + 7 if not sous else 26)
    s += f'<text x="{x + l // 2}" y="{ty}" text-anchor="middle" style="{TITRE};font-size:20px" fill="{c_titre}">{titre}</text>'
    if sous:
        s += f'<text x="{x + l // 2}" y="{y + 48}" text-anchor="middle" style="{CODE};font-size:14px" fill="{c_sous}">{sous}</text>'
    return s


COULEURS_PILULE = {
    'Ethernet': (NUIT, ECRU), 'ARP': (NUIT, ECRU), 'IP': (MOYEN, ECRU),
    'UDP': (PALE, NUIT), 'TCP': (PALE, NUIT), 'TLS': (AMBRE_P, NUIT),
}


def pilules(liste):
    """Détail du paquet : une pilule par couche (nom, ligne 1, ligne 2)."""
    s, x, largeur_totale, y = '', 0, 1120, 296
    poids = [max(len(l1), len(l2), 10) for _, l1, l2 in liste]
    for (nom, l1, l2), p in zip(liste, poids):
        l = round(largeur_totale * p / sum(poids)) - 8
        fond, texte = COULEURS_PILULE.get(nom, (AMBRE, NUIT))
        s += f'<rect x="{x}" y="{y}" width="{l}" height="84" fill="{fond}"/>'
        s += f'<text x="{x + 12}" y="{y + 24}" style="{TITRE};font-size:17px" fill="{AMBRE if fond in (NUIT, MOYEN) else NUIT}">{nom}</text>'
        s += f'<text x="{x + 12}" y="{y + 50}" style="{CODE};font-size:14px" fill="{texte}">{l1}</text>'
        s += f'<text x="{x + 12}" y="{y + 72}" style="{CODE};font-size:14px" fill="{texte}">{l2}</text>'
        x += l + 8
    return s


def svg(fleches, actifs, liste, legende):
    s = [f'<svg viewBox="0 0 1120 440" width="1120" height="440" xmlns="http://www.w3.org/2000/svg">']
    s.append(f'<rect x="-6" y="24" width="618" height="232" fill="none" stroke="{FILET}" stroke-width="2" stroke-dasharray="4 4"/>')
    s.append(f'<text x="4" y="16" style="{TEXTE};font-size:14px" fill="{GRIS}">Réseau de l\'école (adresses internes fictives)</text>')
    for a, b in LIENS:
        (x1, y1), (x2, y2) = port(a, b), port(b, a)
        s.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{FILET}" stroke-width="3"/>')
    for nom in NOEUDS:
        s.append(boite(nom, actifs))
    s += fleches
    if liste:
        s.append(pilules(liste))
    s.append(f'<text x="560" y="420" text-anchor="middle" style="{TEXTE};font-size:19px" fill="{NUIT}">{legende}</text>')
    s.append('</svg>')
    return '\n'.join(s)


def sauts(noeuds, couleur, decalage):
    """Une flèche par saut, tracée seulement entre les boîtes (jamais par-dessus leur texte)."""
    return [fleche(decaler([port(a, b), port(b, a)], decalage), couleur, '', None) for a, b in zip(noeuds, noeuds[1:])]


def etiquette(texte, pos, couleur):
    x, y, ancre = pos
    return (f'<text x="{x}" y="{y}" text-anchor="{ancre}" style="{TEXTE};font-size:16px;font-weight:600" '
            f'fill="{couleur}">{texte}</text>')


def aller_retour(noeuds, aller, retour, pos_aller, pos_retour):
    f = sauts(noeuds, AMBRE_F, -8) + [etiquette(aller, pos_aller, AMBRE_F)]
    if retour:
        f += sauts(list(reversed(noeuds)), NUIT, 8) + [etiquette(retour, pos_retour, NUIT)]
    return f


MAC_POSTE, MAC_GW = '3c:22:fb:7a:10:4e', '00:1a:8c:02:00:01'
ETAPES = [
    # (titre, flèches, boîtes actives, pilules, légende, notes)
    ('dhcp',
     aller_retour(['poste', 'ap', 'dhcp'], 'DISCOVER, REQUEST', 'OFFER, ACK', (300, 140, 'start'), (100, 270, 'middle')),
     {'poste', 'dhcp'},
     [('Ethernet', f'{MAC_POSTE} →', 'ff:ff:ff:ff:ff:ff (tous)'), ('IP', '0.0.0.0 →', '255.255.255.255'),
      ('UDP', '68 → 67', ''), ('DHCP', 'reçoit : 10.60.14.27/16,', 'passerelle 10.60.0.1, DNS 10.61.0.53')],
     "Sans adresse, le portable crie sur le réseau local, et repart avec IP, passerelle et DNS.",
     "Diffusion (broadcast) : tout le réseau local entend, seul le serveur DHCP répond. Sur un Wi-Fi d'école, le point d'accès relaie souvent vers un serveur DHCP central (relais DHCP)."),
    ('arp',
     aller_retour(['poste', 'ap', 'rtr'], 'Qui a 10.60.0.1 ?', "C'est moi : 00:1a:8c:…", (290, 166, 'middle'), (290, 270, 'middle')),
     {'poste', 'rtr'},
     [('Ethernet', f'{MAC_POSTE} →', 'ff:ff:ff:ff:ff:ff (tous)'), ('ARP', 'who-has 10.60.0.1', 'tell 10.60.14.27')],
     "Pour sortir du réseau local, il faut d'abord l'adresse MAC de la passerelle.",
     "Le résolveur DNS (10.61.0.53) n'est pas sur le même réseau que le portable (10.60.0.0/16) : il faut passer par la passerelle, donc connaître sa MAC. Résultat gardé en cache : ip neigh."),
    ('dns',
     aller_retour(['poste', 'ap', 'rtr', 'dns'], 'A? www.esiea.fr', '149.62.158.57', (520, 140, 'start'), (100, 270, 'middle')),
     {'poste', 'dns'},
     [('Ethernet', f'→ {MAC_GW}', '(la passerelle)'), ('IP', '10.60.14.27 →', '10.61.0.53 (le résolveur)'),
      ('UDP', '41873 → 53', ''), ('DNS', 'question : A? www.esiea.fr', '')],
     "MAC de destination : la passerelle. IP de destination : le résolveur. Pas la même machine !",
     "Point clé de tout le chapitre : l'enveloppe Ethernet vise le prochain saut, l'enveloppe IP vise la destination finale. Le port source (41873) est tiré au hasard par le système."),
    ('recursion',
     aller_retour(['dns', 'rtr', 'inet', 'dnsnet'], 'racine ? .fr ? esiea.fr ?', 'A 149.62.158.57', (760, 128, 'start'), (760, 30, 'start')),
     {'dns', 'dnsnet'},
     [('Racine « . »', '« demandez aux', 'serveurs de .fr »'), ('.fr (AFNIC)', '« demandez à', 'ns.cloudflare.com »'),
      ('esiea.fr', 'www.esiea.fr', 'A 149.62.158.57')],
     "Le résolveur fait le tour à la place du portable, puis garde la réponse en cache (TTL).",
     "Les serveurs interrogés ne répondent que « demandez plutôt à… » (itératif) ; le résolveur enchaîne (récursif). Le cache évite de refaire le tour : la plupart des requêtes s'arrêtent au résolveur. À montrer : dig +trace www.esiea.fr."),
    ('tcp',
     aller_retour(['poste', 'ap', 'rtr', 'inet', 'web'], 'SYN', 'SYN-ACK', (742, 166, 'middle'), (742, 270, 'middle')),
     {'poste', 'rtr', 'web'},
     [('IP avant le NAT', '10.60.14.27:50412 →', '149.62.158.57:443'), ('IP après le NAT', '203.0.113.10:61001 →', '149.62.158.57:443'),
      ('TCP', 'SYN, SYN-ACK, ACK', 'connexion établie')],
     "Le routeur remplace l'adresse privée par l'adresse publique de l'école (NAT), et note la correspondance.",
     "Les adresses 10.x ne sont pas routées sur Internet : sans NAT, le serveur ne saurait pas répondre. 203.0.113.10 est une adresse de documentation, l'adresse publique réelle de l'école est différente. Au TP2, gw fait exactement ce NAT avec nftables (masquerade)."),
    ('tls',
     aller_retour(['poste', 'ap', 'rtr', 'inet', 'web'], 'ClientHello (SNI)', 'certificat *.esiea.fr', (742, 166, 'middle'), (742, 270, 'middle')),
     {'poste', 'web'},
     [('TCP', '50412 → 443', ''), ('TLS 1.3 · client', 'ClientHello : versions,', 'SNI www.esiea.fr en clair'),
      ('TLS 1.3 · serveur', 'certificat *.esiea.fr', 'signé par Sectigo')],
     "Le navigateur vérifie le certificat : bon nom, encore valable, signé par une autorité reconnue.",
     "Relevé le 30/11/2026 : TLS 1.3, certificat générique *.esiea.fr émis par Sectigo, valable jusqu'au 21/01/2027. Le SNI (le nom demandé) reste lisible par le réseau ; en TLS 1.3 le certificat, lui, est chiffré. Les deux côtés dérivent ensuite des clés de session."),
    ('http',
     aller_retour(['poste', 'ap', 'rtr', 'inet', 'web'], 'GET / (chiffré)', '200 OK + HTML', (742, 166, 'middle'), (742, 270, 'middle')),
     {'poste', 'web'},
     [('TCP', '50412 → 443', ''), ('TLS', 'tunnel chiffré', '(clés de session)'),
      ('HTTP', 'GET / · Host: www.esiea.fr', '← 200 OK, text/html (Apache)')],
     "Puis des dizaines d'autres requêtes : styles, images, polices… parfois vers d'autres domaines.",
     "Chaque autre domaine (polices, statistiques, vidéos) relance DNS, TCP et TLS. Les outils de développement du navigateur (F12, onglet Réseau) les montrent toutes : à faire montrer par un étudiant. L'en-tête Host permet à un même serveur d'héberger plusieurs sites."),
    ('retour',
     sauts(['web', 'inet', 'rtr', 'ap', 'poste'], NUIT, 8) + [etiquette('réponse', (742, 270, 'middle'), NUIT)],
     {'rtr', 'poste'},
     [('IP à l\'arrivée', '149.62.158.57:443 →', '203.0.113.10:61001'), ('Table NAT (conntrack)', '203.0.113.10:61001', '= 10.60.14.27:50412'),
      ('IP livrée', '149.62.158.57:443 →', '10.60.14.27:50412'), ('Ethernet', f'→ {MAC_POSTE}', '(le portable)')],
     "Grâce à sa table de suivi de connexions, le routeur sait à qui rendre la réponse.",
     "C'est aussi ce suivi de connexions qui permet à un pare-feu de n'autoriser que les réponses aux connexions sortantes (ct state established,related accept). Sous Linux : conntrack -L (paquet conntrack). Transition vers la diapo suivante : au TP2, ce routeur, c'est vous."),
]


def generer() -> str:
    morceaux = ['<!-- _class: chapitre -->\n\n### 04\n\n# Une requête de bout en bout\n\n<!--\n⏱ 1:05 → 1:20\n'
                'Animation générée par outils/animation-requete.py : modifier le script, pas les SVG.\n-->']
    morceaux.append('## ./requete.sh 0/8\n\n' + svg([], set(), [], "Un étudiant ouvre son portable à l'école et tape https://www.esiea.fr. Que se passe-t-il ?")
                    + '\n\n<!--\nFaire deviner l\'ordre des étapes avant de dérouler. Les adresses du site sont réelles (relevé du 30/11/2026), '
                    'celles du réseau de l\'école sont inventées : demander aux étudiants de relever les vraies sur leur poste (ip -br address, ip route).\n-->')
    for n, (titre, fleches, actifs, liste, legende, notes) in enumerate(ETAPES, 1):
        morceaux.append(f'## ./requete.sh {n}/8 {titre}\n\n' + svg(fleches, actifs, liste, legende) + f'\n\n<!--\n{notes}\n-->')
    morceaux.append('''## cat recapitulatif.txt

| Étape | Couche | Protocole | Pour l'observer sous Linux |
|---|---|---|---|
| 1 | 7 (sur UDP) | DHCP | `networkctl status`, `journalctl -u systemd-networkd` |
| 2 | 2 ↔ 3 | ARP | `ip neigh` |
| 3-4 | 7 (sur UDP) | DNS | `dig +trace`, `resolvectl query` |
| 5 | 3 et 4 | IP, TCP, NAT | `ss -tn`, `tcpdump`, `conntrack -L` |
| 6 | 5-6 | TLS | `curl -v`, `openssl s_client` |
| 7 | 7 | HTTP | `curl -I`, outils du navigateur (F12) |

<!--
Huit étapes, une demi-seconde en tout. Chaque ligne est un endroit où ça peut casser, donc une commande à connaître.
-->''')
    morceaux.append('''<!-- _class: sombre -->

<div class="punch">

Au TP2, le routeur, le NAT et le pare-feu de cette animation,
**c'est vous qui les construisez.**

</div>''')
    return '\n\n---\n\n'.join(morceaux)


def main() -> None:
    texte = DECK.read_text(encoding='utf-8')
    debut, fin = '<!-- debut-animation -->', '<!-- fin-animation -->'
    avant, reste = texte.split(debut, 1)
    _, apres = reste.split(fin, 1)
    DECK.write_text(f'{avant}{debut}\n\n{generer()}\n\n{fin}{apres}', encoding='utf-8')
    print(f'Animation écrite dans {DECK.name} ({len(ETAPES)} étapes).')


if __name__ == '__main__':
    main()
