''' Retrieve OpenDNS stats data.'''

import csv
import os
import re
import sys
import requests
from dotenv import load_dotenv
import pandas as pd
import matplotlib.pyplot as plt


LOGIN_URL = "https://login.opendns.com/?source=dashboard"
CSV_URL = "https://dashboard.opendns.com"
COLUMS_TO_KEEP = ["Rank", "Domain", "Total", "Adult Themes", "Alcohol",
                  "Dating", "Drugs", "File Storage", "Forums/Message boards",
                  "Gambling", "Hate/Discrimination", "Lingerie/Bikini",
                  "Nudity", "P2P/File sharing", "Pornography",
                  "Proxy/Anonymizer", "Sexuality", "Tasteless", "Tobacco",
                  "Weapons"]


def get_url_data(session, url, method="GET", data=None):
    """
    Fetch data from a URL using the provided session.

    Args:
        session: A requests.Session object for making HTTP requests.
        url (str): The URL to fetch data from.
        method (str): HTTP method to use, either "GET" or "POST". Defaults to "GET".
        data (dict, optional): Data to send in the request body for POST requests. Defaults to None.

    Returns:
        str: The response text from the server.

    Raises:
        requests.exceptions.HTTPError: If the HTTP request returns an error status code.
    """
    if method == "POST":
        response = session.post(url, data=data)
    else:
        response = session.get(url)
    response.raise_for_status()
    return response.text


def fetch_stats(username, password, network_id, from_date, to_date=None):
    """
    Fetch OPENDNS statistics from OpenDNS for a given network and date range.
    Authenticates with OpenDNS using provided credentials, then retrieves
    top domains statistics data in CSV format and parses it into rows.
    """
    session = requests.Session()

    # Get login token
    data = get_url_data(session, LOGIN_URL, "GET")
    match = re.search(r'name="formtoken" value="([0-9a-f]*)"', data)
    if not match:
        raise ValueError("Não foi possível obter o token de login")
    token = match.group(1)

    # login
    payload = {
        "formtoken": token,
        "username": username,
        "password": password,
        "sign_in_submit": "foo"
    }
    data = get_url_data(session, LOGIN_URL, "POST", payload)
    if "Welcome" not in data:
        raise ValueError("Falha no login. Verifique usuário e senha.")

    # Date interval
    date_range = from_date if not to_date else f"{from_date}to{to_date}"

    page = 1
    all_rows = []
    while True:
        url = f"{CSV_URL}/stats/{network_id}/topdomains/{date_range}/page{page}.csv"
        data = get_url_data(session, url, "GET")
        print("-----------------------------------------")
        print(data)
        print("-----------------------------------------")

        if page == 1:
            if not data.strip():
                raise ValueError(f"Sem acesso à rede {network_id}")
            if "<!DOCTYPE" in data:
                raise ValueError(
                    "Erro ao recuperar dados. Intervalo pode estar fora do disponível.")

        else:
            # Remove cabeçalho duplicado
            data = data.split("\n", 1)[-1]

        if not data.strip():
            break

        reader = csv.reader(data.splitlines())
        for row in reader:
            all_rows.append(row)

        page += 1

    return all_rows


if __name__ == "__main__":

    load_dotenv()
    USER_NAME = os.getenv("USER_NAME")
    PASSWORD = os.getenv("PASSWORD")
    NETWORK_ID = os.getenv("NETWORK_ID")

    from datetime import datetime, timedelta

    # 1. Pega a data e hora exata de agora
    hoje = datetime.now()

    # 2. Subtrai um intervalo de 15 dias
    quinze_dias = hoje - timedelta(days=15)

    from_date = input("Data de início: ")

    if from_date == "":
        from_date = quinze_dias.strftime("%Y-%m-%d")
        to_date = hoje.strftime("%Y-%m-%d")
    else:
        to_date = input("Data de fim (opcional): ") or None

    try:
        stats = fetch_stats(USER_NAME, PASSWORD,
                            NETWORK_ID, from_date, to_date)

        df = pd.DataFrame(stats[1:], columns=stats[0])
        df = df[COLUMS_TO_KEEP]
        df.to_csv("saida.csv", index=False, encoding="utf-8")

        # with open("saida.csv", "w", newline="", encoding="utf-8") as f:
        #     writer = csv.writer(f)
        #     writer.writerows(stats)
    except Exception as e:
        print(f"Erro: {e}", file=sys.stderr)
        sys.exit(2)

    # Conta quantos "1" existem em cada coluna
    contagens = (df == 1).sum()
    print(contagens)

    # Limita os valores a no máximo 20
    contagens_limitadas = contagens.clip(upper=20)
    # Cria gráfico de barras
    contagens_limitadas.plot(kind="bar", figsize=(12, 6), color="skyblue")

    plt.title("Contagem de valores iguais a 1 por coluna")
    plt.xlabel("Colunas")
    plt.ylabel("Número de ocorrências")
    plt.xticks(rotation=90)
    plt.tight_layout()
    plt.show()
