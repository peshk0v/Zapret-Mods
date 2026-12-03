<div align="center">

# 🛠️ Zapret-Mods

Полезные модификации для **[FluxRoute](https://github.com/klondike0x/FluxRoute)**, **[Zapret-Zen](https://github.com/peshk0v/Zapret-Zen)**, **[Zapret-Hub-Continuation](https://github.com/klondike0x/zapret-hub-continuation)** и **[Zapret-Discord-Youtube](https://github.com/Flowseal/zapret-discord-youtube)** (начиная с **v2.0.0 / `winws2.exe`**), совместимые со всеми системами.

> ⚠️ Все `.bat`-стратегии переписаны под **zapret2** (`winws2.exe`). Старая ветка zapret1 (`winws.exe`) не поддерживается — см. [MIGRATION-zapret2.md](MIGRATION-zapret2.md).

[![Stars](https://img.shields.io/github/stars/peshk0v/Zapret-Mods?style=for-the-badge&color=ffca28&logo=github)](https://github.com/peshk0v/Zapret-Mods/stargazers)
[![Views](https://img.shields.io/endpoint?url=https://hits.dwyl.com/peshk0v/Zapret-Mods.json&style=for-the-badge&color=42a5f5&label=Views)](https://github.com/peshk0v/Zapret-Mods)
[![Latest Release](https://img.shields.io/github/v/release/peshk0v/Zapret-Mods?style=for-the-badge&color=66bb6a&logo=github)](https://github.com/peshk0v/Zapret-Mods/releases/latest)


</div>

## 📦 Доступные Модификации

Загрузить модификации вы можете из таблицы ниже или через релизы репозитория:

| Модификация | Описание | Подробнее | Скачать |
| :--- | :--- | :---: | :---: |
| ⛏️ **Minecraft Fix** | Обход замедления Minecraft-сервисов и серверов | [README](Minecraft-Fix/README.md) | [Release](https://github.com/peachoff/Zapret-Hub-Mods/releases/tag/Minecraft-Fix) |
| 🎮 **GAMING Fix** | Обход замедления игровых сервисов | [README](Gaming-Fix/README.md) | [Release](https://github.com/peachoff/Zapret-Hub-Mods/releases/tag/Gaming-Fix) |
| 🎨 **Canva** | Обход замедления Canva и Affinity | [README](Canva/README.md) | [Release](https://github.com/peachoff/Zapret-Hub-Mods/releases/tag/Canva) |
| 🎧 **Streamings Fix** | Обход замедления Spotify и SoundCloud `#deprimo` | [README](Streamings-Fix/README.md) | [Release](https://github.com/peachoff/Zapret-Hub-Mods/releases/tag/Streamings-Fix) |
| 🐧 **Linux Fix** | Обход замедлений, связанных с Linux-сервисами | [README](Linux-Fix/README.md) | [Release](https://github.com/peachoff/Zapret-Hub-Mods/releases/tag/Linux-Fix) |
| 🎲 **Dungeons-And-Dragons** | Обход замедления ресурсов D&D | [README](Dungeons-And-Dragons/README.md) | [Release](https://github.com/peachoff/Zapret-Hub-Mods/releases/tag/Dungeons-And-Dragons) |
| 🩻 **Dota 2** | Обход замедления Dota 2 в России | [README](Dota-2/README.md) | [Release](https://github.com/peachoff/Zapret-Hub-Mods/releases/tag/Dota-2) |
| 🔫 **Fortnite** | Обход замедления Fortnite и Epic Games Store | [README](Fortnite/README.md) | [Release](https://github.com/peachoff/Zapret-Hub-Mods/releases/tag/Fortnite) |

---

## ⚙️ Инструкция по установке

<details>
<summary><b>🔹 FluxRoute</b> (Нажмите для раскрытия)</summary>

<br>

1. Установите [FluxRoute](https://github.com/klondike0x/FluxRoute).
2. Откройте вкладку `Моды` и нажмите `⟳ GitHub`.
3. Укажите репозиторий [Zapret-Mods](https://github.com/peshk0v/Zapret-Mods).
4. После синхронизации выберите нужную модификацию и включите её.

</details>

<details>
<summary><b>🔹 Zapret-Zen & Hub</b> (Нажмите для раскрытия)</summary>

<br>

1. Установите клиент [Zapret-Zen](https://github.com/peshk0v/Zapret-Zen) или [Zapret-Hub-Continuation](https://github.com/klondike0x/zapret-hub-continuation).
2. Скачайте архив нужного мода с суффиксом `_zen` или `_hub` (в зависимости от клиента) из [Релизов](https://github.com/peachoff/Zapret-Mods/releases).
3. Перейдите во вкладку `Модификации` в интерфейсе программы и добавьте скачанный архив.

</details>

<details>
<summary><b>🔹 Zapret-Discord-Youtube (v2.0.0 и новее)</b> (Нажмите для раскрытия)</summary>

<br>

> Нужна версия zapret с **`winws2.exe`** (zapret2, v2.0.0+). Для старых сборок с `winws.exe`
> моды не подойдут.

**Вариант 1 (Автоматический):**
* Воспользуйтесь утилитой [Zapret-Modifications-Patcher](https://github.com/peshk0v/Zapret-Mods-Patcher#%D0%91%D1%8B%D1%81%D1%82%D1%80%D0%B0%D1%8F-%D1%83%D1%81%D1%82%D0%B0%D0%BD%D0%BE%D0%B2%D0%BA%D0%B0-%D0%BC%D0%BE%D0%B4%D0%B0).

**Вариант 2 (Ручной):**
1. Скачайте `.zip` архив нужного мода (без суффикса `_hub`) из [Релизов](https://github.com/peachoff/Zapret-Mods/releases).
2. Разархивируйте `.bat` файлы в корневую папку `zapret` (рядом с `service.bat` и `winws2.exe`).
3. Содержимое файлов из папки `lists` перенесите в соответствующие файлы в папке `lists` вашего клиента `zapret`. Файлы `*-user.txt` при необходимости создаются самим `service.bat`.

</details>

### 📁 Форматы архивов в релизах

| Имя архива | Назначение |
| :--- | :--- |
| `Название.zip` | Совместимо с **[Zapret-Discord-Youtube](https://github.com/Flowseal/zapret-discord-youtube)** v2.0.0+ (`winws2.exe`) |
| `Название_hub.zip` | Совместимо с **[Zapret-Hub-Continuation](https://github.com/klondike0x/zapret-hub-continuation)** |
| `Название_flux.zip` | Совместимо с **[FluxRoute](https://github.com/klondike0x/FluxRoute)** — *CI этот архив пока не собирает, см. «Как добавить свой мод»* |
| `Название_zen.zip` | Совместимо с **[Zapret-Zen](https://github.com/topics/zapret-zen)** (манифест `mod.json`, схема `zapret-zen-mod-v2`, `core: zapret2`) |

---

<details>
<summary><b>🚀 Как добавить свой мод в каталог сообщества</b> (Нажмите для раскрытия)</summary>

<br>

Каталог открыт для контрибьюторов. Чтобы добавить мод:
1. Форкните репозиторий `peshk0v/Zapret-Mods`
2. Создайте папку с названием мода в корне репозитория
3. Добавьте:
   * `mod.json` с метаданными (схема `zapret-zen-mod-v2`, `"core": "zapret2"`)
   * `lists/` с нужными списками
   * *(опционально)* `*.bat` скрипты запуска под `winws2.exe`
4. Создайте Pull Request

**Требования к моду для каталога сообщества:**
* Наличие валидного `mod.json` со всеми обязательными полями, `"schema": "zapret-zen-mod-v2"`,
  `"core": "zapret2"` и `"min_app_version"`; `settings` только из допустимых ключей
  (`ipset_mode`, `game_mode`, `youtube_ws_mode`) с допустимыми значениями
* Корректная структура `lists/` (листы должны содержать валидные домены/IP)
* `.bat`-скрипты запускают `winws2.exe`, используют `--lua-desync` и блобы из `lua/blobs.lua`;
  `winws.exe` и `--dpi-desync*` запрещены. Контракт — [MIGRATION-zapret2.md](MIGRATION-zapret2.md)
* `python scripts/validate_mods.py` проходит без ошибок (этот же шаг выполняется в CI)
* Наличие `README.md` в папке мода с описанием
* Мод не должен конфликтовать с уже существующими модами в каталоге

</details>

---

<div align="center">

<img width="431" height="114" alt="pshkv" src="https://github.com/user-attachments/assets/28a5ce57-38fe-4e2f-9698-14789cc8c75e" />

</div>
