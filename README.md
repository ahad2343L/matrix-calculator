<div align="center">

# Matrix Calculator

**A professional, terminal-based linear algebra toolkit written in Python.**

![Version](https://img.shields.io/badge/version-0.1.0-blue)
![Python](https://img.shields.io/badge/python-3.8%2B-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)
![Status](https://img.shields.io/badge/status-active%20development-orange)

<img src="docs/screenshot.png" alt="Matrix Calculator terminal interface" width="520">

</div>

---

## Overview

Matrix Calculator is a command-line application for performing common linear algebra operations through a clean, menu-driven interface. Create matrices, run operations, and get clearly formatted results without leaving your terminal.

## Features

- **Interactive menu system** with a polished, panel-based terminal UI
- **Core matrix operations** covering the fundamentals of linear algebra
- **Clear, formatted output** for inputs and results
- **Lightweight and fast**, with a simple setup

### Supported Operations

| #   | Operation                 | Description                                        |
| --- | ------------------------- | -------------------------------------------------- |
| 1   | Addition                  | Add two matrices of the same dimensions            |
| 2   | Subtraction               | Subtract one matrix from another                   |
| 3   | Matrix Multiplication     | Multiply matrices (A: m×n, B: n×p → m×p)           |
| 4   | Element-wise Multiplication | Hadamard product of two same-sized matrices      |
| 5   | Scalar Multiplication     | Scale every entry of a matrix by a constant        |
| 6   | Transpose                 | Swap rows and columns                              |
| 7   | Inverse                   | Compute the inverse of a square, non-singular matrix |
| 8   | Determinant               | Compute the determinant of a square matrix         |

## Getting Started

### Prerequisites

- Python 3.8 or higher
- `pip`

### Installation

```bash
# Clone the repository
git clone https://github.com/<your-username>/matrix-calculator.git
cd matrix-calculator

# (Recommended) create a virtual environment
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Run

```bash
python3 main.py
```

## Usage

1. Launch the app and choose **`[1] Matrix Operations`** from the main menu.
2. Select an operation (`[1]`–`[8]`).
3. Enter your matrix dimensions and values when prompted.
4. View the formatted result, then return with **`[0] Back`**.

```
┌──────────────── Matrix Operations ────────────────┐
│  [1] Addition                                     │
│  [2] Subtraction                                  │
│  [3] Matrix Multiplication                        │
│  [4] Element-wise Multiplication                  │
│  [5] Scalar Multiplication                        │
│  [6] Transpose                                    │
│  [7] Inverse                                      │
│  [8] Determinant                                  │
│  [0] Back                                         │
└───────────────────────────────────────────────────┘
```

### Operation Requirements

| Operation                  | Requirement                                   |
| -------------------------- | --------------------------------------------- |
| Addition / Subtraction     | Both matrices must have identical dimensions  |
| Matrix Multiplication      | Columns of A must equal rows of B             |
| Element-wise Multiplication| Both matrices must have identical dimensions  |
| Inverse / Determinant      | Matrix must be square; inverse needs det ≠ 0  |

## Roadmap

- [x] Core operations (add, subtract, multiply, transpose, determinant, inverse)
- [ ] Input validation and improved error messages
- [ ] Save / load matrices from file
- [ ] Additional operations (rank, trace, eigenvalues, LU decomposition)
- [ ] Unit test suite and CI
- [ ] Packaging for installation via `pip`

## Contributing

Contributions are welcome.

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m "Add your feature"`
4. Push to the branch: `git push origin feature/your-feature`
5. Open a Pull Request

Please open an issue first for major changes so we can discuss the approach.

## License

Distributed under the MIT License. See [`LICENSE`](LICENSE) for details.

## Author

**Abdul Ahad** — [GitHub](https://github.com/<your-username>)

---

<div align="center">
If you find this project useful, consider giving it a ⭐
</div>
