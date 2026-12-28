"""Formules du croiseur, les mêmes que src/phys.js et src/scene.js (halfB, sheerB, deckProf, cabW, cote, haut, chute). Si l'une change, l'autre aussi."""
from outils import *
b, trr, L, zs, fb0, fb1, SE, FL, CB = 1.72, .16, 10.4, 10.4 * .484, 1.02, 1.32, .93, .52, .5
Z1, ZR = zs - L * .3, zs - L * .3035                                            # cloison de descente, début du rouf
def lis(a, c, x): t = min(1, max(0, (x - a) / (c - a))); return t * t * (3 - 2 * t)
T = lambda z: (zs - z) / L
def H(z): t = T(z); return .985 * b * ((1 - ((t - .38) / .62) ** 2.2) ** .8 if t > .38 else 1 - trr * ((.38 - t) / .38) ** 2)
def SH(z): return fb0 + (fb1 - fb0) * T(z) ** 2
def cote(z): return .42 + .165 * (1 - lis(1.93, 2.42, z)) - .04 * math.exp(-((z - 3.02) / .17) ** 4)   # pont latéral : l'hiloire naît du rouf, s'élargit sous le winch
def haut(z): return .24 * (1 - .74 * lis(3.62, 4.42, z))                        # et s'abaisse vers l'arrière
# rouf : du pont latéral à l'axe
ZM, RF0, RF1 = -1.25, .5, .34                                                   # pied de mât, hauteur du rouf à l'arrière et à l'avant
def cabW(z): t = T(z); return max(.02, min(H(z) / .985 - .42, b * .66) * (1 - .35 * lis(.54, .74, t) if t > .5 else 1))
def chute(z): return 1 - lis(.655, .752, T(z))                                  # le rouf descend vers la plage avant
def RH(z): return lerp(RF0, RF1, (T(z) - .302) / .438) * chute(z)
