-- ============================================================================
-- Ormacheas Ingenieros - Soluciones GIS
-- Esquema PostgreSQL para Supabase (Tarifario, Cotizaciones y Prospectos)
-- ============================================================================

-- 1. Tabla de Tarifario Operativo
create table if not exists public.tarifario_gis (
  id bigint generated always as identity primary key,
  categoria text not null check (categoria in (
    'RED SECUNDARIA (RS)',
    'RED PRIMARIA (RP)',
    'LÍNEA PRIMARIA (LP)'
  )),
  componente text not null,
  unidad text not null default 'Und.',
  precio_unitario numeric(10, 2) not null check (precio_unitario >= 0),
  orden integer not null default 0,
  activo boolean not null default true,
  updated_at timestamptz not null default now()
);

-- 2. Tabla de Cotizaciones Emitidas y Solicitudes
create table if not exists public.cotizaciones_gis (
  id bigint generated always as identity primary key,
  numero text not null,
  cliente_empresa text not null,
  ruc text,
  atencion text,
  concesionaria text not null,
  obra text not null,
  modalidad text not null default 'unitario', -- 'unitario' | 'global'
  recargo_pct numeric(5, 2) not null default 0,
  descuento_pct numeric(5, 2) not null default 0,
  igv_pct numeric(5, 2) not null default 0,
  subtotal numeric(12, 2) not null default 0,
  total numeric(12, 2) not null default 0,
  plazo text,
  rondas text,
  forma_pago text,
  detalle_json jsonb not null default '[]'::jsonb,
  estado text not null default 'borrador', -- 'borrador' | 'enviada' | 'aprobada' | 'rechazada'
  created_at timestamptz not null default now()
);

-- 3. Tabla de Prospectos (SEACE / INFOBRAS / DGER / Telecom)
create table if not exists public.prospectos_seace (
  id bigint generated always as identity primary key,
  codigo_obra text,
  nombre_obra text not null,
  concesionaria text not null,
  contratista text not null,
  ruc_contratista text,
  avance_fisico_pct numeric(5, 2) default 0,
  contacto_nombre text,
  telefono text,
  correo text,
  estado text not null default 'por_contactar', -- 'por_contactar' | 'contactado' | 'cotizado' | 'cerrado'
  notas text,
  fuente text not null default 'manual',
  updated_at timestamptz not null default now(),
  created_at timestamptz not null default now()
);

create unique index if not exists prospectos_seace_codigo_obra_uidx
  on public.prospectos_seace (codigo_obra)
  where codigo_obra is not null;

-- ============================================================================
-- Seed inicial del Tarifario (basado en COTIZACION GIS 20250705)
-- ============================================================================
insert into public.tarifario_gis (categoria, componente, unidad, precio_unitario, orden) values
  ('RED SECUNDARIA (RS)', 'Poste', 'Und.', 0.35, 1),
  ('RED SECUNDARIA (RS)', 'Vano', 'Und.', 0.35, 2),
  ('RED SECUNDARIA (RS)', 'Luminaria', 'Und.', 0.35, 3),
  ('RED SECUNDARIA (RS)', 'Retenida', 'Und.', 0.35, 4),
  ('RED SECUNDARIA (RS)', 'PAT', 'Und.', 0.35, 5),

  ('RED PRIMARIA (RP)', 'Poste', 'Und.', 0.40, 6),
  ('RED PRIMARIA (RP)', 'Vano', 'Und.', 0.40, 7),
  ('RED PRIMARIA (RP)', 'Seccionamiento', 'Und.', 0.50, 8),
  ('RED PRIMARIA (RP)', 'SED (Subestación)', 'Und.', 1.00, 9),
  ('RED PRIMARIA (RP)', 'Circuito', 'Und.', 0.50, 10),
  ('RED PRIMARIA (RP)', 'Retenida', 'Und.', 0.40, 11),
  ('RED PRIMARIA (RP)', 'PAT', 'Und.', 0.40, 12),

  ('LÍNEA PRIMARIA (LP)', 'Poste', 'Und.', 0.60, 13),
  ('LÍNEA PRIMARIA (LP)', 'Vano', 'Und.', 0.60, 14),
  ('LÍNEA PRIMARIA (LP)', 'Retenida', 'Und.', 0.60, 15),
  ('LÍNEA PRIMARIA (LP)', 'PAT', 'Und.', 0.60, 16);

-- ============================================================================
-- Seguridad RLS (Row Level Security)
-- ============================================================================
alter table public.tarifario_gis enable row level security;
alter table public.cotizaciones_gis enable row level security;
alter table public.prospectos_seace enable row level security;

-- Lectura pública del tarifario activo (para cotizar desde la web)
create policy "Lectura publica de tarifario activo"
  on public.tarifario_gis for select
  to anon, authenticated
  using (activo = true);

-- Solo usuarios autenticados (Ormacheas Ingenieros) editan el tarifario
create policy "Admin gestiona tarifario"
  on public.tarifario_gis for all
  to authenticated
  using (true)
  with check (true);

-- Clientes web pueden registrar solicitudes de cotización; admin ve/edita todas
create policy "Clientes envian cotizacion"
  on public.cotizaciones_gis for insert
  to anon, authenticated
  with check (true);

create policy "Admin gestiona cotizaciones"
  on public.cotizaciones_gis for all
  to authenticated
  using (true)
  with check (true);

-- Solo admin gestiona la lista de prospectos SEACE/INFOBRAS
create policy "Admin gestiona prospectos"
  on public.prospectos_seace for all
  to authenticated
  using (true)
  with check (true);
