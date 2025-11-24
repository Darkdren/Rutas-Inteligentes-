CREATE TABLE rutas_dataset (
    id SERIAL PRIMARY KEY,
    region VARCHAR(100) NOT NULL,
    lat DOUBLE PRECISION,
    lon DOUBLE PRECISION,
    longitud_km DOUBLE PRECISION,
    tiempo_estimado_h DOUBLE PRECISION
);
