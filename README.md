# BalkanMIDI-Bench

Бенчмарк для кодовых агентов (Claude Code, Codex CLI, Hermes Agent): сочинить балканскую народную музыку в виде MIDI. Результаты, плееры и описание метрик — в `report/index.html`, слепое прослушивание — в `report/listen.html`.

## Как устроен

- **Задания** (`tasks.yaml`). Восемь жанров: ръченица, лесното, копаница, дайчово хоро, пайдушко, чочек, коло, севдалинка. Каждый в двух режимах. В открытом агенту называют только жанр, и он сам должен знать размер, группировку долей, лад и инструменты. В режиме по спецификации всё задано, проверяется точность.
- **Данные** (`data/refs`). 331 балканская мелодия и 522 западноевропейские из ABC-коллекции Джона Чемберса, переведённые в MIDI. Первые служат эталоном стиля, вторые — контролем.
- **Метрики** (`bmb/score.py`, `bmb/features.py`). Шесть осей от 0 до 100: контракт, ритм (размер, группировка 2 и 3, темп), лад, состав, стиль (модель «балканская / не балканская» по мелодии), правдоподобие (статистики мелодии в диапазоне корпуса). Плюс время, стоимость и разнообразие.
- **Якоря**. Настоящие мелодии того же танца, западноевропейские мелодии и случайные ноты проходят через тот же код. По ним видно, что шкала отличает настоящее от ненастоящего.

## Запуск

```bash
uv venv .venv && uv pip install --python .venv/bin/python mido pretty_midi numpy pandas scikit-learn matplotlib soundfile pyyaml jinja2 setuptools
uv pip install --python .venv/bin/python --no-deps tinysoundfont
git clone https://github.com/sshlien/abcmidi third_party/abcmidi && (cd third_party/abcmidi && ./configure && make abc2midi)
# SoundFont: assets/GeneralUser-GS.sf2 (github.com/mrbumpy409/GeneralUser-GS)

.venv/bin/python -I bmb/fetch_refs.py data/refs third_party/abcmidi/abc2midi   # корпус
.venv/bin/python bmb/run_agents.py --agents claude codex hermes --reps 2        # агенты
.venv/bin/python bmb/score.py                                                   # results/runs.csv
.venv/bin/python bmb/report.py                                                  # report/
```

Команды запуска агентов лежат в `agents.yaml`. Готовые запуски пропускаются, так что агента или повторы можно добавить позже. Каждый запуск сохраняется в `runs/<агент>/<жанр>_<режим>_r<N>/`: MIDI, заметки агента, его скрипты, промпт и лог.

## Что не проверено

- Codex CLI и Hermes Agent не запускались: на машине нет их ключей. Команды для них в `agents.yaml` написаны по документации и не проверены.
- Метрики символьные и не заменяют слух. Страница слепого прослушивания собрана, оценок людей пока нет.
- Два запуска Claude (севдалинка по спецификации) оборвались на лимите аккаунта и исключены из подсчёта (`infra_error` в `meta.json`). Чтобы перезапустить, удалите их папки в `runs/claude/` и повторите `run_agents.py`.
