<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/editorial/four-dark.svg">
  <img src="assets/editorial/four-light.svg" width="38%" align="right" alt="The handwritten digit 4 as a 28 by 28 grid of dots in sixteen sizes, with a scale of the sixteen sizes beneath it.">
</picture>

I'm finishing a BS in Electrical Engineering at FAST-NUCES Islamabad, specialising in embedded systems. Most of what I build sits close to the hardware: microcontroller firmware, soft-processor SoCs on FPGAs, and the debugging it takes to make a board agree with the model on paper.

I want to work on automotive embedded systems. Right now that means reading into ECUs, ECU simulation and firmware validation, alongside the last of my degree.

<sub>The dots are MNIST test image 4 at four bits per pixel: the input our FPGA accelerator was given, and classified correctly. One dot per pixel, sixteen possible sizes.</sub>

<br clear="right">

### FPGA inference accelerator

Final year project, built as a team. It runs 4-bit quantized CNNs (a small MNIST network, ResNet-18 and ResNet-50) on a Nexys A7: an Artix-7 with no hard processor and 128 MB of DDR2. The accelerator core comes from the open-source CGRA4ML framework, which targets Zynq. We ported it to a MicroBlaze-only SoC, wrote the C firmware that does everything except the multiply-accumulates, and trained and quantized the networks.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/projects/passes-dark.svg">
  <img src="assets/projects/passes-light.svg" width="100%" alt="ResNet-50's 54 layer bundles drawn as bars across four panels of sixteen slots, ending with the board's output: Predicted: frog. CORRECT.">
</picture>

The engine's configuration table holds 16 layer bundles and ResNet-50 has 54, so the firmware runs it in four passes and re-tiles the tensor at each boundary. One bitstream runs both ResNets with no RTL change. The MNIST network is bit-exact with the software model on all seven layers; the ResNet scores still drift from the reference, and that is the open problem.

<sub>Above: ResNet-50's 54 bundles in four passes; bar height is the square root of each bundle's multiply-accumulates. Yellow marks the hand-over where the firmware re-tiles the tensor. The last panel ends with what the board printed for CIFAR-10 test image 4788. Vivado and Vitis 2023.2, C on MicroBlaze, AXI4-Lite, Python with TensorFlow and QKeras, Verilator. Repository: [fpga-ai-accelerator-edge](https://github.com/AliAhmed-ui/fpga-ai-accelerator-edge)</sub>

### STM32 SumoBot

<a href="https://youtu.be/mm-5keFU8P4"><img src="assets/projects/sumobot.png" width="100%" alt="Halftone print of a frame from the demo video: the robot turning away from the corner of the black tape that marks its arena."></a>

An STM32F401RE robot that stays inside a taped arena and backs away from obstacles. Two IR line sensors and an IR obstacle sensor are read as single GPIO bits; those three bits choose one of four moves, timed off the HAL tick, and the motors run from TIM2 and TIM3 PWM.

<sub>Frame from the [demo video](https://youtu.be/mm-5keFU8P4), 14 seconds. Embedded C, STM32 HAL, STM32CubeIDE. Repository: [Line-Object-detection-Bot-Using-STM32](https://github.com/AliAhmed-ui/Line-Object-detection-Bot-Using-STM32)</sub>

### Mosque clock

A two-person project: a prayer-time clock on an ATmega32, written in AVR assembly and simulated in Proteus. A 4×3 keypad sets the times, a 16×2 LCD counts down to the next prayer, and the week's timings sit in a lookup table in program memory.

<img src="assets/projects/notebook.png" width="72%" alt="Handwritten working notes on computing the time remaining to the next prayer: Fajr to Duhr and Maghrib to Isha are ticked; Isha to Fajr, Day 7, 0x12D minus 0x1E9, is crossed out because Fajr falls on the eighth day, the first day of next week.">

<sub>From our working notes: prayer times as minutes in hex, subtracted to get the countdown. Two cases work; Isha to Fajr crosses into the next week, so plain subtraction fails. AVR assembly, Atmel Studio, Proteus. Repository: [Mosque-Clock](https://github.com/AliAhmed-ui/Mosque-Clock)</sub>

<hr width="18%" align="left">

Outside coursework I write desktop software for Linux: [Chrysa](https://github.com/AliAhmed-ui/Chrysa), an offline media centre with an embedded libVLC player, and [WaveStack](https://github.com/AliAhmed-ui/WaveStack), an MP3 player with a C++ audio engine behind a 1996-style Tkinter interface. Before that, a [secure chat application](https://github.com/AliAhmed-ui/Secure-Chat-Application) in Python, AES-EAX over TCP sockets.
