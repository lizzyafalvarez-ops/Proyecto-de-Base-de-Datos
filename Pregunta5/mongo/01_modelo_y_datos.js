const dbAquaLife = db.getSiblingDB("AquaLifeDocs");
const especies = dbAquaLife.especies;

especies.drop();

especies.createIndex(
    { "documento_principal.nombre_cientifico": 1 },
    { name: "idx_nombre_cientifico", unique: true }
);
especies.createIndex(
    { "documento_principal.categoria": 1 },
    { name: "idx_categoria" }
);
especies.createIndex(
    { "documento_principal.nombre_comun": 1 },
    { name: "idx_nombre_comun" }
);

const documentosBase = [
    {
        tipo: "Certificado Sanitario",
        titulo: "Certificado sanitario",
        estado_salud: "Sin signos observables de enfermedad",
        parasitos: "No detectados",
        ausencia_enfermedades: ["Hongos superficiales", "Manejo básico de ictioftiriasis"],
        fecha_revision: "2026-01-15",
        responsable: "Unidad veterinaria AquaLife"
    },
    {
        tipo: "Guía de Alimentación Estacional",
        titulo: "Guía de alimentación estacional",
        instrucciones: {
            primavera: "Alimentación moderada con frecuencia estable.",
            verano: "Ración fraccionada y ajuste por temperatura.",
            otoño: "Alimento variado con mayor aporte proteico.",
            invierno: "Reducir frecuencia si baja el metabolismo."
        }
    },
    {
        tipo: "Manual de Tratamiento de Enfermedades",
        titulo: "Manual de tratamiento",
        procedimientos: [
            "Mantener a los ejemplares en observación y cuarentena.",
            "Medir pH, amoníaco, nitritos y temperatura.",
            "Aplicar el tratamiento indicado por un especialista."
        ],
        advertencia: "No aplicar medicamentos sin diagnóstico."
    },
    {
        tipo: "Historial de Crecimiento",
        titulo: "Historial de crecimiento",
        etapas: [
            { etapa: "Alevín", edad_meses: 1, talla_cm: 1.0 },
            { etapa: "Juvenil", edad_meses: 3, talla_cm: 3.5 },
            { etapa: "Adulto", edad_meses: 12, talla_cm: 6.0 }
        ]
    },
    {
        tipo: "Análisis de Agua",
        titulo: "Análisis de agua recomendado",
        parametros: {
            ph: { minimo: 6.5, maximo: 7.5 },
            dureza_temporal: { minimo: 4, maximo: 12, unidad: "dKH" },
            temperatura: { minimo: 24, maximo: 28, unidad: "°C" },
            amoniaco_mg_l: { maximo: 0.0 },
            nitritos_mg_l: { maximo: 0.0 }
        }
    }
];

const especiesPrueba = [
    {
        _id: 1,
        documento_principal: {
            tipo: "Ficha de Especie",
            id_producto: 1,
            nombre_comun: "Neón Tetra",
            nombre_cientifico: "Paracheirodon innesi",
            categoria: "Pez",
            tipo_sustrato: "Arena fina",
            tipo_agua: "Agua dulce tropical",
            temporada: "Verano",
            cuidados_especificos: "Mantener cardumen y controlar amoníaco.",
            horas_luz: 8,
            litros_minimos_tanque: 40
        },
        documentos_secundarios: documentosBase
    },
    {
        _id: 2,
        documento_principal: {
            tipo: "Ficha de Especie",
            id_producto: 2,
            nombre_comun: "Guppy",
            nombre_cientifico: "Poecilia reticulata",
            categoria: "Pez",
            tipo_sustrato: "Grava fina",
            tipo_agua: "Agua dulce tropical",
            temporada: "Primavera",
            cuidados_especificos: "Separar machos agresivos y ofrecer variedad alimentaria.",
            horas_luz: 8,
            litros_minimos_tanque: 20
        },
        documentos_secundarios: documentosBase
    },
    {
        _id: 3,
        documento_principal: {
            tipo: "Ficha de Especie",
            id_producto: 3,
            nombre_comun: "Betta",
            nombre_cientifico: "Betta splendens",
            categoria: "Pez",
            tipo_sustrato: "Arena fina",
            tipo_agua: "Agua dulce tropical",
            temporada: "Verano",
            cuidados_especificos: "No compartir dos machos y evitar corrientes fuertes.",
            horas_luz: 8,
            litros_minimos_tanque: 30
        },
        documentos_secundarios: documentosBase
    },
    {
        _id: 4,
        documento_principal: {
            tipo: "Ficha de Especie",
            id_producto: 4,
            nombre_comun: "Corydora Bronce",
            nombre_cientifico: "Corydoras aeneus",
            categoria: "Pez",
            tipo_sustrato: "Arena fina",
            tipo_agua: "Agua dulce tropical",
            temporada: "Otoño",
            cuidados_especificos: "Mantener en grupo y evitar sustratos cortantes.",
            horas_luz: 7,
            litros_minimos_tanque: 60
        },
        documentos_secundarios: documentosBase
    },
    {
        _id: 5,
        documento_principal: {
            tipo: "Ficha de Especie",
            id_producto: 5,
            nombre_comun: "Pez Ángel",
            nombre_cientifico: "Pterophyllum scalare",
            categoria: "Pez",
            tipo_sustrato: "Grava fina",
            tipo_agua: "Agua dulce tropical",
            temporada: "Primavera",
            cuidados_especificos: "Proporcionar altura, descanso y alimentación variada.",
            horas_luz: 8,
            litros_minimos_tanque: 120
        },
        documentos_secundarios: documentosBase
    }
];

const resultado = especies.insertMany(especiesPrueba);

printjson({
    base: dbAquaLife.getName(),
    coleccion: especies.getName(),
    especies_insertadas: resultado.insertedIds,
    documentos_por_especie: especiesPrueba[0].documentos_secundarios.length
});
