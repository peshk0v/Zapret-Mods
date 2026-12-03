@echo off
chcp 65001 > nul
:: 65001 - UTF-8
::
:: SHIZAPRET MOD
::
:: https://github.com/Flowseal/zapret-discord-youtube
:: https://github.com/Flowseal/zapret-discord-youtube/discussions/3279
:: https://github.com/bol-van/rulist
:: filter-all variant: no hostlist/ipset include lists, exclusions come from
:: the --template=i / --template=h exclusions only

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

start "zapret: %~n0" /min "%BIN%winws2.exe" --wf-tcp-out=80,443,2053,2083,2087,2096,8443,%GameFilterTCP% --wf-udp-out=443,1400,3478-3482,3484,3488,3489,3491-3493,3495-3497,19294-19344,50000-50100,49152-65535,%GameFilterUDP% %YoutubeWSOptions% ^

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
--filter-l7=quic ^
--import=i ^
--payload=quic_initial ^
--lua-desync=fake:blob=quic_google:repeats=11 ^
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
--lua-desync=fake:blob=tls_4pda:tcp_seq=-10000:repeats=8 ^
--lua-desync=fakedsplit:pos=1:seqovl=681:seqovl_pattern=tls_google ^
--new ^
--name="Youtube" ^
--filter-tcp=443 ^
--hostlist="%LISTS%list-google.txt" ^
--import=h ^
--payload=tls_client_hello ^
--lua-desync=fake:blob=tls_google:tcp_seq=-10000:ip_id=zero:repeats=8 ^
--lua-desync=fakedsplit:pos=1:seqovl=681:seqovl_pattern=tls_google ^
--new ^
--name="List" ^
--filter-tcp=80,443 ^
--import=i ^
--payload=tls_client_hello ^
--lua-desync=fake:blob=tls_4pda:tcp_seq=-10000:repeats=8 ^
--lua-desync=fakedsplit:pos=1:seqovl=664:seqovl_pattern=tls_onetrust ^
--payload=http_req ^
--lua-desync=fake:blob=tls_onetrust:tcp_seq=-10000:repeats=8 ^
--lua-desync=fakedsplit:pos=1:seqovl=664:seqovl_pattern=tls_onetrust ^
--new ^
--name="IP Quic" ^
--filter-udp=443 ^
--import=i ^
--payload=quic_initial ^
--lua-desync=fake:blob=quic_google:repeats=11 ^
--new ^
--name="IP TLS" ^
--filter-tcp=80,443,8443 ^
--import=i ^
--payload=tls_client_hello ^
--lua-desync=fake:blob=tls_4pda:tcp_seq=-10000:repeats=8 ^
--lua-desync=fakedsplit:pos=1:seqovl=664:seqovl_pattern=tls_onetrust ^
--payload=http_req ^
--lua-desync=fake:blob=tls_onetrust:tcp_seq=-10000:repeats=8 ^
--lua-desync=fakedsplit:pos=1:seqovl=664:seqovl_pattern=tls_onetrust ^
--new ^
--name="GameFilter TCP" ^
--filter-tcp=80,443,%GameFilterTCP% ^
--import=i ^
--payload=tls_client_hello ^
--lua-desync=fake:blob=tls_4pda:tcp_seq=-10000:repeats=8 ^
--lua-desync=fakedsplit:pos=1:seqovl=664:seqovl_pattern=tls_onetrust ^
--payload=all ^
--lua-desync=fake:blob=tls_4pda:tcp_seq=-10000:repeats=8:payload=all ^
--lua-desync=fakedsplit:pos=1:seqovl=664:seqovl_pattern=tls_onetrust ^
--new ^
--name="GameFilter UDP" ^
--filter-udp=49152-65535,%GameFilterUDP% ^
--import=i ^
--payload=all ^
--lua-desync=fake:blob=ACTIVE_GAME:repeats=8:payload=all ^
--out-range=-d8 ^
--new
