const dbAquaLife = db.getSiblingDB("AquaLifeDocs");

const especieId = typeof ESPECIE_ID === "undefined" ? 1 : Number(ESPECIE_ID);

const especie = dbAquaLife.especies.findOne({ _id: especieId });

if (!especie) {
    printjson({
        encontrado: false,
        mensaje: `No existe la especie con identificador ${especieId}`
    });
    quit(1);
}
0
const secundarios = [...especie.documentos_secundarios].sort(
    (a, b) => a.tipo.localeCompare(b.tipo)
);

printjson({
    encontrado: true,
    especie: {
        id: especie._id,
        documento_principal: especie.documento_principal,
        documentos_secundarios: secundarios
    },
    total_documentos: secundarios.length
});
