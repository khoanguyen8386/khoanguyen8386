<div align="center">
  <img src="./github-banner-final.svg" alt="IC Design Banner" width="100%" />
  
  <h1>Hi there, I'm Lương Khúc Khoa Nguyên</h1>
  <p><i>Computer Engineering Student | Passionate about IC Design & Embedded Systems</i></p>
</div>

---

### 👨‍💻 About Me
- 🎓 Currently studying Computer Engineering at **Vietnam National University - Ho Chi Minh City International University (HCMIU)**.
- **Current GPA: 76.6/100**
- 🌱 Deep-diving into **RTL Design, FPGA, ASIC synthesis**, and microprocessor/bus architectures (**MIPS32, RISC-V, AMBA AHB/APB**).
- 💡 Aspiring to become a **Digital IC Design Engineer**.
- 📫 How to reach me: Gmail: lkknguyen6789@gmail.com

### 🛠 Core Skills & EDA Tools
<p>
  <!-- Hardware Description Languages & Scripting -->
  <img src="https://img.shields.io/badge/SystemVerilog-000000?style=for-the-badge&logo=siemens&logoColor=white" />
  <img src="https://img.shields.io/badge/VHDL-00599C?style=for-the-badge&logo=v&logoColor=white" />
  <img src="https://img.shields.io/badge/C%2B%2B-00599C?style=for-the-badge&logo=c%2B%2B&logoColor=white" />
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  
  <!-- EDA Tools & Environments -->
  <img src="https://img.shields.io/badge/Linux-FCC624?style=for-the-badge&logo=linux&logoColor=black" />
  <img src="https://img.shields.io/badge/Xilinx_Vivado-E34F26?style=for-the-badge&logo=xilinx&logoColor=white" />
  <img src="https://img.shields.io/badge/Intel_Quartus-0071C5?style=for-the-badge&logo=intel&logoColor=white" />
</p>

### 🚀 Featured Hardware Projects

| Project Name | Architecture & Verification Highlights | Technologies / Board | View Details |
| :--- | :--- | :--- | :---: |
| **32-Bit MIPS32 & AMBA 3 Mini-SoC** | Complete 32-bit RISC SoC featuring a single-cycle MIPS32 core with hardware interrupts (`EPC` / `ERET`), two-tier **AMBA 3 AHB-Lite & APB3** bus fabric, dual-port SRAM, 4 peripherals (GPIO, Timer, UART, Clock Gating), hardware BCD engine, and 16×2 LCD controller. | Verilog HDL, Quartus Prime, Terasic DE2-115 (`EP4CE115F29C7`) | [👉 View RTL & Live Demo](https://github.com/khoanguyen8386/Project-Mini-SoC-CPU-bus-bridge-and-peripherals) |
| **5-Stage Pipelined RISC-V (`RV32I`) Processor** | Full `IF/ID/EX/MEM/WB` RV32I core + `bne`/`jalr` extensions, EX/MEM/WB forwarding & load-use/control hazard unit. Verified via **`200` constrained-random programs** (`11,294` inst, `avg CPI 1.112`) and **`18/18` (100%) RTL mutants killed**. Synthesized at **`250.25 MHz`** (`3,657 LEs`, `TNS = 0 ns`). | Verilog-2005, Quartus Prime 20.1, Icarus Verilog, Python Golden Model, DE2-115 (`EP4CE115F29C7`) | [👉 View RTL & CI](https://github.com/khoanguyen8386/RISCV-RV32I-Pipelined-FPGA) |
| **5-Stage Pipelined MIPS32 CPU** | Pipelined MIPS32 (`2.82×` cycle speedup over multi-cycle) with EX/ID forwarding, load-use & branch stalls, early Decode branch, and **`9/9` automated fault-injection coverage**. Synthesized at **`237.14 MHz`** (`2,969 LEs`, `TNS = 0 ns`). | Verilog-2005, Quartus Prime 20.1, Icarus Verilog, GTKWave, DE2-115 (`EP4CE115F29C7`) | [👉 View RTL & CI](https://github.com/khoanguyen8386/MIPS32-Pipelined-CPU) |
| **32-Bit Multi-Cycle MIPS Processor** | Resource-sharing MIPS32 core with unified memory & shared ALU driven by a **`12 → 15-state` Moore FSM** (`bne`/`ori` at `+14 LEs`), **`100%` FSM coverage**, and **`4/4` mutation tests**. Synthesized at **`237.53 MHz`** (`4,932` / `4,946 LEs`). | Verilog-2005, Quartus Prime 20.1, Icarus Verilog, DE2-115 (`EP4CE115F29C7`) | [👉 View RTL & CI](https://github.com/khoanguyen8386/MIPS32-MultiCycle-FPGA) |

> 📚 **Foundational RTL & Mixed-HDL Series:** See [**`DSD-FPGA`**](https://github.com/khoanguyen8386/DSD-FPGA) for combinational logic, VHDL-2008 sequential systems, 53 gate-level circuits (`58/58` TBs), and Single-Cycle MIPS32 + MMIO (`Labs 01–05`).

### Live IC Contribution Die

<p align="center">
  <a href="https://github.com/khoanguyen8386">
    <img src="./assets/silicon-bot-contrib.svg" alt="Silicon-Bot Animated IC Contribution Graph" width="100%" />
  </a>
</p>
