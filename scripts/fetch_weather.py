import json, os, urllib.request, datetime

# ключ приходит из переменной окружения: её задаёт workflow из GitHub Secrets
# если секрет не создан — здесь будет KeyError, и запуск упадёт сразу 
KEY = os.environ["OWM_KEY"]

# список точек, которые робот опрашивает за один запуск
SPOTS = [
    {"id": "filevsky", "name": "Филёвский парк", "lat": 55.7400, "lon": 37.4619},
]

# заготовка итогового файла: время сборки + пустой контейнер под данные
result = {
    # время по UTC — часовой пояс временной машины Actions заранее неизвестен
    "updated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "spots": {}
}

for s in SPOTS:
    url = (f"https://api.openweathermap.org/data/2.5/weather"
           f"?lat={s['lat']}&lon={s['lon']}&appid={KEY}&units=metric&lang=ru")
    try:
        # GET-запрос к API; timeout — защита от вечного зависания,
        # with — соединение закроется само даже при ошибке
        with urllib.request.urlopen(url, timeout=30) as r:
            # ответ парсится из JSON и складывается в общий отчёт
            result["spots"][s["id"]] = {"name": s["name"], "weather": json.load(r)}
    except Exception as e:
        # сбой одной точки не останавливает робота: ошибка уходит в лог, цикл идёт дальше
        print(f"Ошибка для {s['name']}: {e}")

# папка создаётся заново на каждой чистой машине; exist_ok — не падать, если уже есть
os.makedirs("data", exist_ok=True)

# режим "w": файл перезаписывается целиком на каждом запуске,
# дальше workflow сам закоммитит его в репозиторий
with open("data/weather.json", "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False)

#в логе Actions — по нему проверяю, что робот отработал
print("Готово:", list(result["spots"].keys()))
