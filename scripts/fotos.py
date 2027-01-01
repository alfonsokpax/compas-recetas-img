#!/usr/bin/env python3
"""Miniaturas y manifiesto de las fotos de las recetas. Lo lanza GitHub al subir fotos (.github/workflows/fotos.yml).

  <id>.webp     foto grande: lo único que se sube a mano
  t/<id>.webp   miniatura de 320 px, generada aquí
  manifest.json {"v", "ids", "fotos": {id: huella}}; la app baja las fotos cuya huella no coincide con la suya

La huella son 16 letras: 8 del md5 de la grande y 8 del md5 de la miniatura. La app comprueba con ellas lo que descarga.
«v» e «ids» son para versiones de la app anteriores a la 2.62.49: no se tocan.

  python3 scripts/fotos.py            rehace lo que haya cambiado
  python3 scripts/fotos.py --revisar  no escribe; sale con error si algo no cuadra
"""
import hashlib, json, sys
from pathlib import Path
from PIL import Image

LADO = 320
RAIZ = Path(__file__).resolve().parent.parent


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()[:8]


def miniatura(grande: Path, mini: Path) -> None:
    with Image.open(grande) as im:
        im.load()
        im = im.convert("RGB")
        w, h = im.size
        if w != h:  # se recorta al cuadrado central
            n = min(w, h)
            im = im.crop(((w - n) // 2, (h - n) // 2, (w - n) // 2 + n, (h - n) // 2 + n))
        im = im.resize((LADO, LADO), Image.LANCZOS)
    tmp = mini.with_suffix(".tmp")
    im.save(tmp, "WEBP", quality=80, method=6)
    tmp.replace(mini)


def main(raiz: Path = RAIZ, revisar: bool = False) -> int:
    (raiz / "t").mkdir(exist_ok=True)
    f = raiz / "manifest.json"
    texto = f.read_text("utf-8") if f.exists() else "{}"
    viejo = json.loads(texto)
    antes = viejo.get("fotos", {})
    fotos, hechas, malas = {}, [], []
    for g in sorted(raiz.glob("*.webp")):
        i = g.stem
        t = raiz / "t" / g.name
        hg = md5(g)
        # La miniatura se rehace si falta, si ha cambiado la grande o si alguien la ha tocado a mano
        if not t.exists() or antes.get(i) != hg + md5(t):
            if not revisar:
                try:
                    miniatura(g, t)
                except Exception as e:  # una foto rota no tumba las demás: sigue fuera del manifiesto
                    malas.append(f"{i}: {e}")
                    continue
            hechas.append(i)
        if t.exists():
            fotos[i] = hg + md5(t)
    sobran = [t for t in sorted((raiz / "t").glob("*.webp")) if not (raiz / t.name).exists()]
    if not revisar:
        for t in sobran:
            t.unlink()
    nuevo = {"v": viejo.get("v", 2), "ids": sorted(fotos), "fotos": fotos}
    salida = json.dumps(nuevo, ensure_ascii=False, separators=(",", ":")) + "\n"
    print(f"{len(fotos)} fotos · {len(hechas)} miniaturas {'por hacer' if revisar else 'hechas'} · {len(sobran)} sobrantes · {len(malas)} ilegibles")
    for m in malas:
        print("ILEGIBLE", m)
    if revisar:
        return 1 if hechas or sobran or salida != texto else 0
    if salida != texto:
        f.write_text(salida, "utf-8")
    return 1 if malas else 0


if __name__ == "__main__":
    sys.exit(main(revisar="--revisar" in sys.argv))
