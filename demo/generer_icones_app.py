"""Icônes de l'application « Ucan · démo » (raccourci sur l'écran d'accueil du téléphone).

Dessin original (batterie et soleil), couleurs du thème Ucan, sans logo ni marque de fabricant.
    python demo/generer_icones_app.py
"""
import pathlib

from PIL import Image, ImageDraw

DOSSIER = pathlib.Path(__file__).resolve().parent / "app" / "icones"
FOND = (3, 11, 32, 255)        # primary-background-color du thème Ucan
FOND_HAUT = (13, 42, 88, 255)  # centre du dégradé du thème
TRAIT = (0, 209, 214, 255)     # primary-color
SOLEIL = (243, 156, 18, 255)   # warning-color (ambre)


def dessiner(taille: int, arrondi: bool, marge: float) -> Image.Image:
    """marge : part du côté laissée libre autour du dessin (zone sûre des icônes « maskable »)."""
    s = 4
    n = taille * s
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rayon = int(n * 0.22) if arrondi else 0
    d.rounded_rectangle([0, 0, n - 1, n - 1], radius=rayon, fill=FOND)
    for i in range(40):  # léger halo au centre, comme le fond du tableau de bord
        t = i / 40
        r = int(n * (0.55 - 0.5 * t))
        c = tuple(int(FOND[k] + (FOND_HAUT[k] - FOND[k]) * t) for k in range(3)) + (255,)
        d.ellipse([n / 2 - r, n * 0.55 - r, n / 2 + r, n * 0.55 + r], fill=c)
    if arrondi:  # recoupe le halo dans l'arrondi
        masque = Image.new("L", (n, n), 0)
        ImageDraw.Draw(masque).rounded_rectangle([0, 0, n - 1, n - 1], radius=rayon, fill=255)
        im.putalpha(masque)
        d = ImageDraw.Draw(im)

    k = 1 - 2 * marge  # le dessin tient dans le carré central

    def p(x, y):
        return (n * (marge + x * k), n * (marge + y * k))

    w = int(n * 0.045 * k)
    d.rounded_rectangle([*p(0.42, 0.31), *p(0.58, 0.37)], radius=int(n * 0.02 * k), fill=TRAIT)
    d.rounded_rectangle([*p(0.27, 0.36), *p(0.73, 0.84)], radius=int(n * 0.06 * k), outline=TRAIT, width=w)
    for i in range(3):
        y1 = 0.84 - 0.085 - i * 0.13
        d.rounded_rectangle([*p(0.345, y1 - 0.08), *p(0.655, y1)], radius=int(n * 0.02 * k),
                            fill=SOLEIL if i == 2 else TRAIT)
    cx, cy = p(0.78, 0.2)
    r = n * 0.085 * k
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=SOLEIL)
    return im.resize((taille, taille), Image.LANCZOS)


def main() -> None:
    DOSSIER.mkdir(exist_ok=True)
    dessiner(192, True, 0).save(DOSSIER / "ucan-192.png", optimize=True)
    dessiner(512, True, 0).save(DOSSIER / "ucan-512.png", optimize=True)
    # Android découpe lui-même la forme : fond plein, dessin dans les 80 % du centre.
    dessiner(512, False, 0.1).save(DOSSIER / "ucan-maskable-512.png", optimize=True)
    # iPhone : carré plein, sans transparence (iOS arrondit lui-même les coins).
    dessiner(180, False, 0.04).convert("RGB").save(DOSSIER / "ucan-apple-180.png", optimize=True)


if __name__ == "__main__":
    main()
