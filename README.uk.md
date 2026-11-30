# Medion Lifetab P8912 (MD 99066 / MD 99631) Linux Configuration

[![Linux](https://img.shields.io/badge/Linux-Kernel%206.x-blue.svg)](https://kernel.org)
[![Debian](https://img.shields.io/badge/Debian-12%20%2F%2013%20(Trixie)-red.svg)](https://debian.org)
[![Desktop](https://img.shields.io/badge/Desktop-XFCE4-orange.svg)](https://xfce.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **Мови:** [Українська](README.uk.md) | [English](README.md)  
> **Інструкція зі встановлення:** [Повне керівництво: Перехід зі стокового Android на Debian Linux](INSTALL_FROM_ANDROID.uk.md) | [English Guide](INSTALL_FROM_ANDROID.md)

Повна конфігурація та набір скриптів/служб для перетворення планшета **Medion Lifetab P8912** на повноцінний, стабільний та зручний сенсорний комп'ютер під керуванням **Debian GNU/Linux** (перевірено на Debian 13 Trixie, Linux 6.12+).

---

## 📱 Специфікації пристрою (Hardware Specifications)

| Компонент | Модель / Опис |
|---|---|
| **Модель** | Medion Lifetab P8912 (MD 99066 / MD 99631) |
| **Процесор** | Intel Atom Z3735F (Bay Trail-CR), 4 ядра @ 1.33–1.83 ГГц (64-бітний) |
| **BIOS / UEFI** | **Повноцінна 64-бітна UEFI (x86_64)**, AMI Aptio CRB (`fw_platform_size = 64`) |
| **Оперативна пам'ять** | 2 ГБ DDR3L-RS |
| **Накопичувач** | 32 ГБ eMMC 4.51 (SanDisk/Samsung), визначається як `/dev/mmcblk1` |
| **Екран** | 8.9" IPS FullHD 1920x1200 (16:10, 254 PPI), MIPI-DSI |
| **Сенсорне скло** | Goodix GT9271 (`GODX0911:01`), ємнісний мультитач |
| **Акселерометр** | Kionix KXTJ9 (`KIOX0009:00`), I2C |
| **Аудіокодек** | Realtek ALC5640 / RT5640 (`10EC5640:00`) + Intel SST Audio DSP |
| **Wi-Fi + Bluetooth** | Realtek RTL8723BS (SDIO Wi-Fi 802.11b/g/n + UART Bluetooth 4.0) |
| **Акумулятор** | Li-Po ~6500 мА·год |

---

## 🛠 Вирішені апаратні проблеми та особливості

### 1. Звук (Audio Fix — RT5640 & Intel SST)
* **Проблема:** Повна відсутність звуку з вбудованих динаміків.
* **Причина:** Таблиця BIOS DMI містить дату `08/05/2015`, тоді як в ядрі Linux вбудований quirk для Lifetab був на дату `10/22/2015`. Драйвер ядра `snd_soc_sst_bytcr_rt5640` помилково направляв цифровий звук на `SSP0_AIF2` замість правильного порту `SSP0_AIF1`. Крім того, ALSA UCM не створювала профіль динаміків `Speaker`.
* **Рішення:**
  * Застосовано апаратний квірк `snd_soc_sst_bytcr_rt5640.quirk=0x40543423` (`SSP0_AIF1 | SWAPPED_SPEAKERS | MCLK_EN | DIFF_MIC | IN3_MAP`).
  * Додано конфігурацію стереодинаміків у `/usr/share/alsa/ucm2/Intel/bytcr-rt5640/HiFi.conf` (`Define.HaveSpeaker "2"`).
  * Розблоковано апаратні мікшери та вбудований підсилювач Class-D за допомогою `/root/fix_sound.sh` та служби `medion-sound-init.service`.

### 2. Підсвітка та енергозбереження дисплея (Display Backlight & DPMS)
* **Проблема:** У стані бездіяльності дисплей ставав чорним, але світлодіодна підсвітка продовжувала світитися на повну яскравість і садити батарею.
* **Причина:** Графічний драйвер `i915` завантажувався раніше модуля Intel LPSS PWM (`pwm-lpss-platform`), видаючи помилку `Failed to get the SoC PWM chip`, і не міг вимкнути апаратну підсвітку при переході в DPMS Off.
* **Рішення:**
  * Додано `pwm-lpss` та `pwm-lpss-platform` до `/etc/initramfs-tools/modules` та оновлено initramfs.
  * Створено системну службу `medion-backlight-dpms.service`, яка повністю знеструмлює підсвітку (`pwmchip0/pwm0/enable=0`) у бездії та миттєво вмикає її при дотику до екрана або натисканні клавіш.

### 3. Сенсорний екран та автоповорот (Touchscreen & Autorotation)
* **Проблема:** Інвертовані координати сенсора в X11 та відсутність автоповороту під час обертання планшета.
* **Рішення:**
  * Конфігурація X11 `99-goodix-touch.conf` з точною матрицею перетворення координат (`TransformationMatrix`).
  * Служба `medion-autorotate.service`, що відстежує стан сенсора через `monitor-sensor` (`iio-sensor-proxy`) і синхронно повертає дисплей через `xrandr` та матрицю тачскріна через `xinput`.

### 4. Жести сенсора (Long-Press Right Click & Gestures)
* **Проблема:** Неможливість викликати контекстне меню (правий клік) без фізичної мишки.
* **Рішення:**
  * Власний легкий демон `touch-gestures-daemon.py` на базі `python3-evdev` та `xdotool`.
  * Утримання пальця на екрані (>0.75с без суттєвого зміщення) емулює натискання правої кнопки миші.
  * Швидкий тап двома пальцями також викликає правий клік.

### 5. Сенсорний інтерфейс (Touch-Friendly UI)
* Масштабування екрана до 144 DPI (інтерфейс великий, чіткий і легко натискається пальцями).
* Тема вікон `Default-hdpi` з великими кнопками закриття/розгортання вікон.
* Збільшена висота верхньої панелі (54px), розмір іконок (28px).
* Розмір значків робочого столу збільшено до 64px, увімкнено відкриття файлів та папок в один дотик (single-click).
* Сенсорні смуги прокрутки GTK (товщина 24px) та збільшені зони кліку (мінімум 38px) у `gtk.css`.
* Налаштовано та додано в автозапуск екранну клавіатуру `Onboard` з підтримкою української та англійської розкладок.

### 6. Стабільність Wi-Fi та Bluetooth (RTL8723BS)
* Вимкнено енергозбереження радіомодуля в NetworkManager (`wifi.powersave = 2`), що усуває раптові відключення та зависання мережі при бездії.
* Створено сенсорний графічний віджет вибору Wi-Fi мереж `medion-wifi-selector.py` з ярликом на робочому столі.
* Налаштовано та активовано стек Bluetooth (`bluez`, `blueman-applet`).

---

## 📂 Структура репозиторію

```text
├── install.sh                          # Головний інсталяційний скрипт
├── README.md                           # Документація проекту (англійська)
├── README.uk.md                        # Документація проекту (українська)
├── INSTALL_FROM_ANDROID.md             # Посібник з переходу з Android (англійська)
├── INSTALL_FROM_ANDROID.uk.md          # Посібник з переходу з Android (українська)
├── LICENSE                             # Ліцензія MIT
├── touchscreen/
│   ├── kernel_driver/                  # Вихідний код патченого модуля ядра Goodix GT9271
│   ├── 99-goodix-touch.conf            # X11 калібрування сенсора Goodix
│   ├── medion-autorotate.sh            # Скрипт автоповороту екрана та тачскріна
│   └── medion-autorotate.service       # Systemd служба автоповороту
├── gestures/
│   ├── touch-gestures-daemon.py        # Демон утримання (правий клік) і тапу 2 пальцями
│   └── touch-gestures.service          # Systemd служба жестів
├── audio/
│   ├── snd_soc_sst_bytcr_rt5640.conf   # Quirk ядра 0x40543423 для кодека RT5640
│   ├── HiFi.conf                       # UCM профіль зі стереодинаміками Speaker
│   ├── fix_sound.sh                    # Скрипт розблокування мікшерів та виходу ALSA
│   └── medion-sound-init.service       # Автоініціалізація аудіо при старті
├── display/
│   ├── initramfs.modules               # Модулі pwm-lpss для раннього завантаження
│   ├── medion-backlight-dpms.py        # Демон повного гасіння підсвітки у бездії
│   └── medion-backlight-dpms.service   # Systemd служба керування підсвіткою
├── network/
│   ├── NetworkManager.conf             # Конфігурація NetworkManager (managed=true)
│   ├── disable-wifi-powersave.conf     # Вимкнення енергозбереження Wi-Fi
│   ├── interfaces                      # Чистий /etc/network/interfaces
│   ├── medion-wifi-selector.py         # Сенсорний GUI вибору Wi-Fi
│   └── medion-wifi-selector.desktop    # Ярлик запуску селектора Wi-Fi
├── ui/
│   ├── apply_touch_ui.sh               # Налаштування DPI, теми, панелі та значків
│   ├── gtk.css                         # Широкі смуги прокрутки та великі кнопки GTK3
│   └── onboard.desktop                 # Автозапуск екранної клавіатури Onboard
└── system/
    ├── grub.default                    # Опції завантаження GRUB (cstate=1, quirk)
    └── blacklist-medion-otg.conf       # Опціональний чорний список конфліктних модулів
```

---

## 🚀 Встановлення (Installation)

### Швидкий старт (на вже встановленому Debian)

1. Склонуйте репозиторій на планшет:
   ```bash
   git clone https://github.com/Trotsvitalya/Medion_Lifetab_P8912_MD-99066.git
   cd Medion_Lifetab_P8912_MD-99066
   ```

2. Запустіть скрипт встановлення з правами `root`:
   ```bash
   sudo chmod +x install.sh
   sudo ./install.sh
   ```

3. Перезавантажте планшет:
   ```bash
   sudo reboot
   ```

Після перезавантаження автоматично працюватимуть:
* Правильна орієнтація та автоповорот екрана.
* Гучний чистий звук зі стереодинаміків.
* Повне вимикання підсвітки у бездії (пробудження дотиком).
* Довге натискання як права кнопка миші.
* Зручний сенсорний інтерфейс з екранною клавіатурою.
* Стабільний Wi-Fi та Bluetooth.

---

## 📖 Перехід зі стокового Android

Якщо на вашому планшеті все ще встановлений заводський Android 5.0:

👉 **[Повне керівництво: Перехід зі стокового Android на Debian Linux](INSTALL_FROM_ANDROID.uk.md)** (Українська)  
👉 **[Full Transition Guide: Android to Debian Linux](INSTALL_FROM_ANDROID.md)** (English)

---

## 📄 Ліцензія (License)

Проект розповсюджується під відкритою ліцензією [MIT](LICENSE). Ви можете вільно використовувати, модифікувати та поширювати ці конфігурації.
