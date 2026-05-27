# AssembleX — C++ to 8085 Assembly Compiler

A web-based compiler that converts a **subset of C++** into **Intel 8085 Assembly Language**, demonstrating core Compiler Design concepts. 

This project provides an interactive and educational way to understand how high-level constructs are translated into low-level machine instructions.

---

## 🚀 Features
- **Web-based IDE**: A clean, intuitive frontend for writing C++ code.
- **Real-time Compilation**: Converts code instantly using `Ctrl + Enter`.
- **Custom Compiler Pipeline**: Implements custom Lexical Analysis, Syntax Analysis (AST building), Semantic Analysis, and Code Generation.
- **Memory Management**: Automatically manages symbol table mapping and variable memory allocation (starting from `2000H`).
- **Downloadable Output**: Directly download the generated `.asm` assembly files.

## 🛠️ Tech Stack
- **Backend:** Python, Flask
- **Frontend:** HTML, CSS, Vanilla JavaScript
- **Core Compiler Logic:** Pure Python (No external parsing libraries used)

---

## 📥 Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd 8085-compiler
   ```

2. **Set up a virtual environment (optional but recommended):**
   ```bash
   python -m venv venv
   # On Windows
   venv\Scripts\activate
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install Flask
   ```

4. **Run the application:**
   ```bash
   cd backend
   python app.py
   ```

5. **Open in browser:**
   Navigate to **http://127.0.0.1:5000** in your web browser.

---

## 💻 Supported C++ Syntax

The compiler supports a specific subset of C++ designed to illustrate basic programming constructs.

```cpp
int main() {
    int x = 5;
    int y;

    cin >> x;
    cout << x + y;

    if (x > y) {
        x = x - 1;
    } else {
        y = y + 1;
    }

    while (x < 10) {
        x = x + 1;
    }

    for (int i = 0; i < 5; i++) {
        y = y + i;
    }

    return 0;
}
```

**Supported Operators:** `+` `-` `*` `/` `==` `!=` `>` `<` `>=` `<=` `++` `--`

---

## 🧠 Compiler Architecture

The compilation process is divided into distinct phases, each handled by a dedicated module in the `backend/` directory:

| Phase | File | Description |
|---|---|---|
| **Lexical Analysis** | `lexer.py` | Tokenizes the raw C++ source code into a stream of semantic tokens. |
| **Syntax Analysis** | `parser.py` | Consumes tokens to construct an Abstract Syntax Tree (AST) validating grammar rules. |
| **Semantic Analysis**| `semantic_analyzer.py` | Performs type checking and structural validation of the AST. |
| **Symbol Table** | `symbol_table.py` | Tracks variables and assigns hex memory addresses (starting at `2000H`). |
| **Code Generation** | `code_generator.py` | Traverses the AST and emits the equivalent 8085 mnemonic instructions. |

---

## ⌨️ Keyboard Shortcuts

| Action | Shortcut |
|---|---|
| **Compile Code** | `Ctrl + Enter` |
| **Clear Editor** | `Ctrl + L` |
| **Download Output** | Use the "Download `.asm`" button |

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to open a new issue or submit a pull request.

## 📝 License

This project is open-source and available under the MIT License.