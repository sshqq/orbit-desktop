<p align="center">
  <img src="Telegram/Resources/OwpenGram/art/icon256.png" alt="Orbit" width="160">
</p>

# Orbit Desktop

Настільний клієнт месенджера Orbit для Linux і Windows. Працює лише із
сервером Orbit: адреса, DC і публічний ключ вбудовані у застосунок, змінити їх
у налаштуваннях не можна.

- Вхід за номером `+384 XXX XXX XXX`. Номер видає бот
  [@orbit_login_bot](https://t.me/orbit_login_bot), кнопка є на екрані входу.
- Відкриває посилання `orbit://…` і `https://getorbit.click/…`. Посилання
  `t.me` відкриваються у браузері.
- Має власні ідентифікатори й теку даних, тому не заважає Telegram Desktop та
  OwpenGram на тому самому комп'ютері.

## Де що налаштовується

| Що | Файл |
|---|---|
| Сервер, порт, DC, RSA-ключ | `Telegram/SourceFiles/owpengram/owpengram_servers.cpp` |
| Назва й ідентифікатори | `Telegram/SourceFiles/core/branding.h`, `core/version.h` |
| Адреса репозиторію для оновлень | `kRepository` в `Telegram/SourceFiles/owpengram/owpengram_updater.cpp` |
| Логотип | `Telegram/Resources/OwpenGram/icons/orbit_logo.svg`, далі `python3 Telegram/Resources/OwpenGram/generate_icons.py` |
| Зміни в підмодулях | `patches/*.patch`, накладає `scripts/apply-submodule-patches.py` |

Поки `kRepository` порожній, автооновлення вимкнене. Як воно працює, описано в
[docs/updates.md](docs/updates.md).

## Збірка для Windows

Потрібні Windows 10/11 x64, Visual Studio 2022 Build Tools з MSVC 14.44 і
ATL, Windows SDK 10.0.26100.0, Python 3.10, Git і близько 100 ГБ на диску.

1. Покладіть репозиторій у порожню теку з коротким шляхом, наприклад
   `D:\TBuild\orbit`. Бібліотеки з'являться поруч, у `D:\TBuild\Libraries`.
2. Скопіюйте `api_credentials.local.ps1.example` в
   `api_credentials.local.ps1` і впишіть свої api_id та api_hash. Без цього
   файлу використовуються публічні тестові.
3. Запустіть `build-windows.bat`. Перша збірка триває кілька годин, бо
   компілює Qt та інші бібліотеки.

Результат: `out\Release\Orbit.exe`. Інсталятор збирається з
`Telegram/build/setup.iss` через Inno Setup.

Без власного комп'ютера з Windows: завантажте репозиторій на GitHub і запустіть
Actions → **Windows.** → Run workflow. Готовий `Orbit.exe` буде в артефактах
запуску. Власні ключі можна задати секретами `TDESKTOP_API_ID` і
`TDESKTOP_API_HASH`.

## Збірка для Linux

```bash
scripts/build-linux.sh --docker   # переносна збірка, out-docker/Release/Orbit
scripts/build-linux.sh            # під бібліотеки цього комп'ютера, out/Orbit
```

Пакет `.deb` робить `package-deb-linux.sh`, встановлення без прав root —
`install-linux.sh`.

## Походження

Orbit Desktop створений на основі
[OwpenGram Desktop](https://github.com/owpengram/owpengram-desktop-client), а
той на основі [Telegram Desktop](https://github.com/telegramdesktop/tdesktop).

## 📄 License

Based on [Telegram Desktop](https://github.com/telegramdesktop/tdesktop) —
**GPLv3 with the OpenSSL exception** ([LICENSE](LICENSE)).

### Third-party

* Qt 6 ([LGPL](http://doc.qt.io/qt-6/lgpl.html)) and Qt 5.15 ([LGPL](http://doc.qt.io/qt-5/lgpl.html)) slightly patched
* OpenSSL 3.2.1 ([Apache License 2.0](https://openssl-library.org/source/license/apache-license-2.0.txt))
* WebRTC ([New BSD License](https://github.com/desktop-app/tg_owt/blob/master/LICENSE))
* zlib ([zlib License](http://www.zlib.net/zlib_license.html))
* LZMA SDK 9.20 ([public domain](http://www.7-zip.org/sdk.html))
* liblzma ([public domain](http://tukaani.org/xz/))
* Google Breakpad ([License](https://chromium.googlesource.com/breakpad/breakpad/+/master/LICENSE))
* Google Crashpad ([Apache License 2.0](https://chromium.googlesource.com/crashpad/crashpad/+/master/LICENSE))
* GYP ([BSD License](https://github.com/bnoordhuis/gyp/blob/master/LICENSE))
* Ninja ([Apache License 2.0](https://github.com/ninja-build/ninja/blob/master/COPYING))
* OpenAL Soft ([LGPL](https://github.com/kcat/openal-soft/blob/master/COPYING))
* Opus codec ([BSD License](http://www.opus-codec.org/license/))
* FFmpeg ([LGPL](https://www.ffmpeg.org/legal.html))
* Guideline Support Library ([MIT License](https://github.com/Microsoft/GSL/blob/master/LICENSE))
* Range-v3 ([Boost License](https://github.com/ericniebler/range-v3/blob/master/LICENSE.txt))
* Open Sans font ([Apache License 2.0](http://www.apache.org/licenses/LICENSE-2.0.html))
* Vazirmatn font ([SIL Open Font License 1.1](https://github.com/rastikerdar/vazirmatn/blob/master/OFL.txt))
* Emoji alpha codes ([MIT License](https://github.com/emojione/emojione/blob/master/extras/alpha-codes/LICENSE.md))
* xxHash ([BSD License](https://github.com/Cyan4973/xxHash/blob/dev/LICENSE))
* QR Code generator ([MIT License](https://github.com/nayuki/QR-Code-generator#license))
* CMake ([New BSD License](https://github.com/Kitware/CMake/blob/master/Copyright.txt))
* Hunspell ([LGPL](https://github.com/hunspell/hunspell/blob/master/COPYING.LESSER))
* Ada ([Apache License 2.0](https://github.com/ada-url/ada/blob/main/LICENSE-APACHE))
* zxcvbn-c ([MIT License](https://github.com/tsyrogit/zxcvbn-c/blob/master/LICENSE.txt))
* twidget ([BSD 3-Clause License](https://github.com/TelegramMessenger/twidget/blob/main/LICENSE))
* litehtml ([BSD 3-Clause License](https://github.com/litehtml/litehtml/blob/master/LICENSE))
* Gumbo ([Apache License 2.0](https://github.com/google/gumbo-parser/blob/master/COPYING))
* QuickJS-ng ([MIT License](https://github.com/quickjs-ng/quickjs/blob/master/LICENSE))
* FrequencyWords by Hermit Dave ([Creative Commons Attribution-ShareAlike 4.0](https://creativecommons.org/licenses/by-sa/4.0/))
