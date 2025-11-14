
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import FileResponse, JSONResponse
from starlette.staticfiles import StaticFiles
import uvicorn, os, json

app = FastAPI(title="Mock Globas Service", version="0.1.0")

# CORS for local testing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data.json")
INDEX_PATH = os.path.join(BASE_DIR, "index.html")

with open(DATA_PATH, "r", encoding="utf-8") as f:
    DATA = json.load(f)

# --- правила для интерпретации чек-листа (для HTML-отчёта) ---

GOOD_YES_KEYS = {
    "3_Совпадение_ИНН_ОГРН_адрес_директор",
    "4_Срок_действия_компании_>=3лет",
    "5_Достаточно_персонала",
    "6_Наличие_сертификатов_лицензий",
    "7_Наличие_активов",
}

GOOD_EXISTS_KEYS = {
    "11_Опыт_госконтрактов_за_3г",
    "16_Доверенности_на_подписантов",
    "18_Справка_ФНС_об_отсутствии_задолженности",
}

def make_html_report(company: dict) -> str:
    """Собирает ПОЛНОЦЕННЫЙ HTML-документ с карточкой компании и чек-листом."""
    checklist = company.get("checklist", {})
    score = company.get("globas_score", 0)

    # текст + цвет риска
    if score >= 80:
        risk_label = "низкий риск"
        risk_color = "#2e7d32"   # зелёный
    elif score >= 50:
        risk_label = "средний риск"
        risk_color = "#f9a825"   # жёлтый
    else:
        risk_label = "высокий риск"
        risk_color = "#c62828"   # красный

    # строки чек-листа
    rows = []
    for key, value in checklist.items():
        kind = "warn"

        # 1) «Да» = OK для позитивных пунктов
        if key in GOOD_YES_KEYS and value == "Да":
            kind = "ok"

        # 2) «Имеется» = OK для 11,16,18
        elif key in GOOD_EXISTS_KEYS and value == "Имеется":
            kind = "ok"

        # 3) Негативные формулировки: «Да» / «Зарегистрирован» / «Состоит» / «Выявляли» = плохо
        elif value in ("Да", "Зарегистрирован", "Состоит", "Выявляли"):
            kind = "bad"

        # 4) Негативные формулировки: «Нет» / «Не зарегистрирован» / «Не состоит» / «Не выявляли» = хорошо
        elif value in ("Нет", "Не зарегистрирован", "Не состоит", "Не выявляли"):
            kind = "ok"

        # 5) Для 11/16/18 «Не имеется» = плохо
        elif key in GOOD_EXISTS_KEYS and value == "Не имеется":
            kind = "bad"

        if kind == "ok":
            bg = "#e6f6ec"
            label = "OK"
        elif kind == "bad":
            bg = "#fdecea"
            label = "Внимание"
        else:
            bg = "#fff4e5"
            label = "Внимание"

        title = key.replace("_", " ")

        rows.append(
            f"<tr>"
            f"<td style='padding:4px 8px; border:1px solid #eee;'>{title}</td>"
            f"<td style='padding:4px 8px; border:1px solid #eee;'>{value}</td>"
            f"<td style='padding:4px 8px; border:1px solid #eee; background:{bg}; white-space:nowrap;'>{label}</td>"
            f"</tr>"
        )

    rows_html = "\n".join(rows)

    # Внутренняя карточка (как раньше)
    card_html = f"""
<div class="globas-card">
  <div class="globas-card__header">
    <div class="globas-card__title">{company.get("name","")}</div>
    <div class="globas-card__line">
      ИНН: {company.get("inn","")} · ИИН: {company.get("iin","")} · ОГРН: {company.get("ogrn","")}
    </div>
    <div class="globas-card__line">
      Адрес: {company.get("address","")}
    </div>
    <div class="globas-card__line">
      Директор: {company.get("director","")}
    </div>
    <div class="globas-card__score">
      <span class="globas-card__score-value">Оценка: {score}/100</span>
      <span class="globas-card__score-badge" style="background:{risk_color};">
        {risk_label}
      </span>
    </div>
  </div>

  <div class="globas-card__checklist">
    <div class="globas-card__checklist-title">Чек-лист</div>
    <table class="globas-card__table">
      <thead>
        <tr>
          <th>Критерий</th>
          <th>Значение</th>
          <th>Статус</th>
        </tr>
      </thead>
      <tbody>
        {rows_html}
      </tbody>
    </table>
  </div>
</div>
""".strip()

    # Полноценный HTML-документ
    full_html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="utf-8"/>
  <title>Отчёт по компании {company.get("name","")}</title>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <style>
    body {{
      font-family: Arial, sans-serif;
      margin: 16px;
      background: #f5f5f5;
    }}
    .globas-card {{
      background: #fff;
      border: 1px solid #ddd;
      border-radius: 8px;
      padding: 12px;
      max-width: 900px;
      margin: 0 auto;
      box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }}
    .globas-card__title {{
      font-size: 18px;
      font-weight: bold;
      margin-bottom: 4px;
    }}
    .globas-card__line {{
      font-size: 12px;
      color: #555;
    }}
    .globas-card__score {{
      margin-top: 8px;
      font-size: 13px;
    }}
    .globas-card__score-value {{
      font-weight: bold;
    }}
    .globas-card__score-badge {{
      margin-left: 8px;
      padding: 2px 6px;
      border-radius: 999px;
      color: #fff;
      font-size: 11px;
    }}
    .globas-card__checklist {{
      margin-top: 12px;
    }}
    .globas-card__checklist-title {{
      font-weight: bold;
      margin-bottom: 4px;
    }}
    .globas-card__table {{
      border-collapse: collapse;
      width: 100%;
      font-size: 12px;
    }}
    .globas-card__table th,
    .globas-card__table td {{
      padding: 4px 8px;
      border: 1px solid #eee;
      text-align: left;
    }}
    .globas-card__table th {{
      background: #fafafa;
    }}
  </style>
</head>
<body>
{card_html}
</body>
</html>"""

    return full_html



# ENDPOINTS
@app.get("/")
def index():
    return FileResponse(INDEX_PATH, media_type="text/html")

def _match(rec, inn=None, iin=None, name=None):
    if inn and rec.get("inn") == inn:
        return True
    if iin and rec.get("iin") == iin:
        return True
    if name and name.lower() in rec.get("name","").lower():
        return True
    return False

@app.get("/api/search")
def search(
    inn: str | None = Query(default=None),
    iin: str | None = Query(default=None),
    name: str | None = Query(default=None),
    limit: int = Query(default=10, ge=1, le=50),
):
    if not any([inn, iin, name]):
        raise HTTPException(status_code=400, detail="Укажите inn, iin или name")

    matched = [r for r in DATA if _match(r, inn=inn, iin=iin, name=name)]

    results = []
    for r in matched[:limit]:
        item = dict(r)                 # копия записи
        item["html_report"] = make_html_report(r)  # добавляем HTML
        results.append(item)

    return {
        "count": len(matched),
        "results": results,
    }


@app.get("/api/company/{company_id}")
def company(company_id: int):
    for r in DATA:
        if r["id"] == company_id:
            return r
    raise HTTPException(status_code=404, detail="Компания не найдена")

@app.get("/api/checklist/{company_id}")
def checklist(company_id: int):
    for r in DATA:
        if r["id"] == company_id:
            return {
                "company_id": company_id,
                "name": r["name"],
                "inn": r["inn"],
                "iin": r["iin"],
                "globas_score": r["globas_score"],
                "checklist": r["checklist"],
                "html_report": make_html_report(r),  # ← добавили HTML-строку
            }
    raise HTTPException(status_code=404, detail="Компания не найдена")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
