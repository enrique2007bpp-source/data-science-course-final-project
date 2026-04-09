# ⚽ FIFA Sales Intelligence — Data Science Study

> Análisis exhaustivo de 33 años de ventas de la saga FIFA (1993–2026) con predicción de ventas para FIFA 27 usando técnicas de Machine Learning y simulación Monte Carlo.

![Dashboard](assets/charts/00_dashboard.png)

---

## 📊 Predicciones FIFA 27 (Septiembre 2026)

| Ventana | Predicción | Rango (80% CI) |
|---------|-----------|----------------|
| **Pre-orders** | 3.37M | 2.86M – 3.97M |
| **Día 1** | **3.47M** | **2.95M – 4.09M** |
| **Semana 1** | 13.88M | 11.8M – 16.4M |
| **Mes 1** | 43.76M | 37.2M – 51.6M |
| **Año 1** | 61.31M | 52.1M – 72.4M |

---

## 🔬 Stack Tecnológico

| Tecnología | Uso |
|-----------|-----|
| **Python** (pandas, matplotlib, scipy, sklearn) | ETL, visualizaciones, modelo predictivo |
| **SQL** (MySQL) | Esquema relacional, 8 queries analíticas con window functions |
| **C++17** → WebAssembly | Motor de regresión y Monte Carlo de alta performance |
| **JavaScript** + Chart.js | Gráficos interactivos, Monte Carlo en tiempo real |
| **HTML5 / CSS3** | Dashboard completo, diseño responsive |

---

## 📁 Estructura del Proyecto

```
fifa-analysis/
├── index.html              # Dashboard principal
├── assets/
│   └── charts/             # 9 gráficos PNG + SVG generados con Python
├── src/
│   └── analysis.py         # Pipeline completo Python
├── sql/
│   └── fifa_database.sql   # Schema + datos + 8 queries analíticas
├── cpp/
│   └── fifa_predictor.cpp  # Motor C++ (compila a WASM con Emscripten)
└── data/
    └── prediction.json     # Predicciones exportadas
```

---

## 🚀 Cómo ejecutar

### Python (gráficos)
```bash
pip install pandas matplotlib scipy scikit-learn numpy seaborn
cd src && python3 analysis.py
```

### C++ standalone (test)
```bash
g++ -std=c++17 -O3 -o predictor cpp/fifa_predictor.cpp && ./predictor
```

### C++ → WebAssembly
```bash
em++ -O3 -std=c++17 cpp/fifa_predictor.cpp \
  -s WASM=1 \
  -s EXPORTED_FUNCTIONS='["_predict","_montecarlo","_free_result"]' \
  -s EXPORTED_RUNTIME_METHODS='["ccall","cwrap"]' \
  -o assets/fifa_predictor.js
```

### Ver el dashboard
Abre `index.html` en un navegador o usa Live Server en VS Code.

---

## 🧮 Metodología Predictiva

### Modelo Ensemble (3 componentes)

**1. Weighted Linear Regression (peso: 50%)**
- Los años recientes tienen peso cuadrático mayor
- Minimiza la influencia de datos históricos lejanos

**2. Ridge Polynomial Regression grado-2 (peso: 30%)**
- Captura la curvatura en el crecimiento
- Regularización L2 evita overfitting

**3. Exponential Smoothing (α=0.25, peso: 20%)**
- Suaviza la tendencia reciente
- α=0.25 = adaptación lenta, estabilidad alta

**Brand factor**: +4% por retorno de la marca "FIFA" desde EA FC

### Monte Carlo (100.000 simulaciones)
- Distribución normal con σ = 12% del valor base
- Componente fat-tail (5% de sim. con ×1.9 volatilidad)
- Seed fijo (42) para reproducibilidad

---

## 📈 Hallazgos Clave

1. **×48.75 crecimiento** en ventas Day-1 entre 1993 y 2022 (CAGR ~13.2%)
2. **FIFA→EA FC causó -5.1%** en ventas de lanzamiento — la marca valía ~4-6%
3. **LatAm creció +260%** en participación de mercado (del 10% al 36%)
4. **Punto de inflexión digital**: FIFA 22 (2021) — primera vez >50% digital
5. **Correlación Metacritic/ventas**: r=0.38 — la marca supera a la calidad
6. **Saga total estimada**: ~1.27 Billion de unidades, ~$82.5B en revenue

---

## 🤔 Preguntas de Investigación

- ¿Cómo influye el rating de la portada en las ventas del primer día?
- ¿La pandemia COVID-19 aceleró la adopción digital más allá de la tendencia?
- ¿Qué mercado emergente tiene mayor potencial para FIFA 27?
- ¿Hay estacionalidad en el ratio preorder→day1?
- ¿El lanzamiento simultáneo en múltiples plataformas impacta el day-1?

---

## 📄 Licencia

MIT — libre para uso educativo y portfolio.

---

*Datos basados en estimaciones públicas, reportes de EA, VGChartz y análisis de industria. No afiliado con EA Sports.*
