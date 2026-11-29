# Project Plan

**Status**: Integrated
**Created**: 2026-11-28
**Mode**: AUGMENT

---

## 1. Project Overview

**Goal**: Build a robust Spanish-language AquaLife dashboard in Streamlit that exposes assignment-focused MySQL and MongoDB analysis, preserves read-only behavior by default, permits only validated comment and product-price writes, and keeps setup SQL under manual review.

**App Type**: SPA + API

**API Login**: No

**Mode**: AUGMENT

**Deployment Plan**: No deployment plan found

---

## 2. Frontend — Streamlit

| Component | Technology |
|-----------|-----------|
| **Language** | Python |
| **Runtime** | CPython |
| **Framework** | Streamlit |
| **Package Manager** | pip |
| **Test Runner** | pytest |
| **Mocking Library** | unittest.mock |
| **Test Command** | python3 -m pytest |
| **Orchestration** | docker-compose |

The application will use Streamlit session state, parameterized database clients, and separate modules for MySQL queries, MongoDB species exploration, and narrowly permitted write operations. The implementation will remain local and will not add authentication.

---

## 3. Services Required

| Azure Service | Role in App | Environment Variable | Default Value (Local) | Classification |
|---------------|------------|---------------------|----------------------|----------------|
| MySQL | Existing AquaLife relational schema, prior-task queries, procedure analysis, conversations, comments, and price operations | MYSQL_URL | mysql+pymysql://aqualife_user:aqualife_pass@127.0.0.1:3306/AquaLife | Essential |
| MongoDB | Species exploration for AquaLifeDocs.especies | MONGODB_URL | mongodb://admin:password@127.0.0.1:27017/AquaLifeDocs?authSource=admin | Essential |
| No Azure services | The confirmed dashboard is a local Streamlit application and requires no Azure hosting or managed data services | — | — | — |

### Essential vs Enhancement Classification

| Type | Definition | Failure Behavior | Examples |
|------|-----------|-----------------|---------|
| **Essential** | Request cannot succeed without this service | Show a visible connection error and prevent dependent operations | MySQL, MongoDB |
| **Enhancement** | Request can succeed with degraded output | Catch error, use fallback, log warning | Charts can fall back to tables |

---

## 4. Prerequisites

### Run

| Tool | Service(s) | Installed | Version |
|------|-----------|-----------|---------|
| Python | aqualife-streamlit | ✅ | 3.14.9 |
| pip | aqualife-streamlit | ❓ | Unknown |
| Streamlit | aqualife-streamlit | ❓ | Unknown |
| pytest | aqualife-streamlit | ❓ | Unknown |
| Docker | MySQL and MongoDB | ✅ | Unknown |
| Docker Compose | MySQL and MongoDB | ✅ | v5.5.1 |

### Debug

| Tool | Service(s) | Installed | Version |
|------|-----------|-----------|---------|
| Docker | MySQL and MongoDB | ✅ | Unknown |
| Docker Compose | MySQL and MongoDB | ✅ | v5.5.1 |
| ms-python.python | aqualife-streamlit | ❓ | Unknown |

---

## 5. Design System & UI

**Component Library**: Streamlit-native components
**Style Direction**: Clean, ocean-inspired assignment dashboard with clear task separation, compact metrics, scannable tables, and restrained status feedback.
**Typography**: Segoe UI, system-ui

### Color Palette

| Token | Hex | Usage |
|-------|-----|-------|
| `primary` | `#0077B6` | Primary actions, active sections, links, and data highlights |
| `accent`  | `#00A8A8` | Species categories, selected filters, and secondary emphasis |
| `surface` | `#F4F9FC` | Page background and softly elevated panels |
| `text`    | `#16324F` | Headings and table text |
| `muted`   | `#64748B` | Captions, timestamps, and helper text |
| `border`  | `#D7E4EC` | Table dividers, input borders, and card boundaries |

### Pages

| Page | Route | Purpose | Layout |
|------|-------|---------|--------|
| Consultas anteriores | `/consultas-anteriores` | Run the approved normalized Q3 query allowlist and display read-only results | header, tabs, table, actions |
| Perfil y actividad | `/perfil-actividad` | Analyze one user profile and inclusive-date event activity | header, form, grid, table |
| Conversaciones | `/conversaciones` | Browse hierarchical Q4 threads and create a validated comment | header, split, table, form, actions |
| Especies | `/especies` | Filter and inspect MongoDB species documents | header, form, grid, split |
| Productos | `/productos` | Update one product price and review trigger-produced audit history | header, table, form, action-bar |

### Sample Content

Consultas anteriores — prior-task query:
| Consulta | Resultado esperado | Estado |
| Ej3_a_.sql | Compra, factura y comprador | Disponible |
| Eje_b_.sql | Ventas por producto | Disponible |
| consulta_d.sql | Usuarios y actividad | Disponible |

Perfil y actividad — user record:
| Usuario | IDU | Comprador | Vendedor |
| Ana Torres | 1 | 2 compras | 1 venta |
| Luis Vega | 2 | 1 compra | 3 ventas |

Conversaciones — conversation:
| Conversación | IDConv | Estado | Comentarios |
| Cuidado del guppy | 12 | activa | 4 |
| Alimentación de neon | 18 | cerrada | 2 |

Especies — document:
| Nombre común | Nombre científico | Categoría | Tanque mínimo |
| Neón Tetra | Paracheirodon innesi | Pez | 40 litros |
| Guppy | Poecilia reticulata | Pez | 40 litros |

Productos — price update:
| Producto | ID | Precio actual | Última auditoría |
| Alimento tropical | 7 | 18.50 | 2026-11-27 10:22 |
| Filtro interno | 9 | 42.00 | 2026-11-26 16:08 |

---

## 6. Project Structure

```text
Pregunta6/
├── app/
│   ├── app.py
│   ├── config.py
│   ├── db/
│   │   ├── mysql_client.py
│   │   ├── mongo_client.py
│   │   └── query_allowlist.py
│   ├── services/
│   │   ├── procedures.py
│   │   ├── conversations.py
│   │   ├── species.py
│   │   └── products.py
│   └── tests/
│       ├── test_parameter_validation.py
│       ├── test_query_allowlist.py
│       └── test_write_operations.py
└── Pregunta6.sql
```

---

## 7. Route Definitions

| # | Method | Path | Description | Request Body | Response Body | Status Codes |
|---|--------|------|-------------|-------------|--------------|-------------|
| 1 | GET | `/consultas-anteriores` | Display approved prior-task query results | Selected allowlist ID | Table and optional chart | 200, 422, 503 |
| 2 | GET | `/perfil-actividad` | Return user profile and procedure events | IDU and inclusive date range | Profile metrics and event rows | 200, 422, 404, 503 |
| 3 | GET | `/conversaciones` | Return conversations and hierarchical comments | Selected conversation ID | Conversation and nested comments | 200, 404, 503 |
| 4 | POST | `/conversaciones/comentarios` | Insert one validated comment | Conversation, parent, user, text | Inserted comment | 201, 422, 409, 503 |
| 5 | GET | `/especies` | Search and filter MongoDB species documents | Filters | Species records | 200, 422, 503 |
| 6 | GET | `/productos` | List products and audit history | Optional product ID | Products and audit rows | 200, 404, 503 |
| 7 | POST | `/productos/precio` | Transactionally update one product price | Product ID and new price | Updated price and audit row | 200, 422, 409, 503 |

---

## 8. Next Steps

1. Run **azure-project-scaffold** to execute this plan
2. Run **azure-project-integrate** to wire the app to live MySQL and MongoDB data and smoke-test its flows
3. Run **azure-debug-plan** → **azure-debug-generate** for Docker emulators and VS Code debugging
4. Run the **azure-deploy** agent only if an Azure deployment is later requested
