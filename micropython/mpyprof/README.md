# mpyProf, a message event driven framework for Python/MicroPython
Using an event-driven approach in Python/MicroPython applications decouples concurrent tasks by replacing blocking loops and shared-state flags with asynchronous event dispatching via asyncio or message queues. This keeps your codebase modular, easier to debug, and portable across boards like the ESP32 and Raspberry Pi Pico. 

mpyProf provides a thin abstraction layer for inter-task communication, making it easy to implement this event-driven architecture cleanly in your projects. 


[![License: GPL v3](https://img.shields.io/badge/License-GPL_v3-blue.svg)](https://github.com/teamprof/ArduProf/blob/main/LICENSE)

<a href="https://www.buymeacoffee.com/teamprof" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" style="height: 28px !important;width: 108px !important;" ></a>

---
## Hardware (ESP32-S3/C3/C6, Pi Pico/Pico2, ProMicro NRF52840)
The following boards are supported by this project:
- [Seeed Studio XIAO ESP32C3](https://bit.ly/4zhsuZD) or
- [Seeed Studio XIAO ESP32S3](https://bit.ly/3WPKmNO) or
- [Seeed Studio XIAO ESP32C5](https://bit.ly/4iKNAe9) or
- [Seeed Studio XIAO ESP32C6](https://bit.ly/4kkGe23) or
- [DFRobot FireBeetle 2 ESP32-C6 IoT Development Board](https://bit.ly/452Ueoq) or
- [Raspberry Pi Pico](https://bit.ly/4zLrTQk) or
- [Raspberry Pi Pico 2](https://teamprof.s.gy/jTlDQW) or
- [ProMicro nRF52840](https://www.nologo.tech/product/otherboard/NRF52840.html)


## Flash MicroPython firmware

### ESP32-S3/C3/C6
- Download the pre-built MicroPython firmware 
  - [DFRobot FireBeetle 2 ESP32-C6 IoT Development Board](https://micropython.org/download/?mcu=esp32c6) 
    https://micropython.org/resources/firmware/ESP32_GENERIC_C6-20260824-v1.29.0.bin
  - [Seeed Studio XIAO ESP32S3](https://micropython.org/download/?mcu=esp32s3) 
    https://micropython.org/resources/firmware/SEEED_XIAO_ESP32S3-20260824-v1.29.0.bin
  - [Seeed Studio XIAO ESP32C3](https://micropython.org/download/SEEED_XIAO_ESP32C3/) 
    https://micropython.org/resources/firmware/SEEED_XIAO_ESP32C3-20260824-v1.29.0.bin
  - [Seeed Studio XIAO ESP32C5](https://micropython.org/download/SEEED_XIAO_ESP32C5/)  
    https://micropython.org/resources/firmware/SEEED_XIAO_ESP32C5-20260824-v1.29.0.bin
  - [Seeed Studio XIAO ESP32C6](https://micropython.org/download/SEEED_XIAO_ESP32C6/) 
    https://micropython.org/resources/firmware/SEEED_XIAO_ESP32C6-20260824-v1.29.0.bin

- Hold the **BOOT** button while connecting the device to your computer via USB, then release it once the device is in download mode.
- Flash the firmware by running the following command in your terminal:
```
esptool.py --chip esp32c6 --port /dev/ttyACM0 --baud 921600 write_flash 0x0 ./ESP32_GENERIC_C6-20260824-v1.29.0.bin
# esptool.py --chip esp32s3 --port /dev/ttyACM0 --baud 921600 write_flash 0x0 ./SEEED_XIAO_ESP32S3-20260824-v1.29.0.bin
# esptool.py --chip esp32c3 --port /dev/ttyACM0 --baud 921600 write_flash 0x0 ./SEEED_XIAO_ESP32C3-20260824-v1.29.0.bin
# esptool.py --chip esp32c5 --port /dev/ttyACM0 --baud 921600 write_flash 0x0 ./SEEED_XIAO_ESP32C5-20260824-v1.29.0.bin
# esptool.py --chip esp32c6 --port /dev/ttyACM0 --baud 921600 write_flash 0x0 ./SEEED_XIAO_ESP32C6-20260824-v1.29.0.bin
```

### Pi Pico / Pico 2
- Download the pre-built MicroPython firmware for [Pi Pico](https://micropython.org/download/RPI_PICO/) / [Pi Pico 2](https://micropython.org/download/RPI_PICO2/) from  
https://micropython.org/resources/firmware/RPI_PICO-20260824-v1.29.0.uf2  
https://micropython.org/resources/firmware/RPI_PICO2-20260824-v1.29.0.uf2

- Push and hold the BOOTSEL button while connecting your Pico with a USB cable to a computer. Release the BOOTSEL button when your Pico appears as a Mass Storage Device called RPI-RP2 (Pico) or RP2350 (Pico 2).
- Drag and drop the MicroPython UF2 file onto the mounted volume. Your Pico reboots. You are now running MicroPython.

### ProMicro nRF52840
- Download the pre-built MicroPython firmware for [ProMicro nRF52840](https://github.com/mycodedoesnotcompile2/micropython_promicro_nrf52840/releases/) from  
  https://github.com/mycodedoesnotcompile2/micropython_promicro_nrf52840/releases/download/v1.29.0/micropython-v1.29.0-s140-6.1.1.zip
- Double-click the RESET pin on the ProMicro nRF52840. A mass storage device named "NICENANO" will appear on your PC.
- Extract the downloaded .zip file to generate a folder named build-PROMICRO_NRF52840-s140
- Drag the ./build-PROMICRO_NRF52840-s140/firmware.uf2 file into the "NICENANO" drive


---
## Clone the project repo
- Clone the project by running the following command in your terminal:
```
git clone https://github.com/teamprof/mpyprof.git
```

## Run the example
- Install mpyProf by:  
```
cd examples
mpremote mip install ./package.json
```
- Launch "Thonny IDE" and make sure it is connected to the device
- Upload all files under folder "examples" to the device
- Open the main.py file
If everything goes smoothly, you should see the following screen.  

### DFRobot FireBeetle 2 ESP32-C6 IoT Development Board
[![upload-esp32c6](https://raw.githubusercontent.com/teamprof/mpyprof/main/assets/upload-esp32c6.png)](https://github.com/teamprof/mpyprof/blob/main/assets/upload-esp32c6.png)

### Seeed Studio Xiao ESP32C3
[![upload-esp32c3](https://raw.githubusercontent.com/teamprof/mpyprof/main/assets/upload-esp32c3.png)](https://github.com/teamprof/mpyprof/blob/main/assets/upload-esp32c3.png)

### Pi Pico / Pico 2
[![upload-pico](https://raw.githubusercontent.com/teamprof/mpyprof/main/assets/upload-pico.png)](https://github.com/teamprof/mpyprof/blob/main/assets/upload-pico.png)

### ProMicro nRF52840
[![upload-promicro](https://raw.githubusercontent.com/teamprof/mpyprof/main/assets/upload-promicro.png)](https://github.com/teamprof/mpyprof/blob/main/assets/upload-promicro.png)

- Press F5 (Run current script)
### DFRobot FireBeetle 2 ESP32-C6 IoT Development Board
[![run-esp32c6](https://raw.githubusercontent.com/teamprof/mpyprof/main/assets/run-esp32c6.png)](https://github.com/teamprof/mpyprof/blob/main/assets/run-esp32c6.png)

### Seeed Studio Xiao ESP32C3
[![run-esp32c3](https://raw.githubusercontent.com/teamprof/mpyprof/main/assets/run-esp32c3.png)](https://github.com/teamprof/mpyprof/blob/main/assets/run-esp32c3.png)

### Pi Pico / Pico 2
[![run-pico](https://raw.githubusercontent.com/teamprof/mpyprof/main/assets/run-pico.png)](https://github.com/teamprof/mpyprof/blob/main/assets/run-pico.png)

### ProMicro nRF52840
[![run-promicro](https://raw.githubusercontent.com/teamprof/mpyprof/main/assets/run-promicro.png)](https://github.com/teamprof/mpyprof/blob/main/assets/run-promicro.png)


---

**Inter-thread events communication**  
```mermaid
sequenceDiagram
    participant app as app
    participant gui as gui

    app->>app: timer1Hz
    app->>gui: timer1Hz

    Note over app: post timer1Hz event every second
```
[![sequence-diagram](https://raw.githubusercontent.com/teamprof/mpyprof/main/assets/sequence-diagram.svg)](https://github.com/teamprof/mpyprof/blob/main/assets/sequence-diagram.svg)



---
### License
- The project is licensed under GNU GENERAL PUBLIC LICENSE Version 3
---

### Copyright
- Copyright 2026 teamprof.net@gmail.com. All rights reserved.
---