from pathlib import Path
import json, html

ROOT = Path(__file__).resolve().parent
CATALOGOS = [
    ('nina-hasta-5', 'Niña, hasta 5 meses'),
    ('nino-hasta-5', 'Niño, hasta 5 meses'),
    ('aniversario-nina', 'Aniversario niña'),
    ('aniversario-nino', 'Aniversario niño'),
]
# Compatibilidade com o painel e scripts que já importam EDADES.
EDADES = CATALOGOS

def esc(x):
    return html.escape(str(x), quote=True)

def page(title, body, up=''):
    return f'''<!doctype html><html lang="es-MX"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} · Pequeños Retratos</title><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:wght@400;500&amp;family=Jost:wght@300;400;500&amp;display=swap"><link rel="stylesheet" href="{up}css/style.css"><link rel="stylesheet" href="{up}css/mosaicos.css"><script src="{up}js/mosaicos.js" defer></script><script src="{up}js/seleccion.js" defer></script></head><body><header class="site-header wrap"><a class="brand" href="{up}index.html">Pequeños Retratos</a></header><main class="wrap">{body}</main><footer>Portafolio de sesiones · hecho con cariño</footer><dialog class="mosaic-dialog" aria-label="Sesión ampliada"><button class="close" aria-label="Cerrar">×</button><p class="status" role="status">Cargando imagen…</p><img class="original" alt=""><p class="caption"></p></dialog></body></html>'''

def build():
    data = json.loads((ROOT / 'ensaios.json').read_text(encoding='utf-8'))
    cards = ''
    for slug, title in CATALOGOS:
        cover = next((f'img/{slug}/capa.{ext}' for ext in ['webp', 'jpg', 'jpeg', 'png']
                      if (ROOT / f'img/{slug}/capa.{ext}').is_file()), None)
        media = f'<img src="{cover}" alt="{esc(title)}">' if cover else ''
        card_class = 'age-card-girl' if slug in ('nina-hasta-5', 'aniversario-nina') else 'age-card-boy'\n        cards += f'<a class="age-card {card_class}" href="{slug}/index.html"><div class="age-media">{media}</div><div class="age-body"><h2>{esc(title)}</h2></div></a>'
    (ROOT / 'index.html').write_text(
        page('Sesiones y cumpleaños',
             '<section class="hero"><h1>Retratos que nacen con tu bebé</h1><p>Elige el catálogo que deseas descubrir.</p></section>'
             f'<div class="grid-2">{cards}</div>'),
        encoding='utf-8'
    )

    for slug, title in CATALOGOS:
        session_cards = ''
        for item in data:
            if slug not in item['idades']:
                continue
            for key in ['capa', 'original']:
                path = ROOT / item[key]
                if not path.is_file() or ROOT not in path.resolve().parents:
                    raise ValueError('Imagem ausente ou caminho inválido: ' + item[key])
            session_cards += f'''<article class="theme-card has-img"><button class="mosaic-trigger" data-original="../{esc(item['original'])}" data-title="{esc(item['nome'])}" aria-label="Ampliar sesión {esc(item['nome'])}"><img src="../{esc(item['capa'])}" alt="{esc(item['nome'])}, mosaico de cuatro poses" loading="lazy"><span>Ver sesión en grande ⤢</span></button><div class="theme-body"><h2>{esc(item['nome'])}</h2><p>{esc(item['descricao'])}</p><button class="select-theme" type="button" aria-pressed="false">Seleccionar</button></div></article>'''
        if not session_cards:
            session_cards = '<p class="empty">Pronto tendremos nuevas sesiones disponibles.</p>'
        folder = ROOT / slug
        folder.mkdir(exist_ok=True)
        (folder / 'index.html').write_text(
            page(title,
                 f'<a class="back-link" href="../index.html">← Volver al catálogo</a><section class="page-title"><h1>{esc(title)}</h1><p>Descubre nuestras sesiones disponibles.</p></section><div class="grid-3">{session_cards}</div>',
                 '../'),
            encoding='utf-8'
        )
    print('Site atualizado: página inicial + 4 catálogos. Ensaios:', len(data))

if __name__ == '__main__':
    build()
