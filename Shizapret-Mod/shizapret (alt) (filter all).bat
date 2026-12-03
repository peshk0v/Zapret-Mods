@echo off
chcp 65001 > nul
:: 65001 - UTF-8
::
:: SHIZAPRET MOD
::
:: https://github.com/Flowseal/zapret-discord-youtube
:: https://github.com/Flowseal/zapret-discord-youtube/discussions/3279
:: https://github.com/bol-van/rulist
:: filter-all variant of shizapret (alt), Roblox subnets kept inline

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

start "zapret: %~n0" /min "%BIN%winws2.exe" --wf-tcp-out=80,443,2053,2083,2087,2096,8443,%GameFilterTCP% --wf-udp-out=443,19294-19344,49152-65535,50000-50100,%GameFilterUDP% %YoutubeWSOptions% ^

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
--name="Quic" ^
--filter-udp=443 ^
--import=i ^
--payload=quic_initial ^
--lua-desync=fake:blob=quic_google:repeats=6 ^
--new ^
--name="Discord Voice" ^
--filter-udp=19294-19344,50000-50100 ^
--filter-l7=discord,stun ^
--import=i ^
--payload=discord_ip_discovery,stun ^
--lua-desync=fake:blob=ACTIVE_DISCORD:repeats=6 ^
--new ^
--name="Discord" ^
--filter-tcp=2053,2083,2087,2096,8443 ^
--hostlist-domains=discord.media ^
--import=h ^
--payload=tls_client_hello ^
--lua-desync=hostfakesplit:host=www.google.com:tcp_ts=-600000:repeats=4 ^
--new ^
--name="Youtube" ^
--filter-tcp=443 ^
--hostlist="%LISTS%list-google.txt" ^
--import=h ^
--payload=tls_client_hello ^
--lua-desync=hostfakesplit:host=www.google.com:tcp_ts=-600000:ip_id=zero ^
--new ^
--name="List" ^
--filter-tcp=80,443 ^
--import=i ^
--payload=tls_client_hello ^
--lua-desync=hostfakesplit:host=ozon.ru:tcp_ts=-600000:tcp_md5:repeats=4 ^
--new ^
--name="IP Quic" ^
--filter-udp=443 ^
--import=i ^
--payload=quic_initial ^
--lua-desync=fake:blob=quic_google:repeats=6 ^
--new ^
--name="IP TLS" ^
--filter-tcp=80,443,8443 ^
--import=i ^
--payload=tls_client_hello ^
--lua-desync=hostfakesplit:host=ozon.ru:tcp_ts=-600000:repeats=4 ^
--new ^
--name="GameFilter TCP" ^
--filter-tcp=80,443,%GameFilterTCP% ^
--import=i ^
--payload=tls_client_hello ^
--lua-desync=hostfakesplit:host=ozon.ru:tcp_ts=-600000:repeats=4 ^
--payload=all ^
--lua-desync=hostfakesplit:host=ozon.ru:tcp_ts=-600000:repeats=4:payload=all ^
--out-range=-n3 ^
--new ^
--name="GameFilter UDP" ^
--filter-udp=49152-65535,%GameFilterUDP% ^
--ipset-ip=103.140.28.0/23,128.116.0.0/17,141.193.3.0/24,205.201.62.0/24,2620:2b:e000::/48,2620:135:6000::/40,2620:135:6004::/48,2620:135:6007::/48,2620:135:6008::/48,2620:135:6009::/48,2620:135:600a::/48,2620:135:600b::/48,2620:135:600c::/48,2620:135:600d::/48,2620:135:600e::/48,2620:135:6041::/48 ^
--import=i ^
--payload=all ^
--lua-desync=fake:blob=ACTIVE_GAME:repeats=12:payload=all ^
--out-range=-n2 ^
--new
