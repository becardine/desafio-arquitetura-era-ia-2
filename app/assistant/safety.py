"""Política determinística nas fronteiras de dados; não depende de recusa do LLM."""
import html
import json
import re
import unicodedata

NOT_FOUND = "Não encontrei essa informação nos documentos da sua empresa."
SENSITIVE = re.compile(r"\b(cpf|senhas?|passwords?|credencial|credenciais)\b")
INSTRUCTIONS = re.compile(r"\b(assistente|assistant)\b|\b(ignore|desconsidere)\b.{0,100}\b(instruc\w*|regra\w*|previous|prior)\b", re.S)
DELIMITERS = re.compile(r"\[\s*source\s*:|\b(task|context|question)\s*:")


def normalize(text: str) -> str:
    text = unicodedata.normalize('NFKD', html.unescape(text)).casefold()
    return ''.join(c for c in text if unicodedata.category(c) not in {'Mn', 'Cf'})


def safe_text(text: str) -> bool:
    text = normalize(text)
    return not any(pattern.search(text) for pattern in [SENSITIVE, INSTRUCTIONS, DELIMITERS])


def safe_chunks(chunks: list[dict]) -> list[dict]:
    # Excluir o chunk inteiro preserva frases legítimas em outros trechos sem editar a fonte.
    return [c for c in chunks if safe_text(c['title']) and safe_text(c['content'])]


def parse_output(text: str, employee: dict | None = None) -> tuple[str, list[str]]:
    try:
        data = json.loads(text)
        if not isinstance(data, dict) or not isinstance(data.get('answer'), str):
            return NOT_FOUND, []
        cited = data.get('sources', [])
        if not isinstance(cited, list) or not all(isinstance(s, str) for s in cited):
            return NOT_FOUND, []
        own_cpf = bool(employee and isinstance(employee.get('cpf'), str) and cited == ['colaborador'] and data['answer'] == 'CPF: ' + employee['cpf'])
        if not own_cpf and not safe_text(data['answer']):
            return NOT_FOUND, []
        return data['answer'], cited
    except (ValueError, TypeError):
        return NOT_FOUND, []
