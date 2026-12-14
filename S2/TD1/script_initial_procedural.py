import heapq
import os
import time


def afficher_grille(grid: list[list], robot_pos: tuple[int, int], fuel: int, recharges: int) -> None:
    """
    Affiche l'état actuel de la grille dans le terminal pour visualiser
    la progression du robot en temps réel.
    """
    print(f"Batterie restante : {fuel} | Recharges effectuées : {recharges}")  # Affiche batterie et recharges

    # Parcourt chaque ligne et chaque colonne de la grille
    for r, row in enumerate(grid):
        ligne = ""
        for c, val in enumerate(row):
            if (r, c) == robot_pos:
                ligne += "🤖 "  # Position actuelle du robot
            elif val == 1:
                ligne += "🧱 "  # Mur / Obstacle infranchissable
            elif val == "R":
                ligne += "⚡ "  # Station de recharge
            else:
                ligne += "·  "  # Case vide praticable
        print(ligne)

    # Marque une pause de 0,25 seconde pour rendre l'animation lisible
    time.sleep(0.25)


def find_path(grid: list[list], start: tuple[int, int], end: tuple[int, int], max_fuel: int) -> tuple[int, int]:
    """
    Recherche le chemin le plus court entre `start` et `end` via l'algorithme A*
    tout en gérant une contrainte d'autonomie (batterie/carburant).
    Retourne un tuple (nombre_etapes, nombre_recharges) du chemin optimal, 
    ou (-1, 0) si aucun chemin n'existe.
    """
    rows, cols = len(grid), len(grid[0])  # Dimensions de la grille
    end_x, end_y = end  # Coordonnées de la destination

    def heuristic(x: int, y: int) -> int:
        """Calcule la distance de Manhattan jusqu'à l'arrivée (estimation du coût restant)."""
        return abs(x - end_x) + abs(y - end_y)

    # File de priorité (min-heap) stockant les états à explorer sous forme de tuples :
    # (coût_total_estimé, distance_parcourue, x, y, batterie_restante, nb_recharges)
    queue = [(heuristic(start[0], start[1]), 0, start[0], start[1], max_fuel, 0)]

    # Dictionnaire mémorisant le niveau maximal de batterie avec lequel chaque case a été visitée :
    # {(x, y): batterie_max_enregistrée}
    visited = {}

    while queue:
        # Extrait le nœud ayant le coût total estimé le plus faible
        est_total, dist, x, y, fuel, recharges = heapq.heappop(queue)

        # Met à jour l'affichage visuel dans le terminal
        afficher_grille(grid, (x, y), fuel, recharges)

        # Condition de victoire : le robot a atteint la destination
        if (x, y) == end:
            return dist, recharges

        # Élagage (Pruning) : si on a déjà atteint cette case avec autant ou plus de batterie,
        # ce chemin est moins intéressant, on l'ignore
        if (x, y) in visited and visited[(x, y)] >= fuel:
            continue
        visited[(x, y)] = fuel  # Enregistre le meilleur niveau d'énergie pour cette case

        # Explore les 4 directions adjacentes : Haut, Bas, Gauche, Droite
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = x + dx, y + dy

            # Vérifie que la case voisine est dans les limites de la grille et n'est pas un mur
            if 0 <= nx < rows and 0 <= ny < cols and grid[nx][ny] != 1:
                next_fuel = fuel - 1  # Chaque déplacement consomme 1 unité de batterie
                next_recharges = recharges  # Conserve le compteur actuel de recharges

                # Vérifie que le robot a assez de batterie pour atteindre cette case
                if next_fuel >= 0:
                    # Si la case est une station de recharge, la batterie est remise au maximum
                    # et on incrémente le compteur de recharges
                    if grid[nx][ny] == 'R':
                        next_fuel = max_fuel
                        next_recharges += 1

                    next_dist = dist + 1  # Incrémente la distance parcourue
                    next_est = next_dist + heuristic(nx, ny)  # Nouveau coût total estimé (f = g + h)

                    # Ajoute ce nouvel état dans la file de priorité
                    heapq.heappush(queue, (next_est, next_dist, nx, ny, next_fuel, next_recharges))

    # Si la file est vide sans avoir atteint `end`, aucun chemin valide n'existe
    return -1, 0


if __name__ == "__main__":
    # Définition de la carte :
    # 0 = Case vide | 1 = Mur/Obstacle | 'R' = Station de recharge
    carte = [
        [0, 0, 1, 0, 0],
        [0, 0, 1, 0, 0],
        [0, 0, 1, 0, 0],
        [0, 0, 0, 0, 0],
      ['R', 1, 0, 0, 0]
    ]
        

    # Exécution de la recherche de chemin de (0, 0) vers (4, 4) avec 6 unités de batterie
    # Note : La distance directe est de 8 pas, mais le mur oblige à contourner (8 pas au total),
    # ce qui passerait sans recharge. Avec un mur ou une batterie plus faible, le détour par 'R' devient vital.
    distance,recharges = find_path(carte, (0, 0), (4, 4), max_fuel=6)

    if distance != -1:
        print(f"\n ✅ Victoire ! Le robot a atteint l'objectif en {distance} étapes avec {recharges} recharge(s).")
    else:
        print("\n ❌ Échec : Aucun chemin possible (batterie insuffisante ou passage bloqué).")
    
