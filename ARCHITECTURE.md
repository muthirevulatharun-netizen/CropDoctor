# AgriVision AI — System Architecture

## Overview

AgriVision AI follows a **three-tier architecture** with a Flask backend serving Jinja2 templates and REST APIs, a TensorFlow-based ML inference layer, and SQLite for persistent storage.

```
┌─────────────────────────────────────────────────────────────┐
│                     CLIENT (Browser)                        │
│  HTML5 + CSS3 + JavaScript + Chart.js + Font Awesome       │
└──────────────────────────┬──────────────────────────────────┘
                           │ HTTP / REST API
┌──────────────────────────▼──────────────────────────────────┐
│                   FLASK APPLICATION (app.py)                 │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌───────────┐ │
│  │  Routes  │  │   Auth   │  │  Upload  │  │  Reports   │ │
│  │ (Pages)  │  │ (Session)│  │ Handler  │  │ Generator  │ │
│  └──────────┘  └──────────┘  └──────────┘  └───────────┘ │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌───────────┐ │
│  │ REST API │  │ Weather  │  │  Logger  │  │  Admin    │ │
│  │Endpoints │  │   API    │  │  System  │  │  Panel    │ │
│  └──────────┘  └──────────┘  └──────────┘  └───────────┘ │
└──────────┬──────────────────────┬───────────────────────────┘
           │                      │
┌──────────▼──────────┐  ┌───────▼───────────────────────────┐
│   SQLite Database   │  │     ML INFERENCE LAYER             │
│  ┌───────────────┐  │  │  ┌────────────┐  ┌─────────────┐  │
│  │    users      │  │  │  │ CNN Model  │  │  Fallback   │  │
│  │  predictions  │  │  │  │ (Keras)    │  │  Predictor  │  │
│  │ farming_tips  │  │  │  └────────────┘  └─────────────┘  │
│  │  system_logs  │  │  │  ┌────────────────────────────┐  │
│  └───────────────┘  │  │  │   Disease Info Database      │  │
└─────────────────────┘  │  └────────────────────────────┘  │
                           └───────────────────────────────────┘
```

---

## Component Details

### 1. Frontend Layer

| Component        | File(s)                    | Purpose                          |
|------------------|----------------------------|----------------------------------|
| Base Template    | `templates/base.html`      | Layout, nav, theme toggle        |
| Landing Page     | `templates/index.html`     | Hero, features, about, contact   |
| Detection UI     | `templates/detect.html`    | Upload, drag-drop, camera        |
| Dashboard        | `templates/dashboard.html` | Stats, charts, weather           |
| Main Styles      | `static/css/style.css`     | Global styles, dark mode         |
| Dashboard Styles | `static/css/dashboard.css` | Dashboard-specific styles        |
| Detection JS     | `static/js/detection.js`   | Upload, camera, preview logic    |
| Dashboard JS     | `static/js/dashboard.js`   | Chart.js visualizations          |

**Design Patterns:**
- CSS custom properties for theming (light/dark)
- Intersection Observer for scroll animations
- Progressive enhancement (works without JS for forms)

### 2. Backend Layer (Flask)

| Module              | File                    | Responsibility                    |
|---------------------|-------------------------|-----------------------------------|
| Application         | `app.py`                | Routes, API endpoints, error handlers |
| Configuration       | `config.py`             | Environment-based settings        |
| Authentication      | `utils/auth.py`         | Login, registration, decorators   |
| Validation          | `utils/validators.py`   | File upload, input sanitization   |
| Weather             | `utils/weather_api.py`  | OpenWeatherMap integration        |
| Reports             | `utils/report_generator.py` | PDF and CSV generation        |
| Logging             | `utils/logger.py`       | File + console logging            |

**Request Flow (Prediction):**
```
User uploads image → validators.save_uploaded_image()
    → predictor.predict() → disease_data.get_disease_info()
    → weather_api.get_weather_recommendations()
    → Save to predictions table → Return result page
```

### 3. AI/ML Layer

| Module              | File                    | Responsibility                    |
|---------------------|-------------------------|-----------------------------------|
| CNN Architecture    | `models/cnn_model.py`   | Custom CNN + MobileNetV2 transfer |
| Predictor           | `models/predictor.py`   | Model loading, inference, fallback |
| Training Script     | `models/train_model.py` | PlantVillage dataset training     |
| Disease Database    | `models/disease_data.py`| Disease info, severity, recommendations |

**CNN Architecture:**
```
Input (224×224×3)
  → Conv2D(32) → Conv2D(32) → MaxPool → Dropout(0.25)
  → Conv2D(64) → Conv2D(64) → MaxPool → Dropout(0.25)
  → Conv2D(128) → Conv2D(128) → MaxPool → Dropout(0.25)
  → Conv2D(256) → Conv2D(256) → MaxPool → Dropout(0.25)
  → Flatten → Dense(512) → Dropout(0.5) → Dense(256) → Softmax(N)
```

**Fallback Predictor:**
When no trained model exists, the system analyzes image color histograms (green/brown/yellow ratios) and texture variance to score diseases from the crop-specific database.

### 4. Database Layer (SQLite)

**Schema:**

```sql
users (id, username, email, password_hash, full_name, phone, location, role, created_at)
predictions (id, user_id, image_path, crop_type, disease_name, confidence, severity, top_predictions, weather_data, recommendations, created_at)
farming_tips (id, crop_type, title, content, category, created_at)
system_logs (id, user_id, action, details, ip_address, created_at)
```

**Relationships:**
- `predictions.user_id` → `users.id` (CASCADE DELETE)
- `system_logs.user_id` → `users.id` (nullable)

---

## Security Architecture

```
┌─────────────────────────────────────────┐
│            Security Layers               │
├─────────────────────────────────────────┤
│ 1. Input Validation & Sanitization      │
│ 2. Password Hashing (PBKDF2-SHA256)     │
│ 3. Session Management (Flask sessions)    │
│ 4. Role-Based Access Control (RBAC)     │
│ 5. Secure File Upload (type, size, PIL)  │
│ 6. SQL Injection Prevention (params)    │
│ 7. XSS Prevention (Jinja2 auto-escape)  │
└─────────────────────────────────────────┘
```

---

## Deployment Architecture

### Production (Render / Railway)

```
Internet → Load Balancer → Gunicorn (2 workers) → Flask App
                              ├── SQLite (persistent disk)
                              ├── uploads/ (persistent disk)
                              └── models/crop_disease_model.keras
```

### Environment Configuration

| Environment | SECRET_KEY | WEATHER_API_KEY | Debug |
|-------------|------------|-----------------|-------|
| Development | Default    | Optional        | True  |
| Production  | Random     | Required        | False |

---

## Scalability Considerations

| Current            | Future Enhancement                |
|--------------------|-----------------------------------|
| SQLite             | PostgreSQL for multi-instance     |
| Local file storage | AWS S3 / Cloudinary for uploads   |
| Synchronous predict| Celery task queue for ML inference|
| Single server      | Docker + Kubernetes orchestration |
| Session cookies    | JWT tokens for API clients        |

---

## Data Flow Diagram

```
┌──────┐    Upload     ┌───────┐   Preprocess   ┌─────────┐
│ User │──────────────▶│ Flask │───────────────▶│   CNN   │
└──────┘               └───┬───┘                └────┬────┘
                           │                         │
                           │  Save prediction        │ Top-3 results
                           ▼                         ▼
                      ┌─────────┐              ┌───────────┐
                      │ SQLite  │              │  Disease  │
                      │   DB    │              │  Info DB  │
                      └────┬────┘              └─────┬─────┘
                           │                         │
                           └────────┬────────────────┘
                                    ▼
                              ┌───────────┐
                              │  Result   │
                              │  Page /   │
                              │  PDF Rep  │
                              └───────────┘
```

---

## API Design Principles

- **RESTful** endpoints with JSON responses
- **Session-based auth** for web, extensible to JWT
- **Consistent error format**: `{ "error": "message" }`
- **HTTP status codes**: 200, 201, 400, 401, 403, 404, 409, 500
- **File uploads** via multipart/form-data

---

*AgriVision AI Architecture Document — v1.0*
