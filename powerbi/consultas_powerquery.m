// Consultas Power Query (M) del paquete Worlds Nexus.
// Generadas a partir de las cabeceras de powerbi/datos/*.csv (exportación de wn_gold).
// Uso: Inicio > Transformar datos > Nueva consulta > Consulta en blanco > Editor avanzado,
// una consulta por bloque, con el nombre indicado. Primero crea el parámetro RutaDatos.
// Cultura "en-US": los CSV usan punto decimal; con la configuración regional española
// Power BI leería 0.5 como 5 si no se fija la cultura al cambiar el tipo.

// ===== Parámetro: RutaDatos (Texto) =====
// Inicio > Administrar parámetros > Nuevo: Nombre RutaDatos, Tipo Texto,
// Valor actual: ruta absoluta de la carpeta powerbi\datos del repositorio, terminada en barra
// invertida (por ejemplo D:\proyectos\wolds-nexus-analytics\powerbi\datos\ ).

// ===== Consulta: fnCargarCsv (función) =====
(tabla as text, tipos as list) as table =>
let
    Origen = Csv.Document(
        File.Contents(RutaDatos & tabla & ".csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Cabeceras = Table.PromoteHeaders(Origen, [PromoteAllScalars = true]),
    Tipado = Table.TransformColumnTypes(Cabeceras, tipos, "en-US")
in
    Tipado

// ===== Consulta: dim_anio  (7 filas en la exportación) =====
let
    Tabla = fnCargarCsv("dim_anio", {
        {"anio", Int64.Type},
        {"num_equipos", Int64.Type},
        {"num_partidas", Int64.Type},
        {"num_campeones_distintos", Int64.Type}
    })
in
    Tabla

// ===== Consulta: dim_equipo  (43 filas en la exportación) =====
let
    Tabla = fnCargarCsv("dim_equipo", {
        {"sk_equipo", Int64.Type},
        {"equipo", type text},
        {"region", type text},
        {"primer_anio", Int64.Type},
        {"ultimo_anio", Int64.Type},
        {"num_participaciones", Int64.Type}
    })
in
    Tabla

// ===== Consulta: dim_campeon  (156 filas en la exportación) =====
let
    Tabla = fnCargarCsv("dim_campeon", {
        {"sk_campeon", Int64.Type},
        {"campeon", type text},
        {"primer_anio", Int64.Type},
        {"ultimo_anio", Int64.Type}
    })
in
    Tabla

// ===== Consulta: dim_rol  (6 filas en la exportación) =====
let
    Tabla = fnCargarCsv("dim_rol", {
        {"rol", type text},
        {"nombre_rol", type text},
        {"orden", Int64.Type}
    })
in
    Tabla

// ===== Consulta: fact_equipo_anio  (112 filas en la exportación) =====
let
    Tabla = fnCargarCsv("fact_equipo_anio", {
        {"anio", Int64.Type},
        {"sk_equipo", Int64.Type},
        {"partidas", Int64.Type},
        {"victorias", Int64.Type},
        {"derrotas", Int64.Type},
        {"duracion_media_min", type number},
        {"kills", Int64.Type},
        {"muertes", Int64.Type},
        {"ratio_kd", type number},
        {"kills_combinadas_min", type number},
        {"gpr", type number},
        {"dif_oro_gastado_pct", type number},
        {"rating_juego_temprano", type number},
        {"rating_juego_medio_tardio", type number},
        {"dif_oro_15", Int64.Type},
        {"pct_primera_sangre", type number},
        {"pct_primera_torre", type number},
        {"pct_primeras_tres_torres", type number},
        {"placas_por_partida", type number},
        {"pct_heraldo", type number},
        {"pct_larvas", type number},
        {"pct_primer_dragon", type number},
        {"pct_dragones", type number},
        {"pct_dragon_ancestral", type number},
        {"pct_primer_baron", type number},
        {"pct_barones", type number},
        {"pct_control_linea", type number},
        {"pct_control_jungla", type number},
        {"wards_min", type number},
        {"wards_control_min", type number},
        {"wards_limpiados_min", type number}
    }),
    SinTecnicas = Table.RemoveColumns(Tabla, {"_hash_registro"})
in
    SinTecnicas

// ===== Consulta: fact_campeon_anio  (708 filas en la exportación) =====
let
    Tabla = fnCargarCsv("fact_campeon_anio", {
        {"anio", Int64.Type},
        {"sk_campeon", Int64.Type},
        {"rol", type text},
        {"partidas", Int64.Type},
        {"pct_pick", type number},
        {"pct_ban", type number},
        {"pct_presencia", type number},
        {"pct_victorias", type number},
        {"pct_counter_pick", type number},
        {"kills", type number},
        {"muertes", type number},
        {"asistencias", type number},
        {"kda", type number},
        {"pct_participacion_kills", type number},
        {"pct_muertes_equipo", type number},
        {"pct_primera_sangre", type number},
        {"dif_oro_10", type number},
        {"dif_xp_10", type number},
        {"dif_cs_10", type number},
        {"cs_min", type number},
        {"pct_cs_post15", type number},
        {"dano_min", type number},
        {"pct_dano", type number},
        {"pct_oro", type number},
        {"wards_min", type number},
        {"wards_limpiados_min", type number},
        {"victorias_estimadas", type number}
    }),
    SinTecnicas = Table.RemoveColumns(Tabla, {"_hash_registro"})
in
    SinTecnicas

// ===== Consulta: mart_equipo_anio  (112 filas en la exportación) =====
let
    Tabla = fnCargarCsv("mart_equipo_anio", {
        {"anio", Int64.Type},
        {"equipo", type text},
        {"region", type text},
        {"partidas", Int64.Type},
        {"victorias", Int64.Type},
        {"winrate", type number},
        {"wilson_inf", type number},
        {"wilson_sup", type number},
        {"kills_por_partida", type number},
        {"muertes_por_partida", type number},
        {"dif_oro_15", Int64.Type},
        {"duracion_media_min", type number},
        {"ranking_winrate_anio", Int64.Type}
    })
in
    Tabla

// ===== Consulta: mart_campeon_anio  (708 filas en la exportación) =====
let
    Tabla = fnCargarCsv("mart_campeon_anio", {
        {"anio", Int64.Type},
        {"campeon", type text},
        {"rol", type text},
        {"partidas", Int64.Type},
        {"victorias_estimadas", type number},
        {"winrate", type number},
        {"wilson_inf", type number},
        {"wilson_sup", type number},
        {"pct_presencia", type number},
        {"pct_ban", type number},
        {"kda", type number},
        {"dano_min", type number}
    })
in
    Tabla

// ===== Consulta: mart_rol_anio  (35 filas en la exportación) =====
let
    Tabla = fnCargarCsv("mart_rol_anio", {
        {"anio", Int64.Type},
        {"rol", type text},
        {"partidas_rol", Int64.Type},
        {"campeones_distintos", Int64.Type},
        {"concentracion_top3", type number},
        {"kda_ponderado", type number},
        {"dano_min_ponderado", type number},
        {"cs_min_ponderado", type number},
        {"campeon_mas_jugado", type text},
        {"partidas_campeon_mas_jugado", Int64.Type},
        {"winrate_campeon_mas_jugado", type number},
        {"wilson_inf", type number},
        {"wilson_sup", type number}
    })
in
    Tabla

// ===== Consulta: mart_region_anio  (43 filas en la exportación) =====
let
    Tabla = fnCargarCsv("mart_region_anio", {
        {"anio", Int64.Type},
        {"region", type text},
        {"equipos", Int64.Type},
        {"partidas", Int64.Type},
        {"victorias", Int64.Type},
        {"winrate", type number},
        {"wilson_inf", type number},
        {"wilson_sup", type number},
        {"mejor_equipo", type text}
    })
in
    Tabla
