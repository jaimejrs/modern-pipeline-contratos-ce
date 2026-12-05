"""Perfil da Fonte 1. Python 3.10+. Executar sem argumentos ou usar --self-test (offline)."""
import argparse
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from decimal import Decimal
from statistics import median
from time import perf_counter
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

HOST = "https://api-dados-abertos.cearatransparente.ce.gov.br"
PATH = "/transparencia/contratos/contratos"
SPEC = "/api-docs/v1/swagger.yaml"
LIMIT = 4 * 1024 * 1024
WINDOWS = {"A": ("01/06/2024", "30/06/2024"), "B": ("01/06/2025", "30/06/2025"),
           "C": ("01/11/2026", "30/11/2026")}
PAGES = ("A1", "A2", "B1", "B2", "C1", "C2")
IDS = ("id", "isn_sic", "num_contrato", "plain_num_contrato", "num_spu")
ORGS = ("cod_orgao", "cod_secretaria", "cod_gestora", "cod_concedente", "isn_entidade")
SUPPLIERS = ("cod_financiador", "cod_financiador_including_zeroes", "cpf_cnpj_financiador",
             "plain_cpf_cnpj_financiador", "descricao_nome_credor")
DATES = (("data_inicio", "data_assinatura"), ("data_publicacao_doe", "data_assinatura"),
         ("data_publicacao_doe", "data_inicio"), ("data_termino_original", "data_inicio"),
         ("data_termino", "data_inicio"), ("data_termino", "data_termino_original"),
         ("data_rescisao", "data_assinatura"), ("data_rescisao", "data_inicio"),
         ("data_rescisao", "data_termino"), ("updated_at", "created_at"),
         ("updated_at", "data_processamento"))
MONEY = ("valor_contrato", "valor_original_concedente", "valor_atualizado_concedente",
         "valor_original_contrapartida", "valor_atualizado_contrapartida", "valor_can_rstpg",
         "calculated_valor_aditivo", "calculated_valor_ajuste",
         "calculated_valor_empenhado", "calculated_valor_pago")
# Somente categorias conhecidas têm o rótulo impresso. Valores novos ficam agregados.
DOMAINS = {
    "contract_type": {"contrato"}, "flg_tipo": {"51", "52"},
    "descricao_tipo": {"CONTRATO", "DESPESA.SEM.INSTRUMENTO.CONTRATUAL", "CONTRATO DE RATEIO",
                      "DESPESA SEM CONTRATO"},
    "descricao_modalidade": {"PREGÃO ELETRÔNICO", "DISPENSA", "INEXIGIBILIDADE", "PREGÃO",
                            "CONCORRÊNCIA", "GESTÃO", "CONCURSO", "DEFINIDA POR ORGANISMO FINANCIADOR",
                            "SEM MODALIDADE"},
    "descricao_situacao": {"VENCIDO", "EM EXECUÇÃO - NORMAL", "VIGENTE", "RESCINDIDO"},
    "tipo_objeto": {"Outros", "Gêneros Alimentícios", "Material de Limpeza", "Material de Expediente",
                    "Peças, Acessórios e Manutenção de Veículos",
                    "Aquisição de Móveis, Máquinas e Equipamentos (Matl Permanente)",
                    "Locação/Terceirização de Mão-de-obra", "Locação de Veículos e Aeronaves",
                    "Locação de Móveis, Máquinas e Equipamentos", "Água e Esgoto",
                    "Aquisição de Equipamentos e Material de Informática", "SOFTWARES - LICENÇAS",
                    "Obras e Serviços de Engenharia",
                    "PRESTAÇÃO DE SERVIÇOS POR PESSOAS JURÍDICAS (LIMPEZA E HIGIENE, VIGILÂNCIA OSTENSIVA E OUTROS)"},
    "categoria": {"Compras", "Serviços", "Obras", "Informática (TIC)", "Cessão", "Mão de Obra",
                  "Serviços de Saúde", "INFORMÁTICA (TIC)", "MÃO DE OBRA"},
    "infringement_status": {"0"}, "confidential": {"false", "true"}, "emergency": {"false", "true"},
    "law": {"14133", "8666", "12781", "13303"}, "accountability_status": set(),
    "has_non_profit_transfer": {"true", "false"}, "isn_modalidade": {"0", "5", "9", "13", "51"},
}
SUMMARY = ("current_page", "records_per_page", "total_pages", "total_records")
SAFE_TYPE = {bool: "boolean", int: "number", float: "number", str: "string", list: "array",
             dict: "object", type(None): "null"}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def get(path, yaml=False):
    start = perf_counter()
    client = build_opener(NoRedirect())
    req = Request(HOST + path, headers={"Accept": "text/yaml, */*" if yaml else "application/json"})
    try:
        response = client.open(req, timeout=25)
    except HTTPError as error:
        response = error
    with response as response:
        hdr = response.headers
        media = hdr.get_content_type()
        raw = response.read(LIMIT + 1)
        if len(raw) > LIMIT:
            raise ValueError("Resposta acima de 4 MiB")
        info = {"http": response.status, "ms": round((perf_counter() - start) * 1000),
                "tipo": media, "cabecalhos": sorted({k.lower() for k in hdr}),
                "limite_ou_retry": sorted(k.lower() for k in hdr
                                           if re.search(r"rate.?limit|retry-after", k, re.I))}
        if response.status != 200:
            return info, None
        if yaml:
            return info, raw.decode("utf-8")
        return info, json.loads(raw) if media == "application/json" else None


def spec_keys(yaml):
    lines = yaml.splitlines()
    start = lines.index(f'  "{PATH}":')
    end = next(i for i in range(start + 1, len(lines)) if lines[i].startswith('  "/'))
    block = lines[start:end]
    pos = block.index("                exemplo1:")
    return sorted(match[1] for line in block[pos:] if (match := re.fullmatch(
        r"                    ([a-z][a-z0-9_]*):.*", line)))


def clean(value):
    if value is None:
        return None
    text = str(value).strip()
    return text if text else None


def day(value):
    if not isinstance(value, str) or value.startswith("0001-01-01"):
        return None
    try:
        return date.fromisoformat(value[:10])
    except ValueError:
        return None


def money(value):
    if isinstance(value, str) and re.fullmatch(r"-?\d+(?:\.\d{1,2})?", value):
        return Decimal(value)
    return None


def hash_list(values):
    return hashlib.sha256("\n".join(map(str, values)).encode("utf-8")).hexdigest()


def compare(pairs):
    counts = Counter()
    for left, right in pairs:
        key = "incomparavel" if left is None or right is None else (
            "menor" if left < right else "maior" if left > right else "igual")
        counts[key] += 1
    return {k: counts[k] for k in ("menor", "igual", "maior", "incomparavel")}


def relation(rows, a, b):
    mapping = defaultdict(set)
    pairs = 0
    for row in rows:
        left, right = clean(row.get(a)), clean(row.get(b))
        if left is not None and right is not None:
            mapping[left].add(right)
            pairs += 1
    sizes = list(map(len, mapping.values()))
    return [pairs, len(sizes), sum(n > 1 for n in sizes), max(sizes, default=0)]


def profile(rows, published):
    keys = sorted({k for row in rows for k in row if re.fullmatch(r"[a-z][a-z0-9_]{0,80}", k)})
    result = {"n": len(rows), "campos": {}, "sha_campos": hash_list(keys),
              "sha_exemplo_yaml": hash_list(published), "apenas_payload": sorted(set(keys)-set(published)),
              "apenas_exemplo": sorted(set(published)-set(keys)), "dominios": {}, "valores": {},
              "chaves": {}, "relacoes": {}, "datas": {}, "conciliacao": {}}
    for key in keys:
        values = [r[key] for r in rows if key in r]
        strings = [v.strip() for v in values if isinstance(v, str)]
        result["campos"][key] = {"tipos": Counter(SAFE_TYPE[type(v)] for v in values),
                                 "ausentes": len(rows) - len(values), "nulos": values.count(None),
                                 "vazios": strings.count(""), "nil": sum(s.lower() == "nil" for s in strings),
                                 "sem_integra": sum(s.casefold() == "sem íntegra" for s in strings),
                                 "ano_1": sum(s.startswith("0001-01-01") for s in strings)}
    for key, allowed in DOMAINS.items():
        values = [clean(r.get(key)) for r in rows]
        labels = [v.lower() if v in ("True", "False") else v for v in values if v is not None]
        result["dominios"][key] = {"distintos": len(set(labels)), "ausentes": values.count(None),
                                    "frequencia": Counter(s if s in allowed else "(outros)" for s in labels)}
    for key in MONEY:
        raw = [r.get(key) for r in rows]
        numbers = sorted(v for s in raw if (v := money(s)) is not None)
        n = len(numbers)
        result["valores"][key] = {
            "validos": n, "nulos": raw.count(None), "invalidos": len(raw) - raw.count(None) - n,
            "zeros": numbers.count(0), "negativos": sum(v < 0 for v in numbers),
            "min_mediana_p95_max": ([numbers[0], median(numbers), numbers[math.ceil(.95*n)-1],
                                     numbers[-1]] if numbers else [])}
    for key in (*IDS, *ORGS, *SUPPLIERS):
        data = [v for r in rows if (v := clean(r.get(key))) is not None]
        result["chaves"][key] = {"preenchidos": len(data), "distintos": len(set(data))}
        if key != "descricao_nome_credor":
            result["chaves"][key].update(larguras=Counter(map(len, data)),
                                         zero_inicial=sum(v.startswith("0") for v in data))
    for group in (IDS, ORGS, SUPPLIERS):
        for a in group:
            for b in group:
                if a != b:
                    result["relacoes"][a+" -> "+b] = relation(rows, a, b)
    for left, right in DATES:
        result["datas"][left+" x "+right] = compare((day(r.get(left)), day(r.get(right))) for r in rows)
    for a, b in ((0, 1), (2, 1), (4, 3), (9, 8), (9, 0), (8, 0)):
        result["conciliacao"][MONEY[a]+" x "+MONEY[b]] = compare(
            (money(r.get(MONEY[a])), money(r.get(MONEY[b]))) for r in rows)
    def components(row):
        parts = [money(row.get(MONEY[k])) for k in (1, 6, 7)]
        return None if None in parts else sum(parts)
    result["conciliacao"]["atualizado x original+aditivo+ajuste"] = compare(
        (money(r.get(MONEY[2])), components(r)) for r in rows)
    result["orgao_secretaria_igual"] = sum(r.get(ORGS[0]) == r.get(ORGS[1]) for r in rows)
    result["fornecedor"] = {
        "documento_digitos_corresponde": sum(re.sub(r"\D", "", str(r.get(SUPPLIERS[2]))) ==
                                               r.get(SUPPLIERS[3]) for r in rows),
        "codigo_pad8_corresponde": sum(str(r.get(SUPPLIERS[0])).zfill(8) == r.get(SUPPLIERS[1]) for r in rows),
        "documento_com_asterisco_ou_x": sum(bool(re.search(r"[*xX•]", str(r.get(SUPPLIERS[2])))) for r in rows)}
    result["timestamps_distintos_updated_at"] = len({r["updated_at"] for r in rows if r.get("updated_at")})
    return result


def run(fetch=get):
    time_start = datetime.now(timezone.utc).isoformat()
    smeta, spec = fetch(SPEC, yaml=True)
    if smeta["http"] != 200 or not spec:
        raise ValueError("Swagger indisponível")
    published = spec_keys(spec)
    if not published:
        raise ValueError("Exemplo YAML indisponível")
    log, sample, controls = {}, {}, {}

    def visit(label, query=None, detail=None):
        if label in log or len(log) >= 15:
            raise ValueError("Orçamento de 15 consultas atingido")
        path = PATH + ("/"+str(detail) if detail is not None else "")
        if query:
            path += "?" + urlencode(query)
        meta, body = fetch(path)
        log[label] = meta
        if meta["http"] != 200:
            raise ValueError("Resposta HTTP inesperada em "+label)
        if isinstance(body, dict) and "sumary" in body:
            data, summary = body.get("data"), body.get("sumary")
            if not isinstance(data, list) or not isinstance(summary, dict) or len(data) > 100:
                raise ValueError("Mudança no envelope ou tamanho de página em "+label)
            if not all(isinstance(r, dict) for r in data):
                raise ValueError("Linha inválida em "+label)
            # Somente contagens e página podem sair do sumário.
            meta["sumary"] = {k: (int(str(summary[k])) if str(summary.get(k, "")).isdecimal() else None)
                              for k in SUMMARY}
            meta["tipos_sumary"] = {k: SAFE_TYPE.get(type(summary.get(k))) for k in SUMMARY}
            meta["linhas"] = len(data)
            meta["sha_ordem"] = hash_list(r["id"] for r in data)
            if label in PAGES:
                sample[label] = data
        elif label in PAGES or label in ("S0", "FIM", "T1", "T101", "A1R"):
            raise ValueError("Listagem não utilizável em "+label)
        return body

    def query(key, page):
        lo, hi = WINDOWS[key]
        return {"data_assinatura_inicio": lo, "data_assinatura_fim": hi, "page": page}

    visit("S0")
    for page in (1, 2):
        for key in WINDOWS:
            visit(key+str(page), query(key, page))
    first = sample["A1"]
    if not first:
        raise ValueError("Janela A sem linhas para obter o detalhe")
    q = query("A", 1)
    visit("FIM", query("A", log["A1"]["sumary"]["total_pages"] + 1))
    key = first[0]["isn_sic"]
    if type(key) is not int or key < 0:
        raise ValueError("Tipo inesperado de isn_sic")
    controls["detalhe_igual"] = visit("UNIT", detail=key) == first[0]
    visit("T1", dict(q, records_per_page=1))
    visit("T101", dict(q, records_per_page=101))
    visit("ISO", {"data_assinatura_inicio": "2024-06-01", "data_assinatura_fim": "2024-06-30", "page": 1})
    visit("SO_INI", {"data_assinatura_inicio": q["data_assinatura_inicio"], "page": 1})
    visit("SO_FIM", {"data_assinatura_fim": q["data_assinatura_fim"], "page": 1})
    visit("A1R", q)
    for key in ("T1", "T101", "A1R"):
        controls[key+"_mesma_ordem"] = log[key]["sha_ordem"] == log["A1"]["sha_ordem"]
    for key in WINDOWS:
        a, b = (sample[key+str(i)] for i in (1, 2))
        batch = a + b
        controls[key] = {"intersecao_id": len({r["id"] for r in a} & {r["id"] for r in b}),
                         "quedas_adjacentes": {k: sum(x[k] > y[k] for x,y in zip(batch,batch[1:]))
                                               for k in ("id","isn_sic","data_assinatura")}}
        for k in ("data_assinatura","created_at","updated_at","data_processamento"):
            ds = [d for r in batch if (d := day(r.get(k))) is not None]
            controls[key][k] = [str(min(ds)), str(max(ds))] if ds else []
    samples = [r for p in PAGES for r in sample[p]]
    times = sorted(e["ms"] for e in log.values())
    return {"inicio_utc": time_start, "fim_utc": datetime.now(timezone.utc).isoformat(),
            "chamadas_dados": len(log), "chamadas": log, "controles": controls,
            "latencia_ms_min_mediana_p95_max": [times[0], median(times), times[math.ceil(.95*len(times))-1], times[-1]],
            "perfil": profile(samples, published)}


def self_test():
    rows = [{"id": 91, "isn_sic": 12, "num_contrato": "  ", "valor_contrato": "1.20",
             "data_publicacao_doe": "0001-01-01", "descricao_nome_credor": "NOME-FICTICIO",
             "law": "ROTULO-FICTICIO"}, {"id": 92, "isn_sic": 13, "valor_contrato": "2.30"}]
    p = profile(rows, ["id"])
    assert p["valores"]["valor_contrato"]["min_mediana_p95_max"][1] == Decimal("1.75")
    assert p["campos"]["num_contrato"]["vazios"] == p["campos"]["data_publicacao_doe"]["ano_1"] == 1
    assert p["dominios"]["law"]["frequencia"] == {"(outros)": 1}
    assert relation(rows, "id", "isn_sic") == [2, 2, 0, 1]
    assert "FICTICIO" not in json.dumps(p, default=str)
    print("OK — testes sintéticos de cálculo e privacidade")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="verifica localmente, sem acessar a API")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    else:
        try:
            print(json.dumps(run(), ensure_ascii=False, indent=2, default=str))
        except (OSError, URLError, ValueError, KeyError, TypeError, StopIteration) as err:
            raise SystemExit("Coleta interrompida (" + type(err).__name__ + "). Nenhum corpo foi gravado.") from None
