# Миграция модов на zapret2 (winws2.exe / zapret-discord-youtube v2.0.0)

Этот файл — **контракт переписывания** всех `.bat` стратегий в репозитории Zapret-Mods.
Он описывает, как каждый флаг v1 (`winws.exe`, семейство `--dpi-desync*`) переводится в
форму zapret2, и что делать с возможностями, у которых в zapret2 нет прямого аналога.

Источник истины — реальный рантайм `zapret-discord-youtube` **v2.0.0**:

| Файл | Что оттуда берётся |
| :--- | :--- |
| `general.bat` | каноническая структура v2-стратегии (преамбула, `--lua-init`, профили) |
| `general (*).bat` (24 шт.) | эталонный стиль записи профилей |
| `service.bat` | контракт преамбулы (`status_zapret`, `check_updates`, `load_game_filter`, `load_youtube_ws`, `load_user_lists`), парсер стратегии (`for /f` по файлу) и семантика переменных |
| `lua/blobs.lua` | **единственные** допустимые имена блобов |
| `lua/zapret-antidpi.lua` | фактические зарегистрированные desync-функции и их параметры |
| `bin/winws2.exe` (строки справки) | список типов payload (`--payload`) и `--filter-l7` |

---

## 1. Структура файла стратегии

### v1 (как было)

```bat
@echo off
chcp 65001 > nul
cd /d "%~dp0"
call service.bat status_zapret
call service.bat check_updates
call service.bat load_game_filter
echo:
set "BIN=%~dp0bin\"
set "LISTS=%~dp0lists\"
cd /d %BIN%
start "zapret: %~n0" /min "%BIN%winws.exe" --wf-tcp=... --wf-udp=... ^
--filter-tcp=... --dpi-desync=... --new ^
...
```

### v2 (как стало)

```bat
@echo off
chcp 65001 > nul
:: 65001 - UTF-8

cd /d "%~dp0"
call service.bat status_zapret
call service.bat check_updates
call service.bat load_game_filter
call service.bat load_youtube_ws
call service.bat load_user_lists
echo:

set "BIN=%~dp0bin\"
set "LISTS=%~dp0lists\"
set "LUA=%~dp0lua\"
cd /d %BIN%

start "zapret: %~n0" /min "%BIN%winws2.exe" --wf-tcp-out=... --wf-udp-out=... %YoutubeWSOptions% ^

--lua-init=@"%LUA%blobs.lua" ^
--lua-init=@"%LUA%zapret-lib.lua" ^
--lua-init=@"%LUA%zapret-antidpi.lua" ^

--template=i ^
--ipset-exclude="%LISTS%ipset-exclude.txt" --ipset-exclude="%LISTS%ipset-exclude-user.txt" ^
--new ^

--template=h ^
--hostlist-exclude="%LISTS%list-exclude.txt" --hostlist-exclude="%LISTS%list-exclude-user.txt" ^
--import=i ^
--new ^

%YoutubeWSProfile% ^
--name="Domain TLS" ^
--filter-tcp=80,443 ^
--hostlist="%LISTS%list-general.txt" ^
--import=h ^
--payload=tls_client_hello,http_req ^
--lua-desync=multisplit:pos=1:seqovl=568:seqovl_pattern=tls_4pda ^
--new
```

Обязательные элементы, которые проверяет `scripts/validate_mods.py`:

* первые строки — `@echo off` и `chcp 65001 > nul`;
* `cd /d "%~dp0"` до `set "BIN=..."`;
* все пять `call service.bat ...`, включая **`load_youtube_ws`**;
* `set "BIN/LISTS/LUA"` и `cd /d %BIN%`;
* стартовая строка `start "zapret: %~n0" /min "%BIN%winws2.exe" --wf-tcp-out=... --wf-udp-out=... %YoutubeWSOptions% ^`;
* блок из трёх `--lua-init=@...`;
* `%YoutubeWSProfile%` перед профилями;
* хотя бы один `--new`;
* ни `winws.exe`, ни `--dpi-desync*`, ни `%BIN_PATH%`;
* никаких незакрытых `%переменных%`, кроме санкционированных.

---

## 2. Таблица эквивалентности флагов

### 2.1 Обвязка запуска

| v1 | zapret2 | Комментарий |
| :--- | :--- | :--- |
| `winws.exe` | `winws2.exe` | другой бинарь, другой набор опций |
| `--wf-tcp=...` | `--wf-tcp-out=...` | для исходящих пакетов; `--wf-tcp-in` — входящие |
| `--wf-udp=...` | `--wf-udp-out=...` | то же |
| `--wf-l3=ipv4,ipv6` | `--wf-l3=ipv4,ipv6` | без изменений |
| — | `%YoutubeWSOptions%` | подставляется `service.bat load_youtube_ws`: `--wf-tcp-empty`, `--ipcache-hostname`, два `--lua-init` для WS |
| — | `%YoutubeWSProfile%` | профиль `GooglevideoWS` (или пусто, если режим `disabled`) |
| — | `--lua-init=@"%LUA%blobs.lua"` и т.д. | подключает блобы и библиотеку desync — **без этого `--lua-desync` не существует** |

### 2.2 Фильтры и списки

| v1 | zapret2 | Комментарий |
| :--- | :--- | :--- |
| `--filter-tcp=...` | `--filter-tcp=...` | синтаксис портов тот же, `~` = отрицание |
| `--filter-udp=...` | `--filter-udp=...` | |
| `--filter-l7=discord,stun` | `--filter-l7=discord,stun` | типы L7 те же |
| `--filter-l7=quic` | `--filter-l7=quic` | |
| `--hostlist="%LISTS%x.txt"` | `--hostlist="%LISTS%x.txt"` | можно несколько раз |
| `--hostlist-domains=a,b` | `--hostlist-domains=a,b` | inline-список сохранён без изменений |
| `--hostlist-exclude`, `--hostlist-exclude-domains` | одноимённые | |
| `--ipset="%LISTS%x.txt"` | `--ipset="%LISTS%x.txt"` | |
| `--ipset-ip=1.2.3.0/24,...` | `--ipset-ip=1.2.3.0/24,...` | inline-подсети сохранены (Roblox в Shizapret) |
| `--ipset-exclude`, `--ipset-exclude-user.txt` | одноимённые | |
| `--new` | `--new` | разделитель профилей |
| `--comment text` | — → `--name="text"` | `--comment` не нужен: у профиля есть `--name` |
| `--ip-id=zero` | модификатор `ip_id=zero` в строке `--lua-desync=` | был глобальным для профиля, стал параметром каждой функции |

Две семантические тонкости, которые видно в `general (*).bat` и которые применены здесь:

* **Исключения из списков.** `--template=i` объявляет исключения IpSet, `--template=h` — исключения HostList.
  Профиль с IpSet получает `--import=i`, профиль по доменам — `--import=h`; профиль «всё, кроме исключений»
  (filter-all) получает **оба** `--import=i --import=h`. Именно так v1-профили с
  `--hostlist-exclude + --ipset-exclude` одновременно (Shizapret filter-all, GameFilter по IpSet) сохраняют
  свои исключения.
* **`--dpi-desync-any-protocol=1` → `--payload=all` + `payload=all` в строке функции** применяется только
  к блокировкам GameFilter/игровых портов, как в upstream: иначе `fake`-функция игнорирует незнакомый
  payload, и стратегия молча ничего не делает.


### 2.3 Функции desync (`--dpi-desync=` → `--lua-desync=`)

Основная функция (`--dpi-desync=<func>`):

| v1 | zapret2 | Применяется к |
| :--- | :--- | :--- |
| `fake` | `--lua-desync=fake:blob=<блоб>` | TCP и UDP |
| `multisplit` | `--lua-desync=multisplit` | только TCP |
| `multidisorder` | `--lua-desync=multidisorder` (или `multidisorder_legacy` для точного порядка сегментов nfqws1) | только TCP |
| `fakedsplit` | `--lua-desync=fakedsplit` | только TCP |
| `fakeddisorder` | `--lua-desync=fakeddisorder` | только TCP |
| `hostfakesplit` | `--lua-desync=hostfakesplit` | только TCP |
| `split` | `--lua-desync=multisplit:pos=N` | одна точка разреза — частный случай multisplit |
| `split2` | `--lua-desync=fake` + `--lua-desync=multisplit:pos=2` | двухсегментный разрез; в zapret2 `split2` как функции нет |
| `disorder` | `--lua-desync=fakeddisorder:pos=1,sniext` | `disorder` в zapret2 отсутствует |
| `tamper` | `--lua-desync=udplen` (UDP), `http_domcase`/`http_hostcase` (HTTP) | отдельной `tamper` нет |
| `fake,multisplit` | две строки `--lua-desync=fake:...` и `--lua-desync=multisplit:...` | функции применяются последовательно |
| `fake,tamper` | `--lua-desync=fake:...` + `--lua-desync=udplen:increment=-2` | подмена + правка длины UDP |
| `fake,split` | `--lua-desync=fake:...` + `--lua-desync=multisplit:pos=2` | |
| `fake,fakedsplit` | `--lua-desync=fake:...` + `--lua-desync=fakedsplit:...` | |
| `fake,multidisorder` | `--lua-desync=fake:...` + `--lua-desync=multidisorder:...` | |
| `fake,hostfakesplit` | `--lua-desync=fake:...` + `--lua-desync=hostfakesplit:...` | |
| `udplen` | `--lua-desync=udplen` | |

Зарегистрированные функции `zapret-antidpi.lua` (полный список): `drop`, `send`, `pktmod`,
`http_domcase`, `http_hostcase`, `http_methodeol`, `http_unixeol`, `synack_split`, `synack`,
`wsize`, `wssize`, `tls_client_hello_clone`, `syndata`, `rst`, `fake`, `multisplit`,
`multidisorder`, `multidisorder_legacy`, `hostfakesplit`, `fakedsplit`, `fakeddisorder`,
`tcpseg`, `oob`, `udplen`, `dht_dn`. Плюс функции из `service.bat` WS-режима:
`wssize_first_retry`, `wssize_compensate` (файлы `wssize-retry.lua` / `wssize-compensate.lua`).

### 2.4 Параметры функции

| v1 | zapret2 | Носитель |
| :--- | :--- | :--- |
| `--dpi-desync-split-pos=1,midsld` | `pos=1,midsld` | `--lua-desync=multisplit:pos=...` |
| `--dpi-desync-split-seqovl=681` | `seqovl=681` | параметр multisplit/multidisorder/fakedsplit |
| `--dpi-desync-split-seqovl-pattern="%BIN%x.bin"` | `seqovl_pattern=<символ блоба>` | **не путь к файлу**, а имя из `blobs.lua` |
| `--dpi-desync-repeats=N` | `repeats=N` | |
| `--dpi-desync-fake-tls="%BIN%x.bin"` | `blob=<символ блоба>` в строке `fake`/`send` | |
| `--dpi-desync-fake-quic="%BIN%x.bin"` | `blob=quic_*` в профиле с `--payload=quic_initial` | |
| `--dpi-desync-fake-http` / `-discord` / `-stun` / `-unknown-udp` | соответствующий `--payload=` + строка `fake:blob=...` | тип пейлоада задаётся один раз на блок |
| `--dpi-desync-any-protocol=1` | `--payload=all` (на блок) + `payload=all` на каждой строке `--lua-desync` | иначе функция не сработает на незнакомом протоколе |
| `--dpi-desync-autottl=2` | `ip_autottl=2,3-20` | формат `delta,min-max` (обязателен) |
| `--dpi-desync-fooling=ts` | `tcp_ts=-600000` | временная метка уезжает в прошлое |
| `--dpi-desync-fooling=md5sig` | `tcp_md5` | добавляет TCP-опцию MD5 |
| `--dpi-desync-fooling=badseq` | `tcp_seq=-10000` | nfqws1 добавлял `-10000`; v2 требует явного значения |
| `--dpi-desync-fooling=badsum` | `badsum` | |
| `--dpi-desync-fooling=datagap` | — **аналога нет**, см. §4 | |
| `--dpi-desync-cutoff=n2` | `--out-range=-n2` | «первые 2 пакета»; `n3`→`-n3`, `n4`→`-n4`, `n5`→`-n5` |
| `--dpi-desync-cutoff=d8` | `--out-range=-d8` | 8-й пакет с данными и ранее |
| `--dpi-desync-hostfakesplit-mod=host=www.google.com` | `host=www.google.com` | параметр `hostfakesplit` |
| `--dpi-desync-hostfakesplit-mod=host=x,altorder=1` | `host=x` | `altorder` в v2 нет, см. §4 |
| `--dpi-desync-fakedsplit-pattern=0x00` | `pattern=<блоб>` (или значение по умолчанию — нули) | |
| `--dpi-desync-fake-tls-mod=rnd,dupsid,sni=www.google.com` | `tls_mod=rnd,dupsid,sni=www.google.com` | те же модификаторы TLS |
| `--dpi-desync-ttl=N` | `ip_ttl=N` | |
| `--dpi-desync-fwmark=...` | `fwmark=...` | |

### 2.5 Типы payload (`--payload=`)

Допустимы только типы, известные `winws2.exe`:
`tls_client_hello`, `tls_server_hello`, `dtls_client_hello`, `dtls_server_hello`, `quic_initial`,
`http_req`, `http_reply`, `dht`, `discord_ip_discovery`, `stun`, `xmpp_*`, `dns_query`,
`dns_response`, `mtproto_initial`, `bt_handshake`, `utp_bt_handshake`, плюс агрегаты
`http`, `tls`, `dtls`, `quic`, `wireguard`, `discord`, `xmpp`, `dns`, `mtproto`, `bt`, `utp_bt`,
`unknown`, `all`, `empty`.

Соответствие старым `--dpi-desync-fake-*`:

| v1 | v2 |
| :--- | :--- |
| `--dpi-desync-fake-tls` | `--payload=tls_client_hello` |
| `--dpi-desync-fake-http` | `--payload=http_req` |
| `--dpi-desync-fake-quic` | `--payload=quic_initial` |
| `--dpi-desync-fake-discord` | `--payload=discord_ip_discovery` |
| `--dpi-desync-fake-stun` | `--payload=stun` |
| `--dpi-desync-fake-unknown-udp` | `--payload=unknown` или `--payload=all` |
| `--dpi-desync-any-protocol=1` | `--payload=all` |

---

## 3. Блобы (`lua/blobs.lua`) — единственный источник имен

Допустимы **только** эти символы (логическое имя → файл в `bin/`):

```
ACTIVE_DISCORD   ACTIVE_GAME_UDP.bin          ACTIVE_GAME      ACTIVE_GAME_UDP.bin
quic_4pda        quic_5ka      quic_lemana    quic_rutube      quic_steam_chat
quic_steamcomm   quic_steamstatic  quic_tencent  quic_google    quic_google2   quic_google3
stun             stun2
tls_4pda         tls_5ka       tls_awswaf     tls_onetrust     tls_sochi_park
tls_steam_chat   tls_steamstatic  tls_teamspeak  tls_google     tls_google2    tls_google3
tls_sferum
```

| В v1 (путь) | В v2 (символ) |
| :--- | :--- |
| `%BIN%tls_clienthello_www_google_com.bin` | `tls_google` |
| `%BIN%tls_clienthello_www_google_com_2.bin` | `tls_google2` |
| `%BIN%tls_clienthello_max_ru.bin` | `tls_onetrust` |
| `%BIN%tls_clienthello_4pda_to.bin` | `tls_4pda` |
| `%BIN%quic_initial_www_google_com.bin` | `quic_google` |
| `%BIN%quic_initial_4pda_to.bin` | `quic_4pda` |
| `%BIN%ACTIVE_DISCORD_UDP.bin` | `ACTIVE_DISCORD` |
| `%BIN%ACTIVE_GAME_UDP.bin` | `ACTIVE_GAME` |
| `%BIN%stun.bin` / `stun2.bin` | `stun` / `stun2` |
| `%BIN%4pda.bin` | **файла нет** → заменён на `tls_4pda` |
| `%BIN%quic_initial_dbankcloud_ru.bin` | **блоба нет** (файл есть только в Gaming-Fix) → заменён на `ACTIVE_DISCORD` (голос) / `quic_google` (QUIC) / `ACTIVE_GAME` (игровой UDP) |
| `0x00000000` (inline нули) | inline-блоб `zero4` через `--blob=zero4:0x00000000` |

> Inline-блоб нужно объявлять глобально (`--blob=zero4:0x00000000` сразу после `start`), иначе
> имя `zero4` не определено. В мигрированных модах `zero4` не используется — вместо него
> статические блобы, чтобы не плодить глобальные определения.

---

## 4. Возможности, у которых нет аналога в zapret2 (и чем заменены)

| v1-возможность | Почему убрано | Замена в этом репозитории |
| :--- | :--- | :--- |
| `--dpi-desync-fooling=datagap` | В `zapret-lib.lua::apply_fooling` и в `zapret-antidpi.lua` нет такого параметра, у `fake`/`multisplit` нет поля `datagap` | `tcp_seq=-10000` + `tcp_ts=-600000` (эффект «дыры» для DPI даёт сдвиг последовательности) — файлы `EA (ALT 2)` |
| `--dpi-desync-fake-tls=^!` (пустой фейк) | `fake:` требует непустой блоб; `blob` обязателен | `fake:blob=<tls-блоб>:tls_mod=rnd,dupsid,sni=...` или `zero4`-подобный inline-блоб |
| `--dpi-desync-fake-tls-mod=...` без `--dpi-desync-fake-tls` | В v1 это «сгенерируй фейк на лету». В v2 `tls_mod` — параметр существующего блоба | `fake:blob=tls_google:tls_mod=rnd,dupsid,sni=...` (базовый блоб + генерация SNI) |
| `--dpi-desync=split2` | функции `split2` нет | `fake` + `multisplit:pos=2` (`Minecraft (ALT 8)`) |
| `--dpi-desync=disorder` | функции `disorder` нет | `fakeddisorder:pos=1,sniext` (контрольный фейк + обратный порядок сегментов) — `EA (ALT)` |
| `--dpi-desync=tamper` (TCP) | функции `tamper` нет; в v2 есть только `udplen` (UDP) и HTTP-функции `http_domcase`/`http_hostcase`/`http_methodeol` | для UDP — `udplen:increment=-2`; для TCP — `multisplit` (`Minecraft (ALT 8)`) |
| `--dpi-desync-hostfakesplit-mod=...altorder=1` | параметр `altorder` не реализован в `hostfakesplit` | обычный `hostfakesplit` (`EA`, `EA (ALT 2)`) |
| `--dpi-desync-cutoff=n<N>` как отдельный флаг | в v2 это range-фильтр LUA-пакета | `--out-range=-n<N>` на блоке |
| `--wf-l3=ipv4,ipv6` для всех стратегий | в v2 `--wf-l3` есть, но `--wf-tcp-out/--wf-udp-out` уже задают L4; IpSet-стратегии v2 его не используют | оставлен только там, где был явно нужен (`Minecraft (ALT 8)`) |
| `--ip-id=zero` (глобально на профиль) | отглобализовано | `ip_id=zero` в каждой строке `--lua-desync` |
| `--dpi-desync-fake-unknown-udp=dankcloud` и вообще `quic_initial_dbankcloud_ru.bin` | Блоба с таким содержимым нет в `blobs.lua` v2.0.0 | Голос/QUIC → `ACTIVE_DISCORD` / `quic_google`; игровой UDP → `ACTIVE_GAME` |
| `4pda.bin` | Файла нет в v2-bin | `tls_4pda` (тот же профиль «4pda») |
| `--dpi-desync-fake-tls=0x00000000` (нулевой фейк) | нет inline-нулевого блоба по умолчанию | `--blob=zero4:0x00000000` + `fake:blob=zero4` — в модах не применяется, заменено статическим `tls_4pda` |
| `--comment` | не часть командной строки winws2 | `--name="..."` |
| `if not exist "%BIN%cygwin1.dll" call service.bat bin` | `service.bat` v2 не содержит метки `:bin` (подкоманда удалена) | убрано; проверка целостности — задача `status_zapret` |
| `%BIN_PATH%` | в v2 определяется только локально внутри `service.bat` (`:status`, `:install`, `:diagnostics`), в стратегии не виден | `%BIN%` (`Minecraft (ALT 8)`) |
| `call service.bat load_user_lists` позднее `set "BIN=..."` | Порядок v1; в v2 преамбула идёт до `set` | строго канонический порядок `general.bat` |

---

## 4a. Дубликаты и различающиеся варианты

В v1 две пары файлов были **побайтово идентичны**. Рантайм v2 (`service.bat`, парсер стратегии)
читает `.bat` и ищет в нём строку `start ... winws2.exe`; файл-обёртка вида
`call "Другой.bat"` такой строки не содержит и ломает установку службы. Поэтому обёртки не
используются — варианты сделаны содержательно различными:

| v1 | Было | Стало |
| :--- | :--- | :--- |
| `Dota (Alt).bat` / `Dota (Alt 2).bat` | идентичны (SHA `66762E98…`) | `Dota (Alt)` — `multisplit:pos=2:seqovl=512`; `Dota (Alt 2)` — `multisplit:pos=1:seqovl=568` (другая точка разреза, как `general (ALT2)` vs `general.bat`) |
| `Fortnite/general (ALT9.1).bat` / `general (ALT9.1.1).bat` | идентичны (SHA `FEE4936C…`) | `ALT9.1` — профили Epic STUN UPD/TCP + `quic_google`; `ALT9.1.1` — без TCP-STUN, STUN через `ACTIVE_GAME` + `ip_autottl` (меньше профилей) |

Оба файла в каждой паре остаются настоящими, самостоятельно исполняемыми стратегиями, а не
алиасами: это прямо записано в шапке соответствующего `.bat`.


---

## 5. Манифесты

`mod.json` переведён на схему **`zapret-zen-mod-v2`**:

```json
{
  "schema": "zapret-zen-mod-v2",
  "core": "zapret2",
  "min_app_version": "2.0.0",
  "id": "...", "name": "...", "description": "...", "author": "...", "version": "...",
  "category": "...", "source_url": "...", "source_type": "zapret_bundle",
  "emoji": "...", "isolated_profile": true,
  "settings": {
    "ipset_mode": "any",
    "game_mode": "tcpudp",
    "youtube_ws_mode": "ws-disorder"
  },
  "welcome": "..."
}
```

* `settings.ipset_mode` ∈ `loaded|none|any`;
* `settings.game_mode` ∈ `disabled|tcp|udp|tcpudp`;
* `settings.youtube_ws_mode` ∈ `disabled|ws-fake|ws-disorder|ws-disorder2` — добавлен только модам,
  которые поставляют полноценный набор профилей (Domain/IP/GameFilter): `Dota-2`,
  `Minecraft-Fix`, `Gaming-Fix`, `Fortnite`, `Shizapret-Mod`. У модов без стратегий
  (`Canva`, `Dungeons-And-Dragons`, `Linux-Fix`) и у `Streamings-Fix` (без профилей) настройка
  не добавляется — там WS-режим не на что влиять.
* `zapret-hub-mod.json` — сторонний формат, семантика не тронута; проверяется только валидность JSON.

---

## 6. Проверка

```bash
# контракт v2 (нужен рантайм с lua/blobs.lua и lua/zapret-antidpi.lua)
python scripts/validate_mods.py --root . --runtime /path/to/zapret-discord-youtube

# JSON всех манифестов
for f in */mod.json */zapret-hub-mod.json; do python -m json.tool "$f" > /dev/null; done

# отсутствие v1
grep -rIE 'winws\.exe|--dpi-desync' --include='*.bat' .   # пусто
```

Дополнительно каждая стратегия прогоняется через парсер Zapret-Zen
(`zapret_zen.services.strategy_parser.parse_strategy_text`) с подстановкой `%BIN%/%LISTS%/%LUA%`
на путь рантайма: `exe_name == "winws2.exe"`, ноль токенов с `%` и `"`, минимум один `--new`.
