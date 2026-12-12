from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from bson import ObjectId
from .mongo import personagens_collection

def formatar_ficha(doc):
    doc["id"] = str(doc.pop("_id"))
    agilidade = doc.get("agilidade", 1)
    nex = doc.get("nex", 5)
    doc["defesa"] = 10 + agilidade + doc.get("bonus_defesa", 0)
    doc["limite_pe"] = max(1, nex // 5)
    return doc

class PersonagemListCreateView(APIView):
    def get(self, request):
        fichas = [formatar_ficha(doc) for doc in personagens_collection.find()]
        return Response(fichas)

    def post(self, request):
        dados = request.data
        nova_ficha = {
            "nome": dados.get("nome", "Agente Sem Nome"),
            "origem": dados.get("origem", "Desconhecida"),
            "classe": dados.get("classe", "COMBATENTE"),
            "trilha": dados.get("trilha", ""),
            "nex": dados.get("nex", 5),
            "agilidade": dados.get("agilidade", 1),
            "forca": dados.get("forca", 1),
            "intelecto": dados.get("intelecto", 1),
            "presenca": dados.get("presenca", 1),
            "vigor": dados.get("vigor", 1),
            "pv_atual": dados.get("pv_atual", 20),
            "pv_max": dados.get("pv_max", 20),
            "pe_atual": dados.get("pe_atual", 2),
            "pe_max": dados.get("pe_max", 2),
            "san_atual": dados.get("san_atual", 12),
            "san_max": dados.get("san_max", 12),
            "bonus_defesa": dados.get("bonus_defesa", 0),
            "pericias": dados.get("pericias", {}),
            "inventario": dados.get("inventario", []),
            "rituais": dados.get("rituais", []),
        }
        resultado = personagens_collection.insert_one(nova_ficha)
        nova_ficha["_id"] = resultado.inserted_id
        return Response(formatar_ficha(nova_ficha), status=status.HTTP_201_CREATED)

class PersonagemDetailView(APIView):
    def get(self, request, pk):
        doc = personagens_collection.find_one({"_id": ObjectId(pk)})
        if not doc:
            return Response({"erro": "Ficha não encontrada"}, status=status.HTTP_404_NOT_FOUND)
        return Response(formatar_ficha(doc))

    def patch(self, request, pk):
        resultado = personagens_collection.update_one(
            {"_id": ObjectId(pk)},
            {"$set": request.data}
        )
        if resultado.matched_count == 0:
            return Response({"erro": "Ficha não encontrada"}, status=status.HTTP_404_NOT_FOUND)
        doc_atualizado = personagens_collection.find_one({"_id": ObjectId(pk)})
        return Response(formatar_ficha(doc_atualizado))

    def delete(self, request, pk):
        personagens_collection.delete_one({"_id": ObjectId(pk)})
        return Response(status=status.HTTP_204_NO_CONTENT)