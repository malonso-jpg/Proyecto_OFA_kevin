CREATE TABLE ofac.sanciones (
    id SERIAL PRIMARY KEY,  -- identificador único autoincremental
    last_update DATE NOT NULL,  -- fecha de última actualización detectada en la web
    fecha_registrada DATE NOT NULL DEFAULT CURRENT_DATE,  -- fecha en que se guardó en tu sistema
    fecha_hora_descarga_archivo TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,  -- momento exacto de descarga
    numerodecaso_rfc_curp VARCHAR(50),  -- número de caso con RFC o CURP
    numerodecaso_sin_rfc_curp VARCHAR(50)  -- número de caso sin RFC o CURP
);
ALTER TABLE ofac.sanciones OWNER TO intelitax;

CREATE TABLE ofac.valores_unicos (
    id SERIAL NOT NULL,
    valores_unicos character varying,
    nombre_razon_social character varying(300),
    alias_completo character varying(255),
    uid character varying(10)
);


ALTER TABLE ofac.valores_unicos OWNER TO intelitax;


CREATE FUNCTION ofac.bigramos(texto text) RETURNS text[]
    LANGUAGE plpgsql
    AS $$
    DECLARE
        longitud int;
        bigramas text[] := '{}';
    BEGIN
        longitud := length(texto);
        FOR i IN 1..longitud-1 LOOP
            bigramas := array_append(bigramas, substring(texto from i for 2));
        END LOOP;
        RETURN bigramas;
END;
$$;


ALTER FUNCTION ofac.bigramos(texto text) OWNER TO intelitax;


CREATE FUNCTION ofac.indice_dice(texto1 text, texto2 text) RETURNS double precision
    LANGUAGE plpgsql
    AS $$
    DECLARE
        bigramas1 text[];
        bigramas2 text[];
        interseccion int;
    BEGIN
        IF texto1 IS NULL OR texto2 IS NULL THEN
            RETURN 0;
        END IF;

        bigramas1 := ofac.bigramos(lower(texto1));
        bigramas2 := ofac.bigramos(lower(texto2));

        SELECT count(*) INTO interseccion
        FROM unnest(bigramas1) AS b1
        INNER JOIN unnest(bigramas2) AS b2
        ON b1 = b2;

        IF array_length(bigramas1, 1) IS NULL OR array_length(bigramas2, 1) IS NULL THEN
            RETURN 0;
        ELSE
            RETURN (2.0 * interseccion) / (array_length(bigramas1, 1) + array_length(bigramas2, 1));
        END IF;
    END;
    $$;


ALTER FUNCTION ofac.indice_dice(texto1 text, texto2 text) OWNER TO intelitax;

-- Habilitar extencion
CREATE EXTENSION IF NOT EXISTS ofac.pg_trgm;

CREATE FUNCTION ofac.indice_dice_default(texto1 text, texto2 text) RETURNS double precision
    LANGUAGE plpgsql
    AS $$
    BEGIN
        
        RETURN ofac.similarity(texto1, texto2);
    END;
    $$;


ALTER FUNCTION ofac.indice_dice_default(texto1 text, texto2 text) OWNER TO intelitax;



CREATE TABLE ofac.coincidencias (
    id SERIAL NOT NULL,
    valor_unico character varying,
    rfc_emisor_coincidente character varying,
    nombre_emisor character varying(300),
    nombre_razon_social character varying(300),
    dice_score double precision,
    indice_dice_default double precision,
    alias_completo character varying(255),
    uid character varying(10)
);


ALTER TABLE ofac.coincidencias OWNER TO intelitax;


CREATE OR REPLACE FUNCTION ofac.insertar_coincidencias()
RETURNS void AS $$
BEGIN
    INSERT INTO ofac.coincidencias (
        valor_unico, 
        rfc_emisor_coincidente, 
        nombre_emisor, 
        nombre_razon_social, 
        dice_score, 
        indice_dice_default
    )
    SELECT v.valores_unicos, 
           c."RFC_EMISOR", 
           c."NAME_EMISOR", 
           v.nombre_razon_social, 
           ofac.indice_dice(c."NAME_EMISOR"::text, v.nombre_razon_social::text), 
           ofac.indice_dice_default(c."NAME_EMISOR"::text, v.nombre_razon_social::text)
    FROM ofac."valores_unicos" v
    CROSS JOIN ofac."cat_proveedores" c
    WHERE c."RFC_EMISOR" LIKE v.valores_unicos || '%'
      AND NOT EXISTS (
          SELECT 1
          FROM ofac.coincidencias co
          WHERE co.nombre_emisor = c."NAME_EMISOR"
            AND co.nombre_razon_social = v.nombre_razon_social
      );
END;
$$ LANGUAGE plpgsql;

ALTER FUNCTION ofac.insertar_coincidencias() OWNER TO intelitax;


CREATE TABLE ofac.tabla_no_rfc_no_curp (
    id SERIAL NOT NULL PRIMARY KEY,
    nombre_razon_social character varying
);




ALTER TABLE ofac.tabla_no_rfc_no_curp OWNER TO intelitax;


CREATE FUNCTION ofac.procesar_texto_especial(texto1 text, texto2 text) RETURNS TABLE(texto_procesado1 text, texto_procesado2 text)
    LANGUAGE plpgsql
    AS $_$
    DECLARE
        texto_temp1 text;
        texto_temp2 text;
    BEGIN
        -- Cuerpo de la función
        texto_temp1 := upper(regexp_replace(regexp_replace(texto1, '[^A-Za-z0-9&\\s]+', '', 'g'), '\\s{2,}', ' ', 'g'));
        texto_temp2 := upper(regexp_replace(regexp_replace(texto2, '[^A-Za-z0-9&\\s]+', '', 'g'), '\\s{2,}', ' ', 'g'));
        texto_temp1 := regexp_replace(texto_temp1, '\\s+((S\\.A\\. DE C\\.V\\.|SA DE CV|S\\.C\\.|SC|SAPI DE CV|S\\.A\\.P\\.I\\. DE C\\.V\\.|S\\.R\\.L\\. DE C\\.V\\.|SRL DE CV|SAS|SAS DE CV|AC|A\\.C|S\\.A\\.S\\. DE C\\.V\\.|SPR DE RL DE CV|S\\.P\\.R\\. DE R\\.L\\. DE C\\.V\\.|S\\.C\\. DE R\\.L\\.|SC DE RL|S\\. DE R\\.L\\. DE C\\.V\\.|S DE RL DE CV|S\\.C\\. DE R\\.L\\. DE C\\.V\\.|SC DE RL DE CV|SPR DE RL|S\\.P\\.R\\. DE R\\.L\\.|SA|S\\.A\\.|FAC  NO 028|S\\. DE P\\.R\\. DE R\\.L\\. DE C\\.V\\.|S DE PR DE RL DE CV))$', '', 'gi');
        texto_temp2 := regexp_replace(texto_temp2, '\\s+((S\\.A\\. DE C\\.V\\.|SA DE CV|S\\.C\\.|SC|SAPI DE CV|S\\.A\\.P\\.I\\. DE C\\.V\\.|S\\.R\\.L\\. DE C\\.V\\.|SRL DE CV|SAS|SAS DE CV|AC|A\\.C|S\\.A\\.S\\. DE C\\.V\\.|SPR DE RL DE CV|S\\.P\\.R\\. DE R\\.L\\. DE C\\.V\\.|S\\.C\\. DE R\\.L\\.|SC DE RL|S\\. DE R\\.L\\. DE C\\.V\\.|S DE RL DE CV|S\\.C\\. DE R\\.L\\. DE C\\.V\\.|SC DE RL DE CV|SPR DE RL|S\\.P\\.R\\. DE R\\.L\\.|SA|S\\.A\\.|FAC  NO 028|S\\. DE P\\.R\\. DE R\\.L\\. DE C\\.V\\.|S DE PR DE RL DE CV))$', '', 'gi');
        RETURN QUERY SELECT texto_temp1, texto_temp2;
    END;
    $_$;


ALTER FUNCTION ofac.procesar_texto_especial(texto1 text, texto2 text) OWNER TO intelitax;

CREATE TABLE ofac.tabla_cruce_dice (
    id_no SERIAL NOT NULL,
    rfc_emisor character varying(20),
    nombre_emisor character varying(300),
    nombre_razon_social character varying(300),
    cadena_limpia_uno character varying(300),
    cadena_limpia_dos character varying(300),
    score_dice double precision,
    indice_dice_default double precision
);

ALTER TABLE ofac.tabla_cruce_dice OWNER TO intelitax;

CREATE TABLE ofac.tabla_cruce_dice_centro_america (
    id_no SERIAL NOT NULL,
    rfc_emisor character varying(20),
    nombre_emisor character varying(300),
    nombre_razon_social character varying(300),
    cadena_limpia_uno character varying(300),
    cadena_limpia_dos character varying(300),
    country VARCHAR(100),
    score_dice double precision,
    
    indice_dice_default double precision
);
ALTER TABLE ofac.tabla_cruce_dice_centro_america OWNER TO intelitax;

CREATE TABLE ofac.nuevas_coincidencias (
    id SERIAL PRIMARY KEY,
    rfc VARCHAR(13),
    curp VARCHAR(18),
    nombre_razon_social VARCHAR(300) NOT NULL,
    country VARCHAR(100) NOT NULL,
    fecha TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
ALTER TABLE ofac.nuevas_coincidencias OWNER TO intelitax;

CREATE OR REPLACE FUNCTION ofac.insertar_tabla_cruce_dice()
RETURNS void AS $$
BEGIN
    INSERT INTO ofac.tabla_cruce_dice(
        rfc_emisor, 
        nombre_emisor, 
        nombre_razon_social, 
        cadena_limpia_uno, 
        cadena_limpia_dos
    )
    SELECT 
        c."RFC_EMISOR", 
        c."NAME_EMISOR", 
        v.nombre_razon_social, 
        p.texto_procesado1, 
        p.texto_procesado2
    FROM ofac."tabla_no_rfc_no_curp" v
    CROSS JOIN ofac."cat_proveedores" c,
    LATERAL ofac.procesar_texto_especial(c."NAME_EMISOR", v.nombre_razon_social) 
        AS p(texto_procesado1, texto_procesado2);
END;
$$ LANGUAGE plpgsql;

ALTER FUNCTION ofac.insertar_tabla_cruce_dice() OWNER TO intelitax;

CREATE TABLE ofac.centro_america (
    id SERIAL PRIMARY KEY,
    nombre_completo VARCHAR(255) NOT NULL,
    country VARCHAR(100) NOT NULL,
    alias_completo VARCHAR(255)
);

ALTER TABLE ofac.centro_america OWNER TO intelitax;