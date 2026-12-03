# Ensayo de exposición de FinanZen

Ejecuciones del 3 de diciembre de 2026, America/Lima.
El [guion completo](../../entrega/Guion-Exposicion-FinanZen-Sin-C4.pdf),
su [versión editable](../../entrega/Guion-Exposicion-FinanZen-Sin-C4.docx) y
la [tarjeta de apoyo](../../entrega/Tarjeta-Exposicion-FinanZen.txt) cubren
la presentación, tecnología, artefactos, código, pruebas, sprints y cloud.

| Demostración | Entorno | Resultado del ensayo |
| --- | --- | --- |
| QA-04 Integridad | Azure público | [100 lecturas y 100 reenvíos](integridad.json) mantienen 100 registros y 150 kWh; no crean movimientos financieros. |
| QA-03 Disponibilidad | Docker local `finanzen-expo`, puerto 18080 | [Cinco intentos fallidos, Kafka DLQ y recuperación](disponibilidad.json): el gasto se conserva y la misma alerta termina delivered después de retry explícito. |
| QA-05 Modificabilidad | Azure público | [Dos formatos externos](adaptadores.json), simulator y meter_v1, producen el contrato canónico 1.5 kWh sin cambios en Financial Records o Budget. |
| Outbox | Docker local `finanzen-expo`, puerto 18080 | [Kafka detenido y recuperado](outbox.json): HTTP 201 con evento pendiente; al recuperar Kafka el presupuesto llega a 90 y la alerta a delivered. |
| Pytest | Proceso de pruebas local | [41 aprobadas y 3 omitidas de PostgreSQL](pytest.xml); la ejecución demostrada utiliza SQLite. |
| Gherkin | Proceso de pruebas local | [Seis escenarios y 29 pasos aprobados](bdd). |
| Postman/Newman | Azure público | [17 solicitudes y 17 aserciones aprobadas](resumen-ensayo.json). |

La prueba de QA-03 ejecuta el proveedor in-app en modo de falla controlada. La
recuperación medida corresponde a una alerta del ensayo; no es una medición
estadística de un porcentaje de entregas. La demostración de QA-05 utiliza dos
adaptadores existentes y señala dónde se extendería el servicio para otro formato.

Desde `back`, `scripts/EXPO-Iniciar.cmd` prepara el proyecto Docker aislado y
abre las ventanas. `scripts/EXPO-Pruebas.cmd` muestra el menú de ejecución.
Las fallas afectan únicamente a `finanzen-expo`; los recursos de Azure y el
stack local original permanecen separados.

[Cuenta sintética de respaldo](respaldo.json): `expo-respaldo-713bcc3f`, periodo
diciembre de 2026. Contiene ingreso 1000, gasto 90, balance 910, presupuesto
al 90 %, una alerta delivered y un dispositivo con 1.5 kWh.

El tablero Trello abierto corresponde al Sprint 1. Los Sprints 2 y 3 se explican
con sus archivos, commits y pruebas reales; no se atribuye a ese tablero su
seguimiento histórico. Las [capturas de despliegue](../cloud-azure/README.md)
complementan las demostraciones cuando se consulta la evidencia guardada.
