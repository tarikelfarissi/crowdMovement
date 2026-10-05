import random as rd
from math import sqrt, cos, sin
from cmath import phase
import pygame

type Point = tuple[float, float] | list[float]  # positions are tuples, segment endpoints are lists
type Segment = list[list[float]]  # [[xA, yA], [xB, yB]]
type Polygon = list[Segment]
type Vec = tuple[float, float]  # what the helpers return

Res_X, Res_Y = 1920, 1080  # Resolution de l'écran (à régler pour le plein écran)

# Définition des paramètres :
"""Paramètres sur lesquels il est intéréssant de "jouer" """
nb_pers = 100  # Nombre de personnes
L = 1000  # Longueur Rectangle Espace(cm)
l = int(L / 1920 * 1080)  # Largeur Rectangle Espace(cm)  562 ici
mass = 70  # Masse moyenne(kg)
diametre = 50  # Diamètre moyen d'une personne (cm)

"""Paramètres liées à la simulation (Eviter de toucher sauf reglage)"""
dt = 0.01  # Variation de temps entre 2 calculs(s)
r = diametre / 2  # Rayon moyen d'une personne(cm)
ecart = r / 10  # Ecart entre diametre moyen et rayon max/min(cm)
lim_vit1 = (
    diametre * 5
)  # Vitesse Maximal (en estimant qu'un individi peut aller jusqu'à 2m/s=9km/h)
lim_vit2 = (
    lim_vit1 * 1.3
)  # Vitesse de course maximal avant de tomber (vitesse va diminuer fortement)
lim_cpt = 100
abs_vit = 0.5  # Ratio Réduction Vitesse par choc avec mur (Pour réduire la puissance des chocs)
abs_vit_obst = abs_vit * 1.5
abs_vit_pers = 0.98  # Ratio reduction vitesse choc entre les personnes(reduire puissance choc)
rat_vit1 = 0.7  # Ratio Réduction Vitesse par dt si dépassement vitesse max
rat_vit2 = 0.1  # Ratio reduction vitesse par dt si depassement de vitesse de "chute"
NRV_mur = 0.01  # Enervement créé par le choc avec un mur(influencé de la vitesse)
NRV_pers = 0.006  # Enervement créé par choc avec un personnage (influencé par la vitesse)
dim = 0.01 * nb_pers  # Diminution de l'énervement par dt
Personne_restante = True  # Il reste des personnes ?
force = 8
pas = l / 30  # Le pas pour inside_cercle
list_polyg: list[Polygon] = [
    [
        [[400, 140], [600, 140]],
        [[400, 140], [400, 280]],
        [[600, 140], [600, 280]],
        [[400, 280], [600, 280]],
    ]
]


"""Paramètres liées aux endroits de fuite des individus"""
largeur = l // 2  # largeur sortie
fuite = [
    (L / 2, l + largeur, 1)
]  # Endroits de fuite +débuggage (x,y,puissance d'attraction)  force =1 => fuite,     force=0.01=> debuggage
faa = 1  # Force d'attraction vers sortie

"""Paramètres liées à l'affichage des résultats"""
FPS = int(1 / dt)  # fréquence d'affichage(fps)
maillage = 5  # longueur du carré de maillage (en cm)
tab_choc = [
    [0 for i in range((l + 2 * largeur) // maillage)] for j in range(L // maillage)
]  # compteur de choc par maille
tps_fin: float = 0


class pers:  # Definition de la classe "personne"
    def __init__(self, vit: Vec, pos: Point, cpt: float, ray: float) -> None:
        self.vit = vit  # vitesse
        self.pos = pos  # position
        self.cpt = cpt  # compteur de choc
        self.ray = ray  # rayon
        self.mas = masse(ray)  # masse
        self.exi = False  # sortie de la personne ? (exit)


"""Mini-programmes permettant d'aller plus vite pour le reste de nos travaux"""


def masse(ray: float) -> float:  # Masse d'une personne
    return ((ray / r) ** 2) * mass


def norme_vit(i: pers) -> float:  # Norme de la vitesse d'une personne(euclidienne)
    Vx, Vy = i.vit
    return sqrt(Vx**2 + Vy**2)


def distance(Q: Point, P: Point) -> float:  # Distance d'un point à un autre point
    X, Y = Q
    a, b = P
    return sqrt((X - a) ** 2 + (Y - b) ** 2)


def ps(A: Point, B: Point) -> float:  # produit scalaire (2D)
    xA, yA = A
    xB, yB = B
    return xB * xA + yA * yB


def pv(
    A: tuple[float, float, float], B: tuple[float, float, float]
) -> Vec:  # Produit vectoriel (En entrée 3D et en sortie 2D)
    xA, yA, zA = A
    xB, yB, zB = B
    return (yA * zB - yB * zA, zA * xB - zB * xA)


def som(A: Point, B: Point) -> Vec:  # Somme de points
    xA, yA = A
    xB, yB = B
    return (xA + xB, yA + yB)


def angle(seg: Segment) -> float:  # Angle formée entre l'horizontale et la droite AB
    [[xA, yA], [xB, yB]] = seg
    return phase(complex(xB - xA, yB - yA))


def soustrac(A: Point, B: Point) -> Vec:  # Soustrait B à A
    return som(A, multi(-1, B))


def multi(k: float, A: Point) -> Vec:  # Multiplication scalaire/vecteur
    x, y = A
    return (k * x, k * y)


def longueur(seg: Segment) -> float:
    [[xA, yA], [xB, yB]] = seg
    return distance((xA, yA), (xB, yB))


def projection_scal(
    A: Point, seg: Segment
) -> float:  # Renvoie la distance entre le premier point de seg et le projeté de A sur seg
    teta = angle(seg)
    dir = (cos(teta), sin(teta))
    vect = soustrac(A, seg[0])  # pour travailler sur des vecteursa ayant pr origine seg[0]
    return ps(dir, vect)


def projection_vect(
    A: Point, seg: Segment
) -> Vec:  # Projection du point A sur la droite dirigé par seg
    teta = angle(seg)
    dir = (cos(teta), sin(teta))
    vect = soustrac(A, seg[0])  # pour travailler sur des vecteurs
    return som(seg[0], multi(ps(dir, vect), dir))


def dist(A: Point, seg: Segment) -> float:  # Distance entre A et son projeté orthogonal
    projec = projection_vect(A, seg)
    reste = soustrac(A, projec)
    return sqrt(ps(reste, reste))


def sym(A: Point, seg: Segment) -> Vec:  # Symetrie de A par rapport à seg
    projec = projection_vect(A, seg)
    reste = soustrac(A, projec)
    return som(multi(-1, reste), projec)


def normale_seg(A: Point, seg: Segment) -> list[list[float]]:  # Normale du segment sur le plan
    teta = angle(seg)
    x, y = projection_vect(A, seg)  # Coordonnées point départ de normale du segment
    z, t = pv((0, 0, 1), (cos(teta), sin(teta), 0))  # Direction normale du segment
    return [[x, y], [x + z, y + t]]


def normale_pt(
    seg: Segment,
) -> Vec:  # Comme normale_seg mais renvoie simplement un vecteur au lieu d'un segment(pour pv)
    teta = angle(seg)
    return pv((0, 0, 1), (cos(teta), sin(teta), 0))  # Direction normale du segment


"""Fonctionne avec tout polygone : """


def inside_point(A: Point, polyg: Polygon) -> bool:
    global pas  # Le pas
    x, y = A
    n = len(polyg)
    compteur1 = 0
    compteur2 = 0
    normale = [normale_pt(polyg[i]) for i in range(n)]
    for i in range(n):
        pt0 = (x, -pas)
        pt1 = (x, y)
        if (
            ps(soustrac(pt0, projection_vect(pt0, polyg[i])), normale[i])
            * ps(soustrac(pt1, projection_vect(pt1, polyg[i])), normale[i])
            < 0
        ):  # de signe inverse
            compteur1 += 1
        pt0 = (-pas, y)
        if (
            ps(soustrac(pt0, projection_vect(pt0, polyg[i])), normale[i])
            * ps(soustrac(pt1, projection_vect(pt1, polyg[i])), normale[i])
            < 0
        ):  # de signe inverse
            compteur2 += 1
    return compteur1 % 2 == 1 and compteur2 % 2 == 1


def inside_cercle(cercle: tuple[Point, float], polyg: Polygon) -> bool:
    C, R = cercle  # Le centre et le rayon
    (x, y) = C
    return (
        inside_point((x + R, y), polyg)
        or inside_point((x - R, y), polyg)
        or inside_point((x, y + R), polyg)
        or inside_point((x, y - R), polyg)
        or inside_point((x, y), polyg)
    )


"""Initialisation du tableau de personnes (type pers)(vitesse,position,rayon,compteur de choc)"""


def Plac() -> None:
    global list_pers, nb_pers
    list_pers = []
    temp: list[pers] = []
    n = 0  # Nb particules créées
    cpt = 0  # Compteur d'erreurs
    reini = 0
    while reini <= 5 and n < nb_pers:
        if cpt <= 50:
            rp = r + (2 * rd.random() - 1) * ecart  # Rayon aléatoire dans [r-ecart;r+ecart]
            (xA, yA) = (
                rd.random() * (L - 2 * rp) + r,
                rd.random() * (l - 2 * rp) + rp,
            )  # Placement aléatoire
            A = pers((0, 0), (xA, yA), 0, rp)
            bool = True
            for i in temp:
                (Xi, Yi) = i.pos
                if (Xi - xA) ** 2 + (Yi - yA) ** 2 <= (rp + r) ** 2:
                    bool = False
            for polyg in list_polyg:
                if inside_cercle(((xA, yA), rp), polyg):
                    bool = False
                if bool:
                    for seg in polyg:
                        proj = projection_scal(A.pos, seg)
                        if (
                            dist(A.pos, seg) <= A.ray
                            and proj >= -1.5 * A.ray
                            and proj <= 1.5 * A.ray + longueur(seg)
                        ):
                            bool = False
            if bool:
                A.vit = (
                    (2 * rd.random() - 1) * (lim_vit1**0.5),
                    (2 * rd.random() - 1) * (lim_vit1**0.5),
                )
                temp.append(A)
                n += 1
                cpt = 0
            else:
                cpt += 1
        elif reini < 5:  # Si trop d'erreurs -> on reinitialise le tableau de personnes
            reini += 1
            n = 0
            cpt = 0
            temp = []
        else:
            reini += 1
    if reini >= 5:  # trop de reinitialisations ->Si trop de personnes par rapport à l'espace
        nb_pers = (
            n  # -> on réduit le nb de personnes à la derniere initialisation et on garde le tableau
        )
        print("Nombre de personnes réduit à", n)
    else:
        print("Initialisation effectuée avec succès")
    list_pers = [temp]


def choc(
    A: pers, B: pers
) -> None:  # Changemt de vit de B créé par le choc de 2 personnes si B est dans la Zone interdite créée par A
    (xA, yA) = A.pos
    (xB, yB) = B.pos
    Ra = A.ray
    Rb = B.ray
    if (xB - xA) ** 2 + (yB - yA) ** 2 <= (
        Rb + Ra
    ) ** 2:  # Si les zones de confort de A et B se touche(ici disque de 50 cm environ)
        (VxA, VyA) = A.vit
        (VxB, VyB) = B.vit
        mA = A.mas
        mB = B.mas
        arg = phase(
            complex(xB - xA, yB - yA)
        )  # Calcul de l'angle entre l'axe des x et le vecteur AB
        B.vit = (
            VxB * abs_vit_pers + (VxA + A.cpt + 60 + B.cpt) * cos(arg) * force * dt * (mA / mB),
            VyB * abs_vit_pers + (VyA + A.cpt + 60 + B.cpt) * sin(arg) * force * dt * (mA / mB),
        )  # L'angle permet ici de modéliser les forces correctement(sens + norme)
        B.cpt = B.cpt + NRV_pers * (100 + norme_vit(B))
        tab_choc[int((xA + xB) / 2 / maillage)][int((yA + yB) / 2 / maillage)] += (
            1  # incrémente de 1 le compteur de choc lié à la maille ou se situe le choc
        )


def ZoneDel(A: pers) -> None:  # Repoussement des personnes par les murs
    (x, y) = A.pos
    (Vx, Vy) = A.vit
    Ra = A.ray
    if x < Ra:
        Vx = abs(Vx) * abs_vit
        A.cpt = A.cpt + NRV_mur * norme_vit(A)
        x = Ra
    elif x > L - Ra:
        Vx = -abs(Vx) * abs_vit
        A.cpt = A.cpt + NRV_mur * norme_vit(A)
        x = L - Ra
    elif y < Ra:
        Vy = abs(Vy) * abs_vit
        A.cpt = A.cpt + NRV_mur * norme_vit(A)
        y = Ra
    elif (
        y > l - Ra
        and (x > L / 2 + (largeur - Ra) / 2 or x < L / 2 - (largeur - Ra) / 2)
        and not (y > l - Ra + Ra / 5)
    ):
        Vy = -abs(Vy) * abs_vit
        A.cpt = A.cpt + NRV_mur * norme_vit(A)
        y = l - Ra
    A.vit = (Vx, Vy)
    A.pos = (x, y)


def intersection(A: pers, seg: Segment) -> bool:  # La personne va t-elle vers l'obstacle ?
    tps = dt
    bool = False
    norm = normale_pt(seg)
    liste = [ps(soustrac(A.pos, projection_vect(A.pos, seg)), norm)]
    while tps < 100 * dt:
        point = som(A.pos, multi(tps, A.vit))
        liste.append(ps(soustrac(point, projection_vect(point, seg)), norm))
        tps += 10 * dt
        if (liste[-1] * liste[-2] < 0) or (
            len(liste) > 2 and liste[-1] * liste[-3] < 0 and liste[-2] == 0
        ):
            bool = True
    return bool


def ObsDel(A: pers) -> None:  # Repoussement des personnes par les obstacles
    global list_polyg
    xA, yA = A.pos
    for polyg in list_polyg:
        for seg in polyg:
            teta = angle(seg)
            dir: Segment = [[0, 0], [cos(teta), sin(teta)]]
            proj = projection_scal(A.pos, seg)
            proj_vect = projection_vect(A.pos, seg)
            norm = normale_pt(seg)
            if (
                dist(A.pos, seg) <= A.ray
                and proj >= -A.ray / 1.3
                and proj <= A.ray / 1.3 + longueur(seg)
                and intersection(A, seg)
            ):
                (Vx, Vy) = sym(A.vit, dir)
                A.vit = (Vx, Vy)
                pt = som(proj_vect, multi(A.ray, norm))


Zone_G: list[Polygon] = [
    [
        [[400 - diametre, 140 - 2 * diametre], [400 - diametre, 140]],
        [[500, 140 - 2 * diametre], [500, 140]],
        [[400 - diametre, 140 - 2 * diametre], [500, 140 - 2 * diametre]],
        [[400, 140], [500, 140]],
    ]
]  # les personnes seront déviées à gauche pr eviter obstacle
Zone_D: list[Polygon] = [
    [
        [[500, 140 - 2 * diametre], [500, 140]],
        [[600 + diametre, 140 - 2 * diametre], [600 + diametre, 140]],
        [[500, 140 - 2 * diametre], [600 + diametre, 140 - 2 * diametre]],
        [[500, 140], [600 + diametre, 140]],
    ]
]  # idem vers la droite
acc = faa


def evitement_obs(A: pers) -> None:
    global Zone_G, Zone_D, acc
    xA, yA = A.pos
    Vx, Vy = A.vit
    for zone in Zone_G:
        if inside_point(A.pos, zone):
            A.vit = (Vx - acc, Vy)
    for zone in Zone_D:
        if inside_point(A.pos, zone):
            A.vit = (Vx + acc, Vy)


def depl(t: int) -> None:  # Deplacement des personnes pendant un temps dt
    Liste = []
    global Personne_restante
    Personne_restante = False
    for i in list_pers[t]:
        (X, Y) = i.pos
        ray = i.ray
        if not (
            X <= 0 or X >= L or Y <= 0 or Y >= l + 2 * diametre
        ):  # Est ce que A est dans la zone d'evolution ?
            (Vx, Vy) = i.vit
            cpt = i.cpt
            if cpt > lim_cpt:
                cpt = lim_cpt
            if cpt >= dim:
                cpt -= dim
            Liste.append(pers(i.vit, (X + Vx * dt, Y + Vy * dt), cpt, ray))
            Personne_restante = True  # Une personne reste dans l'enceinte !
        else:
            Liste.append(pers((0, 0), (X, Y), 0, ray))
            Liste[-1].exi = True  # La personne est sorti de la zone d'évolution
    list_pers.append(Liste)


def red_vit(t: int) -> None:  # Limitation Vitesse
    for i in list_pers[t]:
        (Vx, Vy) = i.vit
        cpt = i.cpt
        norme = norme_vit(i)
        if (norme) > lim_vit1:
            if norme > lim_vit2:
                i.vit = (Vx * 0.1, Vy * 0.1)
            i.vit = (Vx * rat_vit1, Vy * rat_vit1)


def attrac(t: int) -> None:  # Attraction vers sortie
    global fuite
    for Xb, Yb, power in fuite:
        for A in list_pers[t]:
            (Xa, Ya) = A.pos
            (Vxa, Vya) = A.vit
            dist = distance((Xa, Ya), (Xb, Yb)) + 1  # +1 pour éviter que ca diverge en 0
            A.vit = ((Xb - Xa) / dist * faa * power + Vxa, (Yb - Ya) / dist * faa * power + Vya)


# Affichage des Résultats par graphique
def cal_list(t: int) -> None:  # Liste des positions,des couleurs et des rayons au temps t
    global list_x
    global list_y
    global list_col
    global list_ray
    list_x, list_y, list_col, list_ray = [], [], [], []
    n = len(list_pers[t])
    for i in range(n):
        list_x.append(list_pers[t][i].pos[0])
        list_y.append(list_pers[t][i].pos[1])
        list_ray.append(list_pers[t][i].ray)
        list_col.append((list_pers[t][i].cpt * 255) // lim_cpt)


def game_loop() -> None:  # Programme à lancer pour la simulation
    pygame.init()
    fenetre = pygame.display.set_mode((Res_X, Res_Y))
    pygame.display.set_caption("Simulation")
    clock = pygame.time.Clock()
    global tps_fin, list_polyg
    t = 0
    white = (255, 255, 255)
    black = (0, 0, 0)
    bleu = (0, 0, 200)
    Plac()
    cal_list(t)
    while Personne_restante:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
        # DESSIN
        fenetre.fill(white)
        pygame.draw.line(
            fenetre, black, (Res_X // 8, Res_Y // 8), (Res_X // 8, Res_Y - Res_Y // 8), 3
        )
        pygame.draw.line(
            fenetre, black, (Res_X // 8, Res_Y // 8), (Res_X - Res_X // 8, Res_Y // 8), 3
        )
        pygame.draw.line(
            fenetre,
            black,
            (Res_X - Res_X // 8, Res_Y // 8),
            (Res_X - Res_X // 8, Res_Y - Res_Y // 8),
            3,
        )
        pygame.draw.line(
            fenetre,
            black,
            (Res_X // 8, Res_Y - Res_Y // 8),
            (Res_X // 2 - (largeur * Res_Y * 6 / 8 / l) / 2, Res_Y - Res_Y // 8),
            3,
        )
        pygame.draw.line(
            fenetre,
            bleu,
            (Res_X // 2 + (largeur * Res_X * 6 / 8 / L) // 2, Res_Y - Res_Y // 8),
            (Res_X - Res_X // 8, Res_Y - Res_Y // 8),
            3,
        )
        for polyg in list_polyg:
            for seg in polyg:
                [[xA, yA], [xB, yB]] = seg
                pygame.draw.line(
                    fenetre,
                    bleu,
                    (
                        (int(xA * Res_X * 6 / 8 / L + Res_X / 8)),
                        int(yA * (Res_Y * 6 / 8) / l + Res_Y / 8),
                    ),
                    (
                        (int(xB * Res_X * 6 / 8 / L + Res_X / 8)),
                        int(yB * (Res_Y * 6 / 8) / l + Res_Y / 8),
                    ),
                    5,
                )
        for i in range(len(list_pers[t])):
            if not list_pers[t][i].exi:
                pygame.draw.circle(
                    fenetre,
                    (list_col[i] // 2, list_col[i], list_col[i] // 5),
                    (
                        (int(list_x[i] * Res_X * 6 / 8 / L + Res_X / 8)),
                        int(list_y[i] * (Res_Y * 6 / 8) / l + Res_Y / 8),
                    ),
                    int(list_ray[i]) * (Res_X) / (L) * 6 / 8,
                )  # Modelisation les personnes sous forme de disque
        attrac(t)
        red_vit(t)
        for j in list_pers[t]:
            if not j.exi:
                for i in list_pers[t]:
                    if j != i and not i.exi:
                        choc(j, i)
                ZoneDel(j)
                ObsDel(j)
                evitement_obs(j)
        depl(t)
        t += 1
        cal_list(t)
        pygame.display.update()
        clock.tick(FPS)
    tps_fin = t * dt  # Temps pour évacuer la salle
    pygame.quit()


if __name__ == "__main__":
    game_loop()
