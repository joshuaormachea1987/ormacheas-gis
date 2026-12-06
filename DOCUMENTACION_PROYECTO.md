# Documentación del Proyecto: Ormacheas Ingenieros — Soluciones GIS

> **Propósito de este documento:** Servir como guía técnica y hoja de ruta (*handoff*) para continuar el desarrollo, mantenimiento y estrategia comercial del proyecto dentro del **IDE de Antigravity local**, conectado a **GitHub** y desplegado en **Vercel**.

---

## 1. Objetivo del Proyecto
Posicionar comercialmente a **Ormacheas Ingenieros — Soluciones GIS** (sede en **Piura, Perú**, atención presencial y remota a nivel nacional) para captar de forma directa y recurrente a **empresas contratistas del rubro eléctrico y de telecomunicaciones** que requieren servicios especializados de graficación, actualización y supervisión en **GE Smallworld Electric Office / PNI**.

* **Mercado objetivo principal (GE Smallworld Electric Office):** Contratistas de electrificación rural y redes MT/BT que ejecutan obras para el **Grupo Distriluz** (**ENOSA, ENSA, Hidrandina, Electrocentro**), **Electro Oriente, Electro Ucayali, Electrosur, SEAL, Electro Dunas, Pluz Energía** y la **DGER - MINEM**.
* **Mercado objetivo secundario (Entornos GIS Estándar — QGIS / ArcGIS / GDB / CAD):** Contratistas de obras eléctricas en concesionarias sin Smallworld (**Electro Puno, Electro Sur Este - ELSE, ADINELSA** y proyectos privados MT/BT) aprovechando el flujo de depuración en **QGIS, AutoCAD, Python, SQL y Excel**.
* **Diferenciador técnico:** Cero graficaciones a ciegas; georreferenciación al milímetro combinando **GE Smallworld, QGIS, AutoCAD, MapInfo, Excel, Power Query, Python, SQL, Google Earth y Google Maps**.
* **Respaldo comprobado:** `+2,100` localidades graficadas y `+6` años de experiencia (proyectos ejecutados con **PACOSA S.A.C., Consorcio GUVI, Megacables S.A.C. y Servicios Técnicos Zorritos S.R.L.**).
* **Contacto comercial:** WhatsApp `+51 968 111 592` · Correo `jormachea1990@hotmail.com` · RUC `10441821170`.

---

## 2. Arquitectura Técnica Implementada

### A. Frontend y Despliegue (`GitHub` → `Vercel`)
* **Repositorio:** `https://github.com/joshuaormachea1987/ormacheas-gis` (rama `main`).
* **Despliegue:** Cada `git push` a `main` dispara un despliegue automático en **Vercel**, configurado mediante `vercel.json` (`"outputDirectory": "web"`).
* **Archivos en `web/`:**
  * `web/index.html` — **Landing Page y Portafolio Público B2B:**
    * Pasarela superior interactiva con 4 imágenes del rubro en orden: `1` (Topología GIS MT/BT) → `2` (Planta Externa & Precisión UTM) → `3` (Impacto Social en zonas rurales) → `4` (Electrificación Rural & SED).
    * Hero en tema claro corporativo con KPIs (`+2,100` localidades, `+6` años, `100%` aprobación GIS, `<24h` cotización).
    * Sección **Nuestros Clientes y Concesionarias** con logos reales de **ENOSA, ENSA, Hidrandina y Electrocentro**.
    * Sección **Tecnologías Utilizadas** (QGIS, AutoCAD, MapInfo, Excel, Power Query, Python, SQL, Google Earth, Google Maps, GE Smallworld).
    * Galería **Evidencia Real en GE Smallworld** con Lightbox interactivo (`Imagen8`, `Imagen13` e `Imagen15`).
    * Sección **Proyectos Ejecutados** (incluyendo Electrocentro Huánuco 333 localidades, Consorcio GUVI, Zorritos, Megacables, PACOSA Ayabaca 323 localidades y Cajamarca 450 localidades).
    * Cotizador rápido conectado directo a WhatsApp (`+51 968 111 592`).
  * `web/admin.html` — **Centro de Control Administrativo (Login Único):**
    * Accesible desde el enlace discreto `🔒 Acceso Administrativo` en el pie de página de `web/index.html`.
    * Protegido con **Supabase Auth** y sesión compartida en `sessionStorage` (`ormacheas_admin_token`), mostrando KPIs en vivo, últimas cotizaciones/solicitudes web, **Directorio Consolidado de Clientes** y accesos directos a `cotizador.html`, `tarifario.html` y `crm.html`.
  * `web/tarifario.html` — **Control Tarifario Operativo (Admin):**
    * Protegido con pantalla de login (`#authGate`) y sesión compartida; lee y actualiza en vivo `tarifario_gis` (RS, RP, LP).
  * `web/cotizador.html` — **Cotizador Ejecutivo A4 (PDF + BD + Historial Admin):**
    * Protegido íntegramente por inicio de sesión administrador (**Supabase Auth**) para mantener tarifas e historial ocultos al cliente.
    * Sincroniza tarifas en vivo desde `tarifario_gis`.
    * Permite ingresar metrados por **RS, RP y LP** (o modalidad Global), aplicar R.H. (`0%`) o Factura (`18% IGV`), recargo por depuración CAD/Excel, y guardar la cotización en `cotizaciones_gis`.
    * Incluye pestaña **Historial BD** para listar, filtrar, cambiar estado (`borrador / enviada / aprobada / rechazada`), ver monto referencial de solicitudes web y **Reabrir** cotizaciones en el editor.
    * Botón **Imprimir / Guardar PDF Ejecutivo** con estilos `@media print`.
  * `web/crm.html` — **Motor de Prospección B2B & CRM:**
    * Conectado a la tabla privada `prospectos_seace` (requiere login admin).
    * Incluye rutina de búsqueda en **INFOBRAS / SEACE / DGER / Claro** y generador automático de guiones para **WhatsApp, Correo y LinkedIn**.

### B. Base de Datos (`Supabase PostgreSQL`)
* **Project URL:** `https://proskulsagclvnmzkuyx.supabase.co`
* **Esquema SQL (`supabase_schema.sql`):**
  * `tarifario_gis`: Tarifario unitario precargado con 16 componentes (RS, RP, LP). Lectura pública (`anon`), edición solo `authenticated`.
  * `cotizaciones_gis`: Historial de cotizaciones emitidas y solicitudes. Inserción pública permitida; gestión completa para `authenticated`.
  * `prospectos_seace`: Cartera privada de obras detectadas en SEACE/INFOBRAS (`por_contactar`, `contactado`, `cotizado`, `cerrado`). Acceso exclusivo `authenticated`.

### C. Almacenamiento Privado (`Google Drive`)
* Los documentos legales, contables y archivos pesados (`Contratos/`, `Ordenes Servicio/`, `Recibos/`, `Informes/`, `Capturas/` originales y `Logos Empresas/`) se mantienen en `G:\Mi unidad\GIS`, **fuera** del repositorio público de GitHub.

---

## 3. Pasos Realizados Hasta Hoy
- [x] **Paso 1:** Diseño y construcción de la Landing Page B2B (`web/index.html`) con imágenes del rubro, pasarela ordenada, capturas reales prioritarias y logos oficiales de Distriluz.
- [x] **Paso 2:** Creación del **Tarifario Operativo** (`web/tarifario.html`) y **Cotizador Ejecutivo PDF** (`web/cotizador.html`) separados y sincronizados.
- [x] **Base de Datos:** Creación de esquema PostgreSQL en **Supabase**, carga inicial de precios y conexión en vivo mediante REST API y Supabase Auth.
- [x] **Paso 3 (Herramienta):** Creación del **CRM de Prospección** (`web/crm.html`) conectado a Supabase con guiones de contacto.
- [x] **Infraestructura:** Configuración de `vercel.json` y publicación del código en GitHub (`ormacheas-gis` → `https://ormacheas-gis.vercel.app/`).
- [x] **Prioridad 1 (Guiones y Carrusel):** URL pública `https://ormacheas-gis.vercel.app/` integrada en `web/crm.html` y `web/cotizador.html`; corrección de etiquetas de cierre en el carrusel principal de `web/index.html`.
- [x] **Prioridad 2 (Cotizador Público + Historial Admin):**
  * `web/index.html`: Selector de redes (`LP`, `RP`, `RS`) con desglose exacto de metrados y guardado automático en `cotizaciones_gis` (estado `borrador`) antes de abrir WhatsApp.
  * `web/cotizador.html`: Acceso administrativo completo con **Supabase Auth**, pestaña **Historial BD** (filtros, estado, monto referencial de leads web y botón **Reabrir**).

---

## 4. Pasos Pendientes (Para Continuar en el IDE Antigravity)

### Prioridad 1 — Verificación en Producción (Vercel)
1. Confirmar las rutas actualizadas en **Vercel** (`https://ormacheas-gis.vercel.app/`):
   * `/` (Carrusel + cotizador con selector `LP / RP / RS` y guardado en `cotizaciones_gis`)
   * `/tarifario.html` (Login admin + edición y guardado real en Supabase)
   * `/cotizador.html` (Login admin obligatorio + editor A4 + **Historial BD**)
   * `/crm.html` (Login admin + registro de prospectos en `prospectos_seace`)

### Prioridad 2 — Mejoras Funcionales Recomendadas en `web/`
1. **Logos de Contratistas y Claro:** Cuando se tengan los logos PNG/WebP de *PACOSA, Consorcio GUVI, Megacables, Servicios Técnicos Zorritos y Claro*, integrarlos en `web/index.html` dentro de la sección *Nuestros Clientes*.

### Prioridad 3 — Ejecución Comercial (Conseguir Primeros Clientes)
1. **Prospección semanal en INFOBRAS + SEACE + DGER:**
   * Filtrar obras de electrificación rural y redes MT/BT con **avance físico entre 75 % y 95 %** en zonas de ENOSA, ENSA, Hidrandina y Electrocentro.
   * Registrar las obras en `/crm.html` y contactar a residentes/gerentes usando los guiones de WhatsApp, Correo y LinkedIn.
2. **Mapeo Telecom (Claro PNI):** Identificar en LinkedIn a jefes de proyecto y supervisores de planta externa FTTH/HFC de contratistas homologadas de Claro.

### Prioridad 4 — Posicionamiento y Marketing Digital
1. **LinkedIn:** Optimizar perfil profesional/empresa de **Ormacheas Ingenieros**, agregar el enlace de Vercel y publicar 1–2 posts técnicos semanales (casos reales, errores comunes en *As-Built* para Smallworld).
2. **Dominio propio (Opcional):** Adquirir `ormacheasgis.com` o `ormacheasgis.pe` y conectarlo a Vercel.
3. **Pauta enfocada (cuando haya flujo):** Campaña de búsqueda en **Google Ads** con palabras clave exactas (*"servicio graficación Smallworld Perú"*, *"graficación GIS Distriluz"*).
