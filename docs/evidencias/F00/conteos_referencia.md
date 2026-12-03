Estado: Acreditado — salida literal de un comando ejecutado por el agente (Observado)

# F00 — Recuentos de referencia (sin Spark)

Calcula filas, SHA-256 y partidas por año con el módulo csv de Python y escribe docs/expected_counts.json. Esto demuestra los recuentos de origen y que R4 cuadra en los datos reales; no demuestra nada sobre las tablas Delta (se comprueban en F03–F05).

Fecha: 2026-12-03 03:36:54 +0100 · Código de salida: 0

```bash
docker exec -w /opt/proyecto nexus-jupyter python3 scripts/verify.py --generar-referencia --dataset todos
```

```text
== dataset real: 14 ficheros
fichero                              filas  sha256
champions_2020_main_event.csv           92  14f1fff10eb234fd1264f179b8ccdd35a539c4feaae0c968e83feaa1a55592e3
champions_2021_main_event.csv           94  ea5d640d6783ca7e8584822909830c5e723adc3d187a5009960b9e6f2b8c349d
champions_2022_main_event.csv          103  49cc3c7da2ec6a2c06318d4cf6809f1a1d62236cabfb56b586e60ea4ccfc0ea2
champions_2023_main_event.csv           98  87ecf2e064b11f51453a483cbfcfc610db8008b12cd7a90124c8ea2336e19b45
champions_2024_main_event.csv          104  1341e2438c4a1abb4b3516bf8babc58960cb8cabb7a340867eab0326fa78d025
champions_2025_main_event.csv          109  cb903307ac432ac148a01cdbd25f62c45fc12efefb3572627c11911402968557
champions_2026_main_event.csv          108  3543256cf51c859043a5a697a34da47580533bd946cdd2cff9121836706172f2
teams_2020_main_event.csv               16  54f628cc69d9ee1cb7318d2e5de59a044142ab870ea07f9f46d06981e94597f7
teams_2021_main_event.csv               16  b65b1860c5fabed7a7f4e2c95b3e73941776b4e7ef035ad4435c485a91a4dcf1
teams_2022_main_event.csv               16  6d0c4854dcb82bcae313a937c8396a75e15dc3ce8d429dd02fa08187d6ffc2c2
teams_2023_main_event.csv               16  fd2027e50b1836dccc60a6ca8bb74129ee67bdbc38130b07004933b9b9a84be0
teams_2024_main_event.csv               16  0340df1af0e8e1f8c3ca099e6a07c28d2654003a656e18b3ee52271c5ea4f8eb
teams_2025_main_event.csv               16  f97215c4326f800cc5b1828732d3b0796654279d581c4c324fee2e094aa72781
teams_2026_main_event.csv               16  473df5311acc93ec07fea84b38238e0f2fb3abcc6c4a90a8f4e0f972fdcc4d26
año    equipos  camp. baneados part.(eq) part.(camp)  R4
2020        16     92        3      76.0        76.0  cuadra
2021        16     94        2      83.0        83.0  cuadra
2022        16    103        3      80.0        80.0  cuadra
2023        16     98        4      79.0        79.0  cuadra
2024        16    104        2      82.0        82.0  cuadra
2025        16    109        7      80.0        80.0  cuadra
2026        16    108        5      76.0        76.0  cuadra
== dataset sample: 14 ficheros
fichero                              filas  sha256
champions_2020_main_event.csv           22  be6138b488db0a23220cbe2b3d7031b364a090b2a98842c1cd76b53b9579949d
champions_2021_main_event.csv           23  177be719e648900e6ff3de308cb9bb1d1faffe123327468ed86067ecd2954dc5
champions_2022_main_event.csv           21  7f8ef2ff7e8c682d8e4942ea9a6e6596e3f377c4e96554749a5f9e03ad5dbe56
champions_2023_main_event.csv           22  f2bcd70fa948417e5ed715e81f2a7712c2ce02fded30cf64157f621099e2b31b
champions_2024_main_event.csv           23  b310242a0e633791d00e90f05d042a90a5a5e68e86f4bca2a13cdbd05fc451bf
champions_2025_main_event.csv           21  e6136d4f2d67829b5fa27445b2af4e0dad8d48433e4ced15a6e5620c1f13c4c3
champions_2026_main_event.csv           22  190098adf8d642b8acfaa52b7e54fa1e962e0b30a3b9620c27fa18c779712877
teams_2020_main_event.csv                8  c14041be9301b4887e46f0c2ac8807719a4366a33707a2acf40e48a87501f8fd
teams_2021_main_event.csv                8  d5d0e2ddee4300f3ab7b33cce576463f0efbccbdadaa14da5671e77337ab44bb
teams_2022_main_event.csv                8  b402ca6b301b2596d951e52d4da256696f28b408f3b50b0e6bfa7a0069f769db
teams_2023_main_event.csv                8  56101d0acc7d19ad7f4b6e3c44342a7c916984e981291a9e458095aca6d43ef4
teams_2024_main_event.csv                8  247553e7ae158383a59127d466c3da7019a8156aaad1f3a74c7dfc36ae9b85c6
teams_2025_main_event.csv                8  79625177e2d7e903f73a9c3ed43645bb99ad50932ad35f31266ca37c6d5c4833
teams_2026_main_event.csv                8  4400f6702f9206ec888a2a1f0e0eaab5d7feb4900ece6930460f89e91de175e6
año    equipos  camp. baneados part.(eq) part.(camp)  R4
2020         8     22        2      12.0        12.0  cuadra
2021         8     23        3      14.0        14.0  cuadra
2022         8     21        1      16.0        16.0  cuadra
2023         8     22        2      18.0        18.0  cuadra
2024         8     23        3      20.0        20.0  cuadra
2025         8     21        1      22.0        22.0  cuadra
2026         8     22        2      24.0        24.0  cuadra
Referencia escrita en docs/expected_counts.json
```
