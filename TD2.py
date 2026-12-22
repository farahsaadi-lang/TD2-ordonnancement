# TD2 - Flow shop de permutation F3||Cmax
# Installation : pip install "pulp<4"
import pulp

# 1) Données : p[i] = durées de la commande i sur M1, M2, M3
p = {1: [9, 5, 8], 2: [7, 4, 5], 3: [3, 5, 4], 4: [2, 6, 3], 5: [4, 7, 5]}
I = list(p)                      # commandes
K = range(1, len(I) + 1)         # positions dans la séquence
J = range(1, 4)                  # machines

# 2) Modèle et variables
model = pulp.LpProblem("Flowshop_F3_Cmax", pulp.LpMinimize)
x = pulp.LpVariable.dicts("x", (I, K), cat="Binary")    # 1 si commande i en position k
C = pulp.LpVariable.dicts("C", (K, J), lowBound=0)      # fin de la position k sur Mj
Cmax = pulp.LpVariable("Cmax", lowBound=0)

# 3) Fonction objectif
model += Cmax

# 4) Contraintes
for i in I:                      # chaque commande occupe une seule position
    model += pulp.lpSum(x[i][k] for k in K) == 1
for k in K:                      # chaque position reçoit une seule commande
    model += pulp.lpSum(x[i][k] for i in I) == 1

for k in K:
    for j in J:
        duree = pulp.lpSum(p[i][j-1] * x[i][k] for i in I)
        if k == 1 and j == 1:
            model += C[k][j] >= duree
        if k > 1:                # la machine doit être libre
            model += C[k][j] >= C[k-1][j] + duree
        if j > 1:                # la commande doit avoir fini sur la machine précédente
            model += C[k][j] >= C[k][j-1] + duree

model += Cmax >= C[len(I)][3]

# 5) Résolution
model.solve(pulp.PULP_CBC_CMD(msg=False))

# 6) Résultats
sequence = [next(i for i in I if x[i][k].value() > 0.5) for k in K]
print("Statut :", pulp.LpStatus[model.status])
print("Séquence optimale :", " -> ".join(map(str, sequence)))
print("Cmax =", round(Cmax.value()))

# Planning au plus tôt (recalculé à partir de la séquence)
fin = [0, 0, 0]
print("\nCommande |   M1    |   M2    |   M3")
for i in sequence:
    ligne, precedent = [], 0
    for j in range(3):
        debut = max(fin[j], precedent)
        fin[j] = precedent = debut + p[i][j]
        ligne.append(f"{debut:>2} - {fin[j]:>2}")
    print(f"   {i}     | " + " | ".join(ligne))