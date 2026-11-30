# Modelos de proceso · autoevaluación MoProSoft y CMMI, y comparación de modelos

Autoevaluación del proceso con el que construimos el Observatorio Antojo Colima de E0 a E3. Cada nivel se justifica con evidencia del repositorio; cuando falta evidencia, se baja el nivel y se anota la brecha. Es una **autoevaluación de un equipo de dos personas en un proyecto académico**, no una evaluación formal (que requeriría un evaluador acreditado y evidencia de varios proyectos).

## 1. MoProSoft (NMX-I-059-NYCE)

MoProSoft organiza los procesos en tres categorías que siguen la estructura de una organización (Alta Dirección, Gestión y Operación). La capacidad de cada proceso se evalúa con la escala de ISO/IEC 15504 (NMX-I-15504-NYCE): 0 incompleto, 1 realizado, 2 gestionado, 3 establecido, 4 predecible, 5 en optimización.

| Categoría | Proceso | Qué hacemos | Evidencia | Nivel | Brecha concreta |
|---|---|---|---|---|---|
| Alta Dirección | DIR.1 Gestión de Negocio | Objetivos del observatorio y para quién sirve | `calidad/objetivos.md`, `docs/E0` | 1 | No hay plan estratégico ni revisión de objetivos al cierre de cada etapa; los objetivos se escribieron en E0 y no se volvieron a medir |
| Gestión | GES.1 Gestión de Procesos | Proceso definido en el plan SQA (fases PSP, puerta de calidad, CI) | `calidad/plan_sqa.md`, `.github/workflows/` | 2 | No hay mediciones del proceso en sí (solo del producto) antes de E3; la retrospectiva PSP es la primera |
| Gestión | GES.2 Gestión de Proyectos | Reparto por entrega y fecha | ENTREGA de cada etapa | 1 | No hay cartera de proyectos ni seguimiento de avance contra plan; el plan vive en conversaciones |
| Gestión | GES.3 Gestión de Recursos | Roles (Quality Lead por etapa), entorno reproducible | `requirements.txt`, README | 1 | No hay plan de capacitación ni inventario de infraestructura (Actions, cron-job.org, Streamlit Cloud) con responsables |
| Gestión | GES.3.3 Conocimiento de la organización | Repositorio, relatorías, diccionario de datos, datasheet | `docs/`, `docs/E3/datasheet.md` | 2 | Las lecciones aprendidas están dispersas en relatorías; no hay una base de conocimiento única |
| Operación | OPE.1 Administración de Proyectos Específicos | Registro PSP de tiempo y defectos; estimaciones desde E3 | `calidad/tiempo-*.csv`, `calidad/estimaciones.csv` | 2 | Sin estimaciones de E0 a E2; sin registro formal de riesgos ni de cambios de alcance |
| Operación | OPE.2 Desarrollo y Mantenimiento de Software | Requisitos por rúbrica, diseño medallón, pruebas automáticas, CI, revisión por pares en PR | `tests/`, `ci.yml`, PR #21 y #22 | 2 | No hay matriz de trazabilidad requisito → prueba; la revisión de pares no deja lista de verificación escrita |

**Nivel global estimado:** MoProSoft nivel 1 (todos los procesos realizados), con OPE.1, OPE.2 y GES.1 ya en nivel 2. Para que la organización completa llegue a nivel 2 faltan sobre todo DIR.1, GES.2 y GES.3.

## 2. CMMI V3.0

En CMMI V3.0 (ISACA, 2023) cada área de práctica se evalúa en niveles de capacidad 0 a 3; la versión 3.0 añadió las áreas **Data Management (DM)** y **Data Quality (DQ)**, que son justo las que más tocan a un observatorio de datos.

| Área de práctica | Evidencia | Nivel | Brecha concreta |
|---|---|---|---|
| Data Quality (DQ) | Pandera en la puerta, cuarentena, ISO 25012 medido, observabilidad de 5 pilares | 2 | Los umbrales de calidad no salen de requisitos de los usuarios, los fijamos nosotros |
| Data Management (DM) | Medallón bronce/plata/oro, linaje SHA-256, diccionario, datasheet, dataset con licencia | 2 | Ya hay versionado semántico con notas de versión (v1.0.0 y v1.0.1), pero no hay política de retención de bronce |
| Configuration Management (CM) | git, ramas por persona, PR, etiquetas por entrega | 2 | Sin auditoría de configuración (qué versión exacta corre en Streamlit Cloud) |
| Verification and Validation (VV) | 69 pruebas, cobertura 86 %, CI, reproducibilidad | 2 | La validación con usuarios reales (taqueros) no se ha hecho |
| Peer Reviews (PR) | Revisión cruzada en los PR; auditoría cruzada en E3 | 1 | No hay lista de verificación ni se mide el rendimiento de la revisión de pares |
| Estimating (EST) | `calidad/estimaciones.csv` desde E3 | 1 | Sin datos históricos de E0 a E2; no hay método de estimación documentado |
| Planning (PLAN) / Monitor and Control (MC) | Plan por entrega, Quality Lead | 1 | No se compara avance real contra plan durante la etapa |
| Process Quality Assurance (PQA) | Autoauditorías E2 y E3, Quality Lead | 2 | El auditor es del mismo equipo hasta la auditoría cruzada |
| Causal Analysis and Resolution (CAR) | Retrospectiva PSP por fase y tipo de defecto | 1 | El análisis de causas se hizo una vez, al final; no hay acciones medidas en la siguiente etapa todavía |
| Managing Security Threats and Vulnerabilities (MST) | gitleaks, pip-audit, token como secreto de GitHub | 2 | No hay revisión periódica de dependencias fuera de la CI |
| Managing Performance and Measurement (MPM) | Fiabilidad, ISO 25010/25012, optimización medida | 2 | Las métricas no están ligadas a objetivos de negocio con metas por etapa |

**Nivel de madurez.** En CMMI, el nivel de madurez 2 exige todas las áreas de nivel 2 al menos en capacidad 2. Estimación (EST), Planeación y seguimiento (PLAN y MC) y Revisión de pares (PR) siguen en capacidad 1. Por eso el equipo está en **nivel de madurez 1 (Inicial)**, aunque las áreas propias de un observatorio de datos (DQ, DM, CM, VV) ya están en capacidad 2. Para llegar al nivel 2 basta con cerrar las tres brechas que siguen.

**Brechas prioritarias (las tres que más valor darían):**

1. **Estimación (EST):** seguir estimando cada tarea y estimar por analogía con las tareas reales de E3.
2. **Revisión de pares (PR):** lista de verificación escrita para cada PR y registro de los defectos que encuentra el revisor.
3. **Seguimiento (MC):** revisión de avance a la mitad de cada etapa contra las estimaciones.

## 3. Comparación de modelos

| | ISO 9001:2015 | MoProSoft (NMX-I-059) | SPICE · ISO/IEC 33000 | CMMI V3.0 | PSP / TSP |
|---|---|---|---|---|---|
| **Qué es** | Norma de sistema de gestión de calidad | Modelo de procesos para empresas de software | Marco para evaluar la capacidad de procesos | Modelo de mejora por áreas de práctica | Disciplina personal (PSP) y de equipo (TSP) |
| **Origen** | ISO (internacional) | México (UNAM, Secretaría de Economía, NYCE) | ISO/IEC (sucesora de ISO/IEC 15504) | ISACA / CMMI Institute (EE. UU.) | SEI, Carnegie Mellon (Watts Humphrey) |
| **A quién evalúa** | Organización de cualquier giro | Organización de software, sobre todo pequeña y mediana | Un proceso; se aplica sobre otro modelo de referencia | Organización o proyecto | Persona (PSP) y equipo (TSP) |
| **Niveles** | No tiene: se cumple o no se cumple | Capacidad 1 a 5 por proceso (escala 15504) | Capacidad 0 a 5 por proceso | Capacidad 0 a 3 por área; madurez 1 a 5 | No hay niveles; métricas personales |
| **Enfoque** | Procesos, riesgos, cliente y mejora continua | Tres categorías: Alta Dirección, Gestión, Operación | Atributos de proceso medidos con evidencia | Prácticas que se adoptan según el objetivo de negocio | Tiempo, tamaño, defectos y estimación |
| **Certificación** | Sí, por organismo certificador | Sí, en México (NYCE) | Evaluación formal; no es certificación de producto | Evaluación (appraisal) por evaluador autorizado | Certificación individual de desarrollador PSP |
| **Costo y tamaño adecuados** | Medio; para cualquier tamaño | Bajo; pensado para pymes mexicanas | Medio | Alto; organizaciones medianas y grandes | Bajo; desde una persona |
| **Qué tomamos en el proyecto** | Auditoría interna (9.2), información documentada (7.5), seguimiento y medición (9.1) | Esta autoevaluación y la estructura de procesos | La escala de capacidad para esta autoevaluación | DQ y DM para la capa de datos; brechas de EST, PR y MC | Registro de tiempo y defectos de cada uno desde E0; retrospectiva E3 |

**Por qué este equipo usa PSP + MoProSoft y no CMMI completo:** con dos personas y cuatro semanas, PSP da datos personales útiles con costo casi cero y MoProSoft está hecho para organizaciones pequeñas mexicanas. CMMI sirve como referencia de qué buenas prácticas faltan (sobre todo DQ y DM, que son el corazón del observatorio), pero una evaluación formal no tendría sentido a esta escala.
