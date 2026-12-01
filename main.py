
import logging

from fastapi import FastAPI, HTTPException, Path, Query, Request, Response
from fastapi.responses import JSONResponse
from mysql.connector import Error as MySQLError

from database import executar_sql

app = FastAPI(title="API de pets")


@app.exception_handler(MySQLError)
def erro_de_banco(request: Request, exc: MySQLError):
    logging.getLogger("uvicorn.error").error("Erro no MySQL: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Não foi possível acessar o banco de dados."},
    )


def representar_tutores(tutor):
    return {
        "id": tutor["id_tutor"],
        "nome": tutor["nome_tutor"],
    }

def representar_pets(pet):
    return {
        "id": pet["id_pet"],
        "nome": pet["nome_pet"],
        "especie": pet["especie"],
        "id_tutor": pet["id_tutor"],
       
    }


@app.get("/tutores")
def listar_tutores():
    sql = "SELECT id_tutor, nome_tutor FROM tutores ORDER BY id_tutor"
    tutores = executar_sql(sql)

    return {
        "dados": [representar_tutores(tutor) for tutor in tutores],
        "didatica": {"sql": sql, "parametros": []},
    }

@app.get("/pets")
def listar_pets():
    sql = """
        SELECT p.id_pet, p.nome_pet, p.especie, p.id_tutor, t.nome_tutor 
        FROM pets p
        JOIN tutores t ON p.id_tutor = t.id_tutor
        ORDER BY p.id_pet
    """
    pets = executar_sql(sql)

    return {
        "dados": [representar_pets(pet) for pet in pets],
        "didatica": {"sql": sql, "parametros": []},
    }




# @app.get("/tutores/{tutor_id}")
# def consultar_tutor(tutor_id: int = Path(gt=0)):
#     sql = "SELECT id_tutor, nome_tutor FROM tutores WHERE tutor_id = %s"
#     parametros = (tutor_id,)
#     tutores = executar_sql(sql, parametros)

#     if not tutores:
#         raise HTTPException(status_code=404, detail="Produto não encontrado")

#     return {
#         "dados": representar_tutores(tutores[0]),
#         "didatica": {"sql": sql, "parametros": list(parametros)},
#     }


# @app.get("/pets/{pet_id}")
# def consultar_pet(pet_id: int = Path(gt=0)):
#     sql = "SELECT id_pet, nome_pet FROM pets WHERE tutor_id = %s"
#     parametros = (pet_id,)
#     tutores = executar_sql(sql, parametros)

#     if not tutores:
#         raise HTTPException(status_code=404, detail="Produto não encontrado")

#     return {
#         "dados": representar_pets(pets[0]),
#         "didatica": {"sql": sql, "parametros": list(parametros)},
#     }


@app.get("/tutores/{tutor_id}")
def consultar_tutor(tutor_id: int = Path(gt=0)):
    # Corrigido de tutor_id para id_tutor
    sql = "SELECT id_tutor, nome_tutor FROM tutores WHERE id_tutor = %s"
    parametros = (tutor_id,)
    tutores = executar_sql(sql, parametros)

    if not tutores:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    return {
        "dados": representar_tutores(tutores[0]),
        "didatica": {"sql": sql, "parametros": list(parametros)},
    }


@app.get("/pets/{pet_id}")
def consultar_pet(pet_id: int = Path(gt=0)):
    # Usando JOIN para trazer todos os dados do pet e do tutor, filtrando por id_pet
    sql = """
        SELECT p.id_pet, p.nome_pet, p.especie, p.id_tutor, t.nome_tutor 
        FROM pets p
        JOIN tutores t ON p.id_tutor = t.id_tutor
        WHERE p.id_pet = %s
    """
    parametros = (pet_id,)
    pets = executar_sql(sql, parametros)

    if not pets:
        raise HTTPException(status_code=404, detail="Pet não encontrado")

    return {
        "dados": representar_pets(pets[0]), # Corrigido para usar a variável 'pets'
        "didatica": {"sql": sql, "parametros": list(parametros)},
    }
