import random as rd
from math import sqrt, cos, sin
from cmath import phase
import pygame

type Point = tuple[float, float] | list[float]  # positions are tuples, segment endpoints are lists
type Segment = list[list[float]]  # [[xA, yA], [xB, yB]]
type Polygon = list[Segment]
type Vec = tuple[float, float]  # what the helpers return

screen_width, screen_height = 1920, 1080  # Resolution de l'écran (à régler pour le plein écran)

# Définition des paramètres :
"""Paramètres sur lesquels il est intéréssant de "jouer" """
people_count = 100  # Nombre de personnes
room_width = 1000  # Longueur Rectangle Espace(cm)
room_height = int(room_width / 1920 * 1080)  # Largeur Rectangle Espace(cm)  562 ici
mean_mass = 70  # Masse moyenne(kg)
mean_diameter = 50  # Diamètre moyen d'une personne (cm)

"""Paramètres liées à la simulation (Eviter de toucher sauf reglage)"""
dt = 0.01  # Variation de temps entre 2 calculs(s)
mean_radius = mean_diameter / 2  # Rayon moyen d'une personne(cm)
radius_spread = mean_radius / 10  # Ecart entre diametre moyen et rayon max/min(cm)
max_speed = (
    mean_diameter * 5
)  # Vitesse Maximal (en estimant qu'un individi peut aller jusqu'à 2m/s=9km/h)
fall_speed = (
    max_speed * 1.3
)  # Vitesse de course maximal avant de tomber (vitesse va diminuer fortement)
max_stress = 100
wall_damping = (
    0.5  # Ratio Réduction Vitesse par choc avec mur (Pour réduire la puissance des chocs)
)
obstacle_damping = wall_damping * 1.5
people_damping = 0.98  # Ratio reduction vitesse choc entre les personnes(reduire puissance choc)
overspeed_factor = 0.7  # Ratio Réduction Vitesse par dt si dépassement vitesse max
fall_factor = 0.1  # Ratio reduction vitesse par dt si depassement de vitesse de "chute"
wall_stress = 0.01  # Enervement créé par le choc avec un mur(influencé de la vitesse)
people_stress = 0.006  # Enervement créé par choc avec un personnage (influencé par la vitesse)
stress_decay = 0.01 * people_count  # Diminution de l'énervement par dt
push_force = 8
ray_offset = room_height / 30  # Le pas pour inside_cercle
obstacles: list[Polygon] = [
    [
        [[400, 140], [600, 140]],
        [[400, 140], [400, 280]],
        [[600, 140], [600, 280]],
        [[400, 280], [600, 280]],
    ]
]


"""Paramètres liées aux endroits de fuite des individus"""
exit_width = room_height // 2  # largeur sortie
exits = [
    (room_width / 2, room_height + exit_width, 1)
]  # Endroits de fuite +débuggage (x,y,puissance d'attraction)  force =1 => fuite,     force=0.01=> debuggage
exit_attraction = 1  # Force d'attraction vers sortie

"""Paramètres liées à l'affichage des résultats"""
fps = int(1 / dt)  # fréquence d'affichage(fps)
cell_size = 5  # longueur du carré de maillage (en cm)
collision_grid = [
    [0 for _ in range((room_height + 2 * exit_width) // cell_size)]
    for _ in range(room_width // cell_size)
]  # compteur de choc par maille
evacuation_time: float = 0


class Person:  # Definition de la classe "personne"
    def __init__(self, velocity: Vec, position: Point, stress: float, radius: float) -> None:
        self.velocity = velocity  # vitesse
        self.position = position  # position
        self.stress = stress  # compteur de choc
        self.radius = radius  # rayon
        self.mass = mass_from_radius(radius)  # masse
        self.is_outside = False  # sortie de la personne ? (exit)


"""Mini-programmes permettant d'aller plus vite pour le reste de nos travaux"""


def mass_from_radius(radius: float) -> float:  # Masse d'une personne
    return ((radius / mean_radius) ** 2) * mean_mass


def speed(person: Person) -> float:  # Norme de la vitesse d'une personne(euclidienne)
    v_x, v_y = person.velocity
    return sqrt(v_x**2 + v_y**2)


def distance(a: Point, b: Point) -> float:  # Distance d'un point à un autre point
    a_x, a_y = a
    b_x, b_y = b
    return sqrt((a_x - b_x) ** 2 + (a_y - b_y) ** 2)


def dot(a: Point, b: Point) -> float:  # produit scalaire (2D)
    a_x, a_y = a
    b_x, b_y = b
    return b_x * a_x + a_y * b_y


def cross_xy(
    a_3d: tuple[float, float, float], b_3d: tuple[float, float, float]
) -> Vec:  # Produit vectoriel (En entrée 3D et en sortie 2D)
    a_x, a_y, a_z = a_3d
    b_x, b_y, b_z = b_3d
    return (a_y * b_z - b_y * a_z, a_z * b_x - b_z * a_x)


def add(a: Point, b: Point) -> Vec:  # Somme de points
    a_x, a_y = a
    b_x, b_y = b
    return (a_x + b_x, a_y + b_y)


def angle(seg: Segment) -> float:  # Angle formée entre l'horizontale et la droite AB
    [[a_x, a_y], [b_x, b_y]] = seg
    return phase(complex(b_x - a_x, b_y - a_y))


def sub(a: Point, b: Point) -> Vec:  # Soustrait B à A
    return add(a, scale(-1, b))


def scale(k: float, a: Point) -> Vec:  # Multiplication scalaire/vecteur
    x, y = a
    return (k * x, k * y)


def segment_length(seg: Segment) -> float:
    [[a_x, a_y], [b_x, b_y]] = seg
    return distance((a_x, a_y), (b_x, b_y))


def project_scalar(
    pt: Point, seg: Segment
) -> float:  # Renvoie la distance entre le premier point de seg et le projeté de A sur seg
    theta = angle(seg)
    direction = (cos(theta), sin(theta))
    offset = sub(pt, seg[0])  # pour travailler sur des vecteursa ayant pr origine seg[0]
    return dot(direction, offset)


def project_point(
    pt: Point, seg: Segment
) -> Vec:  # Projection du point A sur la droite dirigé par seg
    theta = angle(seg)
    direction = (cos(theta), sin(theta))
    offset = sub(pt, seg[0])  # pour travailler sur des vecteurs
    return add(seg[0], scale(dot(direction, offset), direction))


def distance_to_line(
    pt: Point, seg: Segment
) -> float:  # Distance entre A et son projeté orthogonal
    projection = project_point(pt, seg)
    residual = sub(pt, projection)
    return sqrt(dot(residual, residual))


def reflect(pt: Point, seg: Segment) -> Vec:  # Symetrie de A par rapport à seg
    projection = project_point(pt, seg)
    residual = sub(pt, projection)
    return add(scale(-1, residual), projection)


def normal_segment(pt: Point, seg: Segment) -> list[list[float]]:  # Normale du segment sur le plan
    theta = angle(seg)
    x, y = project_point(pt, seg)  # Coordonnées point départ de normale du segment
    n_x, n_y = cross_xy((0, 0, 1), (cos(theta), sin(theta), 0))  # Direction normale du segment
    return [[x, y], [x + n_x, y + n_y]]


def normal_vector(
    seg: Segment,
) -> Vec:  # Comme normale_seg mais renvoie simplement un vecteur au lieu d'un segment(pour pv)
    theta = angle(seg)
    return cross_xy((0, 0, 1), (cos(theta), sin(theta), 0))  # Direction normale du segment


"""Fonctionne avec tout polygone : """


def is_point_in_polygon(pt: Point, polygon: Polygon) -> bool:
    global ray_offset  # Le pas
    x, y = pt
    n = len(polygon)
    crossings_v = 0
    crossings_h = 0
    normals = [normal_vector(polygon[i]) for i in range(n)]
    for i in range(n):
        pt0 = (x, -ray_offset)
        pt1 = (x, y)
        if (
            dot(sub(pt0, project_point(pt0, polygon[i])), normals[i])
            * dot(sub(pt1, project_point(pt1, polygon[i])), normals[i])
            < 0
        ):  # de signe inverse
            crossings_v += 1
        pt0 = (-ray_offset, y)
        if (
            dot(sub(pt0, project_point(pt0, polygon[i])), normals[i])
            * dot(sub(pt1, project_point(pt1, polygon[i])), normals[i])
            < 0
        ):  # de signe inverse
            crossings_h += 1
    return crossings_v % 2 == 1 and crossings_h % 2 == 1


def circle_overlaps_polygon(circle: tuple[Point, float], polygon: Polygon) -> bool:
    center, radius = circle  # Le centre et le rayon
    (x, y) = center
    return (
        is_point_in_polygon((x + radius, y), polygon)
        or is_point_in_polygon((x - radius, y), polygon)
        or is_point_in_polygon((x, y + radius), polygon)
        or is_point_in_polygon((x, y - radius), polygon)
        or is_point_in_polygon((x, y), polygon)
    )


"""Initialisation du tableau de personnes (type pers)(vitesse,position,rayon,compteur de choc)"""


def place_people() -> None:
    global people_history, people_count
    people_history = []
    initial_placement: list[Person] = []
    n = 0  # Nb particules créées
    error_count = 0  # Compteur d'erreurs
    reset_count = 0
    while reset_count <= 5 and n < people_count:
        if error_count <= 50:
            radius = (
                mean_radius + (2 * rd.random() - 1) * radius_spread
            )  # Rayon aléatoire dans [r-ecart;r+ecart]
            (a_x, a_y) = (
                rd.random() * (room_width - 2 * radius) + mean_radius,
                rd.random() * (room_height - 2 * radius) + radius,
            )  # Placement aléatoire
            person = Person((0, 0), (a_x, a_y), 0, radius)
            valid_position = True
            for other in initial_placement:
                (b_x, b_y) = other.position
                if (b_x - a_x) ** 2 + (b_y - a_y) ** 2 <= (radius + mean_radius) ** 2:
                    valid_position = False
            for polygon in obstacles:
                if circle_overlaps_polygon(((a_x, a_y), radius), polygon):
                    valid_position = False
                if valid_position:
                    for seg in polygon:
                        along = project_scalar(person.position, seg)
                        if (
                            distance_to_line(person.position, seg) <= person.radius
                            and along >= -1.5 * person.radius
                            and along <= 1.5 * person.radius + segment_length(seg)
                        ):
                            valid_position = False
            if valid_position:
                person.velocity = (
                    (2 * rd.random() - 1) * (max_speed**0.5),
                    (2 * rd.random() - 1) * (max_speed**0.5),
                )
                initial_placement.append(person)
                n += 1
                error_count = 0
            else:
                error_count += 1
        elif reset_count < 5:  # Si trop d'erreurs -> on reinitialise le tableau de personnes
            reset_count += 1
            n = 0
            error_count = 0
            initial_placement = []
        else:
            reset_count += 1
    if reset_count >= 5:  # trop de reinitialisations ->Si trop de personnes par rapport à l'espace
        people_count = (
            n  # -> on réduit le nb de personnes à la derniere initialisation et on garde le tableau
        )
        print("Nombre de personnes réduit à", n)
    else:
        print("Initialisation effectuée avec succès")
    people_history = [initial_placement]


def bounce_off_people(
    a: Person, b: Person
) -> None:  # Changemt de vit de B créé par le choc de 2 personnes si B est dans la Zone interdite créée par A
    (a_x, a_y) = a.position
    (b_x, b_y) = b.position
    r_a = a.radius
    r_b = b.radius
    if (b_x - a_x) ** 2 + (b_y - a_y) ** 2 <= (
        r_b + r_a
    ) ** 2:  # Si les zones de confort de A et B se touche(ici disque de 50 cm environ)
        (a_vx, a_vy) = a.velocity
        (b_vx, b_vy) = b.velocity
        m_a = a.mass
        m_b = b.mass
        collision_angle = phase(
            complex(b_x - a_x, b_y - a_y)
        )  # Calcul de l'angle entre l'axe des x et le vecteur AB
        b.velocity = (
            b_vx * people_damping
            + (a_vx + a.stress + 60 + b.stress)
            * cos(collision_angle)
            * push_force
            * dt
            * (m_a / m_b),
            b_vy * people_damping
            + (a_vy + a.stress + 60 + b.stress)
            * sin(collision_angle)
            * push_force
            * dt
            * (m_a / m_b),
        )  # L'angle permet ici de modéliser les forces correctement(sens + norme)
        b.stress = b.stress + people_stress * (100 + speed(b))
        collision_grid[int((a_x + b_x) / 2 / cell_size)][int((a_y + b_y) / 2 / cell_size)] += (
            1  # incrémente de 1 le compteur de choc lié à la maille ou se situe le choc
        )


def bounce_off_walls(person: Person) -> None:  # Repoussement des personnes par les murs
    (x, y) = person.position
    (v_x, v_y) = person.velocity
    radius = person.radius
    if x < radius:
        v_x = abs(v_x) * wall_damping
        person.stress = person.stress + wall_stress * speed(person)
        x = radius
    elif x > room_width - radius:
        v_x = -abs(v_x) * wall_damping
        person.stress = person.stress + wall_stress * speed(person)
        x = room_width - radius
    elif y < radius:
        v_y = abs(v_y) * wall_damping
        person.stress = person.stress + wall_stress * speed(person)
        y = radius
    elif (
        y > room_height - radius
        and (
            x > room_width / 2 + (exit_width - radius) / 2
            or x < room_width / 2 - (exit_width - radius) / 2
        )
        and not (y > room_height - radius + radius / 5)
    ):
        v_y = -abs(v_y) * wall_damping
        person.stress = person.stress + wall_stress * speed(person)
        y = room_height - radius
    person.velocity = (v_x, v_y)
    person.position = (x, y)


def will_hit(person: Person, seg: Segment) -> bool:  # La personne va t-elle vers l'obstacle ?
    elapsed = dt
    hit = False
    normal = normal_vector(seg)
    signed_dists = [dot(sub(person.position, project_point(person.position, seg)), normal)]
    while elapsed < 100 * dt:
        point = add(person.position, scale(elapsed, person.velocity))
        signed_dists.append(dot(sub(point, project_point(point, seg)), normal))
        elapsed += 10 * dt
        if (signed_dists[-1] * signed_dists[-2] < 0) or (
            len(signed_dists) > 2
            and signed_dists[-1] * signed_dists[-3] < 0
            and signed_dists[-2] == 0
        ):
            hit = True
    return hit


def bounce_off_obstacles(person: Person) -> None:  # Repoussement des personnes par les obstacles
    global obstacles
    x, y = person.position
    for polygon in obstacles:
        for seg in polygon:
            theta = angle(seg)
            direction: Segment = [[0, 0], [cos(theta), sin(theta)]]
            along = project_scalar(person.position, seg)
            projection = project_point(person.position, seg)
            normal = normal_vector(seg)
            if (
                distance_to_line(person.position, seg) <= person.radius
                and along >= -person.radius / 1.3
                and along <= person.radius / 1.3 + segment_length(seg)
                and will_hit(person, seg)
            ):
                (v_x, v_y) = reflect(person.velocity, direction)
                person.velocity = (v_x, v_y)
                point = add(projection, scale(person.radius, normal))


left_zones: list[Polygon] = [
    [
        [[400 - mean_diameter, 140 - 2 * mean_diameter], [400 - mean_diameter, 140]],
        [[500, 140 - 2 * mean_diameter], [500, 140]],
        [[400 - mean_diameter, 140 - 2 * mean_diameter], [500, 140 - 2 * mean_diameter]],
        [[400, 140], [500, 140]],
    ]
]  # les personnes seront déviées à gauche pr eviter obstacle
right_zones: list[Polygon] = [
    [
        [[500, 140 - 2 * mean_diameter], [500, 140]],
        [[600 + mean_diameter, 140 - 2 * mean_diameter], [600 + mean_diameter, 140]],
        [[500, 140 - 2 * mean_diameter], [600 + mean_diameter, 140 - 2 * mean_diameter]],
        [[500, 140], [600 + mean_diameter, 140]],
    ]
]  # idem vers la droite
dodge_force = exit_attraction


def avoid_obstacles(person: Person) -> None:
    global left_zones, right_zones, dodge_force
    x, y = person.position
    v_x, v_y = person.velocity
    for zone in left_zones:
        if is_point_in_polygon(person.position, zone):
            person.velocity = (v_x - dodge_force, v_y)
    for zone in right_zones:
        if is_point_in_polygon(person.position, zone):
            person.velocity = (v_x + dodge_force, v_y)


def move_people(t: int) -> bool:  # Deplacement des personnes pendant un temps dt
    next_people = []
    anyone_remaining = False
    for person in people_history[t]:
        (x, y) = person.position
        radius = person.radius
        if not (
            x <= 0 or x >= room_width or y <= 0 or y >= room_height + 2 * mean_diameter
        ):  # Est ce que A est dans la zone d'evolution ?
            (v_x, v_y) = person.velocity
            stress = person.stress
            if stress > max_stress:
                stress = max_stress
            if stress >= stress_decay:
                stress -= stress_decay
            next_people.append(
                Person(person.velocity, (x + v_x * dt, y + v_y * dt), stress, radius)
            )
            anyone_remaining = True
        else:
            next_people.append(Person((0, 0), (x, y), 0, radius))
            next_people[-1].is_outside = True  # La personne est sorti de la zone d'évolution
    people_history.append(next_people)
    return anyone_remaining


def limit_speed(t: int) -> None:  # Limitation Vitesse
    for person in people_history[t]:
        (v_x, v_y) = person.velocity
        stress = person.stress
        current_speed = speed(person)
        if (current_speed) > max_speed:
            if current_speed > fall_speed:
                person.velocity = (v_x * 0.1, v_y * 0.1)
            person.velocity = (v_x * overspeed_factor, v_y * overspeed_factor)


def attract_to_exits(t: int) -> None:  # Attraction vers sortie
    global exits
    for exit_x, exit_y, power in exits:
        for person in people_history[t]:
            (x, y) = person.position
            (v_x, v_y) = person.velocity
            dist = distance((x, y), (exit_x, exit_y)) + 1  # +1 pour éviter que ca diverge en 0
            person.velocity = (
                (exit_x - x) / dist * exit_attraction * power + v_x,
                (exit_y - y) / dist * exit_attraction * power + v_y,
            )


# Affichage des Résultats par graphique
def stress_color(stress: float) -> tuple[int, int, int]:
    level = min(int(stress * 255 // max_stress), 255)
    return (level // 2, level, level // 5)


def game_loop() -> None:  # Programme à lancer pour la simulation
    pygame.init()
    window = pygame.display.set_mode((screen_width, screen_height))
    pygame.display.set_caption("Simulation")
    clock = pygame.time.Clock()
    global evacuation_time, obstacles
    t = 0
    white = (255, 255, 255)
    black = (0, 0, 0)
    blue = (0, 0, 200)
    anyone_remaining = True
    place_people()
    while anyone_remaining:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
        # DESSIN
        window.fill(white)
        pygame.draw.line(
            window,
            black,
            (screen_width // 8, screen_height // 8),
            (screen_width // 8, screen_height - screen_height // 8),
            3,
        )
        pygame.draw.line(
            window,
            black,
            (screen_width // 8, screen_height // 8),
            (screen_width - screen_width // 8, screen_height // 8),
            3,
        )
        pygame.draw.line(
            window,
            black,
            (screen_width - screen_width // 8, screen_height // 8),
            (screen_width - screen_width // 8, screen_height - screen_height // 8),
            3,
        )
        pygame.draw.line(
            window,
            black,
            (screen_width // 8, screen_height - screen_height // 8),
            (
                screen_width // 2 - (exit_width * screen_height * 6 / 8 / room_height) / 2,
                screen_height - screen_height // 8,
            ),
            3,
        )
        pygame.draw.line(
            window,
            blue,
            (
                screen_width // 2 + (exit_width * screen_width * 6 / 8 / room_width) // 2,
                screen_height - screen_height // 8,
            ),
            (screen_width - screen_width // 8, screen_height - screen_height // 8),
            3,
        )
        for polygon in obstacles:
            for seg in polygon:
                [[a_x, a_y], [b_x, b_y]] = seg
                pygame.draw.line(
                    window,
                    blue,
                    (
                        (int(a_x * screen_width * 6 / 8 / room_width + screen_width / 8)),
                        int(a_y * (screen_height * 6 / 8) / room_height + screen_height / 8),
                    ),
                    (
                        (int(b_x * screen_width * 6 / 8 / room_width + screen_width / 8)),
                        int(b_y * (screen_height * 6 / 8) / room_height + screen_height / 8),
                    ),
                    5,
                )
        for person in people_history[t]:
            if not person.is_outside:
                x, y = person.position
                pygame.draw.circle(
                    window,
                    stress_color(person.stress),
                    (
                        int(x * screen_width * 6 / 8 / room_width + screen_width / 8),
                        int(y * (screen_height * 6 / 8) / room_height + screen_height / 8),
                    ),
                    int(person.radius) * screen_width / room_width * 6 / 8,
                )
        attract_to_exits(t)
        limit_speed(t)
        for person in people_history[t]:
            if not person.is_outside:
                for other in people_history[t]:
                    if person != other and not other.is_outside:
                        bounce_off_people(person, other)
                bounce_off_walls(person)
                bounce_off_obstacles(person)
                avoid_obstacles(person)
        anyone_remaining = move_people(t)
        t += 1
        pygame.display.update()
        clock.tick(fps)
    evacuation_time = t * dt
    pygame.quit()


if __name__ == "__main__":
    game_loop()
