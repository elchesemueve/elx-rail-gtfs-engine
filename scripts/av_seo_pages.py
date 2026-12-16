#!/usr/bin/env python3
"""Definicion de landings SEO y filtro SSR por corredor para Alta Velocidad y MD."""
from __future__ import annotations

import unicodedata

AV_SEO_PAGES = [
    {
        "slug": "alta-velocidad",
        "station": "elche-av",
        "corridor": "all",
        "preset": "av-all",
        "title": "AVE, Avlo, Avant y Media Distancia en Elche | Horarios Elche AV y Parc",
        "desc": "Horarios oficiales de trenes AVE, Avlo, Avant, Intercity y Media Distancia en Elche: estación Elche AV (Matola), Elx Parc y Elx Carrús hacia Madrid, València, Alicante, Murcia y Cartagena.",
        "h1": "AVE, Avlo, Avant y Media Distancia en Elche",
        "subtitle": "Salidas y llegadas oficiales en Elche AV (Matola), Elx Parc y Elx Carrús",
        "kicker": "Alta Velocidad hoy en Elche AV (Matola)",
        "board_sub": "AVE, Avlo y Avant hacia Madrid, Valladolid, Burgos, Alicante y Murcia",
        "list_label": "Salidas hoy en Elche AV",
        "breadcrumb_name": "AVE, Avlo y Media Distancia",
        "faqs": [
            (
                "¿En qué estación de Elche paran los trenes AVE, Avlo y Avant?",
                "Todos los trenes de Alta Velocidad (AVE, Avlo y lanzaderas Avant) efectúan parada en la estación de Elche AV, situada en la pedanía de Matola.",
            ),
            (
                "¿Dónde paran los trenes Intercity y Regionales a València o Cartagena?",
                "Los trenes Intercity paran en la estación céntrica de Elx Parc, mientras que los Regionales de Media Distancia paran tanto en Elx Parc como en Elx Carrús.",
            ),
            (
                "¿Cómo filtrar trenes de Elche a Madrid, València, Alicante o Murcia?",
                "Usa los atajos superiores de un clic o elige estación, sentido (Salidas, Llegadas o Todos) y el corredor de destino.",
            ),
            (
                "¿Cómo ir desde el centro de Elche hasta la estación de Elche AV en Matola?",
                "Puedes ir en el autobús municipal Línea R4 (con paradas en Renfe-Carrús, Barxell y Carrefour hasta Estación AVE), en Radio Taxi Elche (965 42 77 77, unos 12-15 minutos) o por la CV-875.",
            ),
        ],
    },
    {
        "slug": "ave-elche-madrid",
        "station": "elche-av",
        "corridor": "madrid",
        "preset": "mad-dep",
        "title": "AVE y Avlo Elche - Madrid | Horarios hoy desde Elche AV (Matola)",
        "desc": "Horarios directos de AVE y Avlo de Elche AV (Matola) a Madrid Chamartín y Puerta de Atocha hoy. Tiempo de viaje (~2 h 15 min), paradas y enlace en Autobús R4.",
        "h1": "AVE y Avlo Elche a Madrid",
        "subtitle": "Conexiones directas de Alta Velocidad desde Elche AV (Matola) a Madrid Chamartín y Atocha",
        "kicker": "Alta Velocidad hoy · Elche AV → Madrid",
        "board_sub": "Trenes directos AVE y Avlo hacia Cuenca, Albacete y Madrid (Chamartín / Atocha)",
        "list_label": "Trenes hoy Elche AV → Madrid",
        "breadcrumb_name": "AVE Elche - Madrid",
        "faqs": [
            (
                "¿Cuánto tarda el AVE o Avlo directo de Elche a Madrid?",
                "Los trenes AVE y Avlo directos entre Elche AV y Madrid tardan entre 2 horas y 10 minutos y 2 horas y 30 minutos según paradas intermedias (Villena AV, Albacete-Los Llanos y Cuenca-Fernando Zóbel).",
            ),
            (
                "¿De qué estación de Elche salen los trenes AVE y Avlo a Madrid?",
                "Todos los servicios AVE y Avlo con destino u origen Madrid operan exclusivamente en la estación de Elche AV (Matola). No pasan por las estaciones subterráneas de Elx Parc ni Elx Carrús.",
            ),
            (
                "¿A qué estación de Madrid llegan los trenes desde Elche?",
                "La mayoría de circulaciones AVE y Avlo del corredor de Levante operan en Madrid Chamartín - Clara Campoamor, con servicios seleccionados hacia Madrid Puerta de Atocha - Almudena Grandes.",
            ),
            (
                "¿Con cuánta antelación debo subir al Autobús R4 desde el centro de Elche?",
                "El control de seguridad de equipajes de Adif cierra 2 minutos antes de la salida. Se recomienda subir a la Línea R4 en Centro/Renfe Parc unos 50 minutos antes de la salida del AVE (o 42 min antes en Renfe Carrús).",
            ),
        ],
    },
    {
        "slug": "tren-elche-valencia",
        "station": "elx-parc",
        "corridor": "valencia",
        "preset": "vlc-dep",
        "title": "Tren Elche - València | Horarios Intercity y Media Distancia hoy",
        "desc": "Horarios actualizados de tren directo de Elche (Elx Parc y Elx Carrús) a València Estació del Nord y Joaquín Sorolla. Salidas Intercity y Regional Media Distancia hoy.",
        "h1": "Tren directo Elche a València",
        "subtitle": "Salidas Intercity y Regional Media Distancia desde el centro de Elche (Elx Parc y Elx Carrús)",
        "kicker": "Corredor Mediterráneo hoy · Elx Parc → València",
        "board_sub": "Trenes directos Intercity y Media Distancia sin cambiar de estación hasta Xàtiva y València",
        "list_label": "Salidas hoy Elx Parc → València",
        "breadcrumb_name": "Tren Elche - València",
        "faqs": [
            (
                "¿De qué estación de Elche sale el tren directo a València?",
                "Los trenes directos a València salen del casco urbano: tanto los Intercity como los Regionales de Media Distancia paran en Elx Parc, y los Regionales paran además en Elx Carrús.",
            ),
            (
                "¿A qué estación de València llegan los trenes desde Elche?",
                "Los Regionales de Media Distancia e Intercity llegan habitualmente a la céntrica València - Estació del Nord (o València Joaquín Sorolla según servicio), pasando por Alicante, Elda-Petrer, Villena y Xàtiva.",
            ),
            (
                "¿Paran los trenes Intercity a València en Elx Carrús?",
                "No. Los trenes Intercity efectúan su única parada ilicitana en Elx Parc. Desde Elx Carrús dispones de los trenes Regionales de Media Distancia o enlace en 3 minutos con Cercanías C-1.",
            ),
            (
                "¿Qué alternativa hay si necesito más frecuencias hacia València?",
                "Puedes tomar el Cercanías C-1 hasta Alacant Terminal (32-35 min) y enlazar allí con los servicios Euromed e Intercity hacia València.",
            ),
        ],
    },
    {
        "slug": "tren-elche-cartagena",
        "station": "elx-parc",
        "corridor": "cartagena",
        "preset": "ctg-dep",
        "title": "Tren Elche - Cartagena | Horarios directos desde Elx Parc y Carrús",
        "desc": "Horarios oficiales de tren directo de Elche (Elx Parc y Elx Carrús) a Cartagena, Torre-Pacheco y Balsicas-Mar Menor en Intercity y Regional Media Distancia.",
        "h1": "Tren directo Elche a Cartagena",
        "subtitle": "Conexiones Intercity y Media Distancia desde Elx Parc y Elx Carrús hacia el Mar Menor y Cartagena",
        "kicker": "Media Distancia e Intercity hoy · Elx Parc → Cartagena",
        "board_sub": "Conexión directa desde el centro de Elche hacia Murcia, Balsicas-Mar Menor, Torre-Pacheco y Cartagena",
        "list_label": "Salidas hoy Elx Parc → Cartagena",
        "breadcrumb_name": "Tren Elche - Cartagena",
        "faqs": [
            (
                "¿Hay tren directo desde Elche hasta Cartagena sin transbordo?",
                "Sí. Los trenes Regionales de Media Distancia e Intercity conectan directamente el centro de Elche con Balsicas-Mar Menor, Torre-Pacheco y Cartagena sin cambiar de tren.",
            ),
            (
                "¿En qué estaciones de Elche paran los trenes hacia Cartagena?",
                "Todos los trenes directos hacia Cartagena (Intercity y Regionales) paran en Elx Parc, y los Regionales de Media Distancia paran también 3 minutos después en Elx Carrús.",
            ),
            (
                "¿Cuánto tarda el tren de Elche a Balsicas-Mar Menor y Cartagena?",
                "El viaje directo desde Elx Parc dura alrededor de 1 hora y 35 minutos hasta Balsicas-Mar Menor y cerca de 2 horas hasta la estación terminal de Cartagena.",
            ),
            (
                "¿Cómo consultar los trenes de regreso de Cartagena a Elche?",
                "Pulsa el botón «Llegadas» en el paso «2 · Sentido del viaje» del buscador superior para ver los trenes procedentes de Cartagena hacia Elx Carrús y Elx Parc.",
            ),
        ],
    },
]


def _norm_ascii(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s or "") if unicodedata.category(c) != "Mn").lower()


def ssr_match_corridor(t: dict, corridor: str, all_stops: dict) -> bool:
    if t.get("is_term"):
        return False
    if corridor == "all":
        return True
    idx = t.get("elche_idx", 0)
    after = (t.get("path") or [])[idx + 1 :]
    patterns = {
        "madrid": ("madrid", "chamartin", "atocha", "cuenca", "albacete", "villena av"),
        "valencia": ("valencia", "estacio del nord", "joaquin sorolla", "xativa"),
        "alicante": ("alicante", "alacant", "sant gabriel"),
        "murcia": ("murcia", "orihuela", "beniel", "callosa"),
        "cartagena": ("cartagena", "balsicas", "torre-pacheco"),
        "norte": ("valladolid", "burgos", "palencia", "leon", "zamora", "segovia"),
        "lorca": ("lorca", "totana", "alhama"),
    }
    keys = patterns.get(corridor, ())
    for sid, _ in after:
        sname = _norm_ascii(all_stops.get(sid, {}).get("name", sid))
        if any(k in sname for k in keys):
            return True
    return False
