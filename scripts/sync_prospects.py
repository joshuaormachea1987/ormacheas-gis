"""Sincronizador de prospectos eléctricos (OECE/SEACE OCDS + DGER) hacia Supabase."""

import concurrent.futures
import json
import os
import re
import urllib.parse
import urllib.request
from datetime import datetime, timezone

SUPABASE_URL = os.environ.get('SUPABASE_URL', 'https://proskulsagclvnmzkuyx.supabase.co').rstrip('/')
SUPABASE_ANON_KEY = os.environ.get(
    'SUPABASE_ANON_KEY',
    'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InByb3NrdWxzYWdjbHZubXprdXl4Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTU1NzM4ODQsImV4cCI6MjExMTE0OTg4NH0.t4NAaBe8WFOh5LiTDSaiNOX75BtvyJwD_6Dns1h6tBE',
)

OECE_RELEASES_URL = 'https://contratacionesabiertas.oece.gob.pe/api/v1/releases?page={page}'

BUYER_MAP = [
    (r'\bELECTRO NOR OESTE\b|\bELECTRONOROESTE\b|\bENOSA\b', 'ENOSA'),
    (r'\bELECTRO NORTE\b|\bELECTRONORTE\b|\bENSA\b', 'ENSA'),
    (r'\bELECTRO NOR MEDIO\b|\bHIDRANDINA\b', 'Hidrandina'),
    (r'\bELECTROCENTRO\b', 'Electrocentro'),
    (r'\bELECTRO ORIENTE\b|\bELOR\b', 'Electro Oriente'),
    (r'\bELECTRO UCAYALI\b', 'Electro Ucayali'),
    (r'\bELECTROSUR\b', 'Electrosur'),
    (r'\bSOCIEDAD ELECTRICA DEL SUR OESTE\b|\bSEAL\b', 'SEAL'),
    (r'\bELECTRO PUNO\b', 'Electro Puno'),
    (r'\bELECTRO SUR ESTE\b|\bELSE\b', 'Electro Sur Este'),
    (r'\bELECTRIFICACION RURAL\b|\bDGER\b', 'DGER - MINEM'),
]

EXCLUDE_WORDS = (
    'LIMPIEZA', 'MENSAJERIA', 'VIGILANCIA', 'RECLAMOS', 'TRANSPORTE DE BIENES',
    'SEGUROS', 'ALIMENTARIOS', 'DISPOSITIVOS MEDICOS', 'MEDICAMENTOS', 'TELEFONIA',
    'AUDITORIA FINANCIERA', 'ASESORES', 'CONTABILIDAD', 'COBRANZA', 'PLAN DE INVERSIONES',
)

OLD_YEARS_RE = re.compile(r'-(201\d|202[0-2])-')

WORKS_KEYWORDS = (
    'ELECTRIFICACION RURAL', 'REDES DE DISTRIBUCION', 'RED PRIMARIA',
    'RED SECUNDARIA', 'MEDIA TENSION', 'SUBESTACION', 'ALUMBRADO',
)

CURATED_DGER_PROSPECTS = [
    {
        'codigo_obra': '014-2025-MINEM/DGER',
        'nombre_obra': 'Ampliación de Redes de Distribución en la Zona Norte – Departamento de Puno',
        'concesionaria': 'DGER - MINEM',
        'contratista': 'Consorcio Puno Norte',
        'ruc_contratista': '20614081865',
        'avance_fisico_pct': 0,
        'contacto_nombre': 'Carlos Alberto Yturry Mamani (Rep. Común)',
        'telefono': '+51 951 926 200',
        'correo': 'consipa@sipacontratistas.com',
        'notas': (
            'LP 0008-2024-MINEM/DGER · S/ 169.29M · 810 días · 552 loc.\n'
            '[CONSORCIADO] Sipa Contratistas Generales S.R.L. | Tel: +51 951 926 200 / (051) 200-078 | Correo: consipa@sipacontratistas.com | Web: sipacontratistas.com\n'
            '[CONSORCIADO] Energoret S.A.C. | Tel: +51 (1) 702-2566 | Correo: informes@energoret.com | Web: https://energoret.com\n'
            '[CONSORCIADO] BBTI S.A.C. | Tel: +51 987 816 464 / +51 939 960 544 / +51 996 492 003 | Correo: ventas@bbti.com.pe / gerencia.comercial@bbti.com.pe | Web: https://www.bbti.com.pe\n'
            '[CONSORCIADO] Obritec S.A.C. | Tel: +51 985 935 585 / (01) 436-3919 | Correo: hebermascco@gmail.com'
        ),
        'fuente': 'DGER-MINEM',
    },
    {
        'codigo_obra': '028-2025-MINEM/DGER',
        'nombre_obra': 'Saldo de obra: Instalación del SER cuencas de los ríos Cenepa, Comaina, Numpatkay y Santiago (Amazonas)',
        'concesionaria': 'DGER - MINEM',
        'contratista': 'Consorcio Cenepa Asociados',
        'ruc_contratista': '20614477491',
        'avance_fisico_pct': 0,
        'contacto_nombre': '',
        'notas': 'Domicilio: Calle Condamine 365, Iquitos · Sup: Consorcio Amazonas',
        'fuente': 'DGER-MINEM',
    },
    {
        'codigo_obra': '042-2025-MINEM/DGER',
        'nombre_obra': 'Creación del servicio de suministro eléctrico domiciliario rural en 11 unidades productoras (Madre de Dios)',
        'concesionaria': 'DGER - MINEM',
        'contratista': 'Consorcio Eléctrico Madre de Dios',
        'ruc_contratista': '',
        'avance_fisico_pct': 0,
        'contacto_nombre': '',
        'notas': 'LP 0006-2025-MINEM/DGER · S/ 112.43M · 630 días · Sup: Consorcio Rubelec - Sering',
        'fuente': 'DGER-MINEM',
    },
]


def _detect_concesionaria(buyer_name, blob):
    for pattern, label in BUYER_MAP:
        if re.search(pattern, buyer_name):
            return label
    if any(k in blob for k in WORKS_KEYWORDS):
        return 'Otra / Electrificación'
    return None


def _extract_supplier(rel):
    for award in rel.get('awards') or []:
        suppliers = award.get('suppliers') or []
        if suppliers:
            s = suppliers[0]
            ruc = ''
            sid = s.get('id', '')
            if sid.startswith('PE-RUC-'):
                ruc = sid.replace('PE-RUC-', '')
            return s.get('name', '').strip(), ruc
    for party in rel.get('parties') or []:
        if 'supplier' in (party.get('roles') or []):
            ruc = (party.get('identifier') or {}).get('id', '')
            name = (party.get('name') or '').strip()
            if name:
                return name, ruc
    return '', ''


def fetch_oece_prospects(pages=50):
    def _get(page):
        url = OECE_RELEASES_URL.format(page=page)
        req = urllib.request.Request(
            url,
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': 'application/json',
            },
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode('utf-8')).get('releases', [])

    found = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        for rels in ex.map(_get, range(1, pages + 1)):
            for r in rels:
                buyer = ((r.get('buyer') or {}).get('name') or '').upper()
                tender = r.get('tender') or {}
                title = (tender.get('title') or '').strip()
                desc = (tender.get('description') or '').strip()
                cat = (tender.get('mainProcurementCategory') or '').lower()
                blob = f'{buyer} {title} {desc}'.upper()

                if OLD_YEARS_RE.search(title):
                    continue
                if any(ex_w in blob for ex_w in EXCLUDE_WORDS):
                    continue

                conc = _detect_concesionaria(buyer, blob)
                if not conc:
                    continue
                if conc == 'Otra / Electrificación' and cat != 'works':
                    continue

                contratista, ruc = _extract_supplier(r)
                if not contratista:
                    continue
                status = tender.get('status', '')
                date_str = (r.get('date') or '')[:10]
                codigo = title or r.get('ocid', '')
                if not codigo:
                    continue

                found.append({
                    'codigo_obra': codigo[:120],
                    'nombre_obra': (desc or title)[:500],
                    'concesionaria': conc,
                    'contratista': contratista[:250],
                    'ruc_contratista': ruc[:20],
                    'avance_fisico_pct': 0,
                    'contacto_nombre': '',
                    'notas': f'OCID: {r.get("ocid", "")} · Estado SEACE: {status} · Fecha: {date_str}',
                    'fuente': 'OECE-OCDS',
                })
    return found


def _sb_request(path, method='GET', body=None, token=None, api_key=None):
    key = api_key or SUPABASE_ANON_KEY
    auth = token or key
    headers = {
        'apikey': key,
        'Authorization': f'Bearer {auth}',
        'Content-Type': 'application/json',
    }
    if method in ('POST', 'PATCH'):
        headers['Prefer'] = 'return=minimal'
    data = json.dumps(body).encode('utf-8') if body is not None else None
    req = urllib.request.Request(f'{SUPABASE_URL}/rest/v1/{path}', data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=20) as resp:
        raw = resp.read().decode('utf-8')
        return json.loads(raw) if raw else None


def sync_all(token=None, api_key=None, pages=15):
    existing_rows = _sb_request(
        'prospectos_seace?select=id,codigo_obra,nombre_obra,contratista,ruc_contratista,telefono,correo,notas',
        method='GET',
        token=token,
        api_key=api_key,
    ) or []

    by_code = {row['codigo_obra']: row for row in existing_rows if row.get('codigo_obra')}

    oece_warning = None
    try:
        oece_items = fetch_oece_prospects(pages=pages)
    except Exception as exc:
        oece_items = []
        oece_warning = f'OECE no accesible desde este servidor ({exc})'

    candidates = list(CURATED_DGER_PROSPECTS) + oece_items
    # Deduplicate in-batch by codigo_obra
    unique_candidates = {}
    for c in candidates:
        unique_candidates[c['codigo_obra']] = c

    inserted = 0
    updated = 0
    skipped = 0
    now_iso = datetime.now(timezone.utc).isoformat()

    for code, item in unique_candidates.items():
        prev = by_code.get(code)
        if not prev:
            payload = dict(item)
            payload['estado'] = 'por_contactar'
            payload['updated_at'] = now_iso
            _sb_request('prospectos_seace', method='POST', body=payload, token=token, api_key=api_key)
            inserted += 1
        else:
            new_tel = item.get('telefono', '')
            new_mail = item.get('correo', '')
            need_tel = bool(new_tel and not (prev.get('telefono') or '').strip())
            need_mail = bool(new_mail and not (prev.get('correo') or '').strip())
            changed = (
                (prev.get('nombre_obra') or '') != item['nombre_obra']
                or (prev.get('contratista') or '') != item['contratista']
                or (prev.get('ruc_contratista') or '') != item['ruc_contratista']
                or (prev.get('notas') or '') != item['notas']
                or need_tel
                or need_mail
            )
            if not changed:
                skipped += 1
            else:
                patch = {
                    'nombre_obra': item['nombre_obra'],
                    'contratista': item['contratista'],
                    'ruc_contratista': item['ruc_contratista'],
                    'notas': item['notas'],
                    'fuente': item['fuente'],
                    'updated_at': now_iso,
                }
                if need_tel:
                    patch['telefono'] = new_tel
                if need_mail:
                    patch['correo'] = new_mail
                q_code = urllib.parse.quote(code, safe='')
                _sb_request(f'prospectos_seace?codigo_obra=eq.{q_code}', method='PATCH', body=patch, token=token, api_key=api_key)
                updated += 1

    res = {'inserted': inserted, 'updated': updated, 'skipped': skipped, 'scanned': len(unique_candidates)}
    if oece_warning:
        res['warning'] = oece_warning
    return res


if __name__ == '__main__':
    service_key = os.environ.get('SUPABASE_SERVICE_ROLE_KEY')
    if not service_key:
        raise SystemExit('Falta SUPABASE_SERVICE_ROLE_KEY en variables de entorno.')
    pages = int(os.environ.get('SYNC_PAGES', '15'))
    summary = sync_all(token=service_key, api_key=service_key, pages=pages)
    print(json.dumps(summary, ensure_ascii=False))
