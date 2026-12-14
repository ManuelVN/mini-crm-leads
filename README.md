# Mini-CRM API

> *"Es el motor por detrás: se conecta a un botón, formulario o pantalla de tu web para que todo lo que llegue quede guardado y ordenado automáticamente."*

Backend en FastAPI y PostgreSQL para registrar prospectos (`leads`) y llevar notas de seguimiento (`lead_notes`) de forma ordenada y persistente.

## Qué resuelve
* Centraliza interesados que llegan desde un formulario, botón o canal conectado.
* Guarda notas de seguimiento y actualiza la actividad de cada prospecto.
* Expone endpoints listos para integrarse con una página web, panel o automatización.

## Levantar en local
1. Asegúrate de tener `.env` configurado con `DATABASE_URL=postgresql://postgres:postgres@localhost:5432/mini_crm`.
2. Inicia el contenedor de base de datos y aplica el esquema:
   ```bash
   docker start mini-crm-pg
   docker exec -i mini-crm-pg psql -U postgres -d mini_crm < sql/init.sql
source .venv/Scripts/activate
uvicorn app.main:app --reload
