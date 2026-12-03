# CppMagic

A lightweight Python 3 build helper for cross-platform C/C++ projects — designed to work with any simple text editor or Visual Studio Code, without heavy build-system boilerplate.

---

## Overview

CppMagic reads modular JSON configuration files, merges project-level and toolchain-specific settings, and assembles compiler, linker, and packaging commands automatically.

### Supported Toolchains & Platforms

| Toolchain / Mode | Platforms | Description |
|---|---|---|
| **GCC** (`gcc`) | Linux, macOS, Windows (`x64`, `x86`, `arm`, `arm64`) | [GNU Compiler Collection](https://gcc.gnu.org/onlinedocs/gcc/Option-Summary.html) |
| **Clang** (`clang`) | Linux, macOS, Windows (`x64`, `x86`, `arm`, `arm64`) | [LLVM C/C++/Objective-C compiler](https://clang.llvm.org/) |
| **MSVC** (`msvc`) | Windows (`x64`, `x86`, `arm`, `arm64`) | [Microsoft Visual C++ compiler](https://learn.microsoft.com/en-us/cpp/build/reference/compiler-options-listed-by-category) |
| **Emscripten** (`emcc`) | Web (`wasm`) | [Emscripten Compiler Frontend](https://emscripten.org/docs/tools_reference/emcc.html) |
| **Android** (`android`) | Android (`android`) | Android NDK (Clang) + SDK manual APK packaging pipeline (no Gradle required) |

### Key Features

* **Incremental builds:** Tracks source files, included headers, preprocessor definitions, and compile-flag fingerprints (`temp/<mode>/<mode>-header.json`) to recompile only what changed.
* **Parallel compilation:** Compiles translation units concurrently across worker threads on Unix-like toolchains (GCC, Clang, Emscripten, and Android NDK).
* **IDE & LSP support:** Automatically generates `compile_commands.json` (for `clangd` and editors) and scaffolds Visual Studio Code configuration files (`c_cpp_properties.json`, `tasks.json`, and `launch.json`).
* **Static libraries & `pkg-config`:** Supports archiving `.o` / `.a` modules via `genlib` (`ar` / `ranlib` / `lib.exe`) and resolving system dependencies through `pkg-config`.
* **Built-in HTTP server:** Includes a `host` command to quickly serve and preview Emscripten/WASM builds in the browser.

### Requirements

* **Python 3** (3.10+ recommended)
* **[Colorama](https://pypi.org/project/colorama/)** *(optional)* — enables colored terminal output; if not installed, CppMagic runs normally with plain text output.
* The target toolchain(s) for the platforms you plan to build (GCC, Clang, MSVC, Emscripten SDK, or Android SDK/NDK + JDK 17 + `zip`).

---

## Usage

### Common Commands

```bash
# Discover available compilers, create a starter C++ project, and generate .vscode files
cppmagic.py prepare

# Create or update only Visual Studio Code configuration files
cppmagic.py prepare -e vscode

# Incremental debug build with GCC for x64
cppmagic.py build -m gcc -p x64 -c debug

# Build and run an Android debug APK (platform is inferred automatically)
cppmagic.py build -m android -c debug
cppmagic.py install -m android -c debug
```

### Commands Reference

| Command | Description |
|---|---|
| `build` | Perform an incremental build (compiles only modified sources/headers and links the target). |
| `rebuild` | Force a full recompilation of all source files and re-link/re-package the target. |
| `clean` | Remove intermediate object files, the output target, and any patterns listed in `clean`. |
| `prepare` | Initialize a basic project layout (`simple`), VS Code configs (`vscode`), or both (default). |
| `discover` | Scan the current OS for available compilers and populate tool paths in configuration files. |
| `install` | Copy built files/headers to the configured `install.prefix`, or install the APK via `adb` in Android mode. |
| `host` | Start a local Python HTTP server and open the start page in the default browser. |

### Options Reference

| Option | Long Form | Description |
|---|---|---|
| `-m` | `--mode` | Toolchain to use: `all`, `gcc`, `clang`, `msvc`, `emcc`, or `android`. |
| `-p` | `--platform` | Target platform: `x64`, `x86`, `arm`, `arm64`, `wasm`, or `android`. *(Auto-selected when using `-m emcc` or `-m android`.)* |
| `-c` | `--config` | Build configuration: `debug` or `release`. |
| `-e` | `--environment` | Environment to prepare: `simple` (project folders & sample `main.cpp`) or `vscode` (`.vscode` JSON files). |
| `-r` | `--run` | Run the generated binary after a successful build (uses `run.cwd` and `run.args` from `project.json`). |
| `-d` | `--directory` | Project root directory to operate in (default: current working directory). |
| `-j` | `--project` | Project JSON file name inside `cppmagic/` (default: `project.json`). |
| `-J` | `--jobs` | Number of parallel compile workers (default: half of available CPU cores; use `1` for serial builds). |
| `-u` | `--publish` | Copy the final output artifact to the specified directory after a successful build. |
| `-o` | `--hostdir` | Directory to serve with the `host` command (default: current working directory). |
| `-t` | `--port` | Port for the `host` HTTP server (default: `8080`). |
| `-s` | `--startpage` | Start page to open in the browser for `host` (default: `index.html`). |

---

## Configuration

All project settings live inside the `cppmagic/` directory as JSON files (full-line `//` comments are supported).

When you run a build, CppMagic merges the toolchain configuration file with `project.json` (plus any extra files listed under `"import"`), resolves macros, writes the merged snapshot to `temp/<mode>/config.json`, and generates response files (`.par`) to invoke the compiler and linker.

### `project.json`

Defines platform-independent project settings:
* `project_name`: Name used for output binaries/APKs.
* `include` and `source` (`c` / `cpp`, supporting glob patterns).
* `common.preprocessor`: Defines shared across all platforms.
* `out_dir`, `int_dir`, `tmp_dir`, and `lib_dir`: Directory layout.
* `run`: Working directory (`cwd`) and command-line arguments (`args`) for `-r` and VS Code launchers.
* `var`: Custom user variables accessible via `${var:VarName}`.

### `<toolchain>.json`

Defines toolchain- and OS-specific settings (for example, `gcc-linux.json`, `clang-darwin.json`, `msvc.json`, `emcc-wasm.json`, or `android.json`):
* `tool_dir`: Paths to compilers, linkers, archivers, and packaging tools.
* `lib`, `rtlib_dir`, `pkg-config`, and `clean` rules.
* `common` and `<platform>.<config>` blocks for `preprocessor`, `compile`, `link`, `genlib` (static libraries), and `install`.

### Macros

Configuration strings can reference built-in macros (case-insensitive), user variables, and OS environment variables:

* **Project & Paths:** `${ProjectDir}`, `${ConfigDir}`, `${OutDir}`, `${IntDir}`, `${TmpDir}`, `${RunDir}`, `${OutFile}`, `${ProjectName}`, `${Sep}`
* **Build Context:** `${Command}`, `${Mode}`, `${Platform}`, `${Configuration}`, `${System}`, `${Host}`, `${Machine}`, `${libc}`
* **Variables & Environment:** `${var:MyVar}` (from `"var"` in JSON), `${env:PATH}` (from OS environment)

---

## Android Support (NDK + SDK)

CppMagic supports building native C/C++ Android applications and packaging signed APKs directly from `cppmagic/android.json` — without requiring Gradle or Android Studio.

> **Note:** Unlike GCC, Clang, MSVC, and Emscripten, `android.json` is not auto-generated by `discover`; create and configure `cppmagic/android.json` to match your local Android SDK, NDK, and keystore paths.

### Build & Packaging Pipeline

When running `cppmagic.py build -m android -c <debug|release>`, CppMagic executes two stages:

1. **Native compilation & linking (Android NDK):**
   * Compiles C/C++ sources incrementally (and in parallel) using NDK `clang` / `clang++`.
   * Links the native shared library (or archives a static library if `genlib` is configured).
   * Updates `compile_commands.json`.
2. **APK assembly & signing (Android SDK):**
   * **`aapt2 compile` & `aapt2 link`:** Compiles Android resources and links them with `${ProjectDir}/AndroidManifest.xml`, generating `R.java` and `base.apk`.
   * **`javac`:** Compiles `${ProjectDir}/src/java/<package>/MainActivity.java` (and `R.java` when present) targeting Java 17.
   * **`d8`:** Converts compiled `.class` files into `classes.dex` (`--debug` or `--release`).
   * **`zip`:** Packages `classes.dex` and the native `lib/` directory into `unsigned.apk`.
   * **`zipalign`:** Aligns the APK (`-P 16 -f 4`) for 16 KB page-size compatibility.
   * **`apksigner`:** Signs the final `${OutDir}/${ProjectName}.apk` with your keystore.
   * **Watcher script:** Generates `temp/android/android_watcher.sh`, which clears `logcat`, starts the manifest's main activity via `adb`, and streams filtered colorized logs.

### Deploying to a Device

Use the `install` command to push the signed APK to a connected device via `adb install -r -t`:

```bash
cppmagic.py install -m android -c debug
```

### Android Configuration (`"android"` block) & Macros

Inside `cppmagic/android.json`, the `"android"` object configures SDK/NDK paths and signing metadata. Each key is also exposed as a macro (with both full and short aliases) for reuse inside `tool_dir`, `include`, `compile`, and `link`:

| JSON Key (`android.*`) | Macros | Purpose |
|---|---|---|
| `Home` | `${AndroidHome}`, `${AHome}` | Android SDK root directory (also locates `platform-tools/adb`). |
| `BuildTools` | `${AndroidBuildTools}`, `${ABuildTools}` | Path to Android SDK Build-Tools (`aapt2`, `d8`, `zipalign`, `apksigner`). |
| `Platform` | `${AndroidPlatform}`, `${APlatform}` | Path to `android.jar` for the target SDK platform. |
| `NDK` | `${AndroidNDK}`, `${ANDK}` | Android NDK root directory. |
| `Glue` | `${AndroidGlue}`, `${AGlue}` | Path to `native_app_glue` (if using `NativeActivity`). |
| `ABI` | `${AndroidABI}`, `${AABI}` | Target ABI (`arm64-v8a`, `armeabi-v7a`, `x86_64`, or `x86`). |
| *(derived from `ABI`)* | `${ClangABI}` | LLVM target triple prefix (e.g., `aarch64-linux-android` for `arm64-v8a`). |
| `APILevel` | `${AndroidAPILevel}`, `${AAPILevel}` | Minimum Android API level (`--min-sdk-version`). |
| `SDKVersion` | `${AndroidSDKVersion}`, `${ASDKVersion}` | Target Android SDK version (`--target-sdk-version`). |
| `Resources` | `${AndroidResources}`, `${AResources}` | Directory containing Android resources (`res/`). |
| `KeyStore` | `${AndroidKeyStore}`, `${AKeyStore}` | Path to the `.keystore` / `.jks` signing file. |
| `KeyAlias` | `${AndroidKeyAlias}`, `${AKeyAlias}` | Key alias inside the keystore. |
| `KeyPassword` | `${AndroidKeyPassword}`, `${AKeyPassword}` | Password specification passed to `apksigner --ks-pass` (e.g., `pass:...` or `env:...`). |
| `Logcat` | — | Tag filter(s) added to `adb logcat` inside `android_watcher.sh`. |

---

## Examples

### Simple GCC Project on Linux

You need a Linux system with Python 3 and GCC installed — no Make or Autotools required.

1. Create a basic project structure:

```bash
cppmagic.py prepare -m gcc -e simple
```

```text
.
├── cppmagic
│   ├── gcc-linux.json  <- GCC options for Linux
│   └── project.json    <- Shared project configuration
├── include
├── library
│   └── gcc-linux
│       └── x64
│           └── debug
└── source
    └── main.cpp        <- Sample source file
```

2. Build in debug mode:

```bash
cppmagic.py build -m gcc -p x64 -c debug
```

```text
.
├── build
│   ├── gcc-linux
│   │   └── x64
│   │       └── debug
│   │           ├── Example         <- Generated final binary
│   │           └── intermediate
│   │               └── Example
│   │                   └── main.o  <- Compiled object file
│   └── run
├── compile_commands.json           <- Compilation database (clangd / IDEs)
├── cppmagic
│   ├── gcc-linux.json
│   └── project.json
├── include
├── library
│   └── gcc-linux
│       └── x64
│           └── debug
├── source
│   └── main.cpp
└── temp
    └── gcc
        ├── compile_commands.json
        ├── config.json             <- Merged config (project.json + gcc-linux.json)
        ├── gcc-gpp.par             <- Compiler response file
        ├── gcc-header.json         <- Incremental build state
        └── gcc-lnk.par             <- Linker response file
```

---

### Simple MSVC Project on Windows

You need a Windows system with Python 3 and either the MSVC Build Tools or a full Visual Studio installation.

1. Create the project structure:

```bash
cppmagic.py prepare -m msvc -e simple
```

```text
.
├── cppmagic
│   ├── msvc.json       <- MSVC options for Windows
│   └── project.json    <- Shared project configuration
├── include
├── library
│   └── msvc-windows
│       └── x64
│           └── debug
└── source
    └── main.cpp        <- Sample source file
```

2. Update the special version variables in `cppmagic/msvc.json` so `vcvars` selects the Windows SDK and VC toolset versions installed on your machine:

```json
"var": {
  "winsdk_version": "10.0.19041.0",
  "vc_version": "14.33"
}
```

3. Build in debug mode:

```bash
cppmagic.py build -m msvc -p x64 -c debug
```

```text
.
├── build
│   ├── msvc-windows
│   │   └── x64
│   │       └── debug
│   │           ├── Example.exe         <- Generated final binary
│   │           ├── Example.ilk
│   │           ├── Example.pdb
│   │           └── intermediate
│   │               └── Example
│   │                   ├── main.obj    <- Compiled object file
│   │                   └── vc140.pdb
│   └── run
├── cppmagic
│   ├── msvc.json
│   └── project.json
├── include
├── library
│   └── msvc-windows
│       └── x64
│           └── debug
├── source
│   └── main.cpp
└── temp
    └── msvc
        ├── config.json       <- Merged config (project.json + msvc.json)
        ├── msvc-cpl.par      <- Compiler response file
        ├── msvc-header.json  <- Incremental build state
        └── msvc-lnk.par      <- Linker response file
```

---

### Simple Clang Project on macOS

You need macOS with Python 3 and Xcode Command Line Tools (`clang` / `clang++`) installed.

1. Create the project structure:

```bash
cppmagic.py prepare -m clang -e simple
```

```text
.
├── cppmagic
│   ├── clang-darwin.json  <- Clang options for macOS
│   └── project.json       <- Shared project configuration
├── include
├── library
│   └── clang-darwin
│       └── x64
│           └── debug
└── source
    └── main.cpp           <- Sample source file
```

2. Build in debug mode:

```bash
cppmagic.py build -m clang -p x64 -c debug
```

```text
.
├── build
│   ├── clang-darwin
│   │   └── x64
│   │       └── debug
│   │           ├── Example         <- Generated final binary
│   │           └── intermediate
│   │               └── Example
│   │                   └── main.o  <- Compiled object file
│   └── run
├── compile_commands.json
├── cppmagic
│   ├── clang-darwin.json
│   └── project.json
├── include
├── library
│   └── clang-darwin
│       └── x64
│           └── debug
├── source
│   └── main.cpp
└── temp
    └── clang
        ├── clang-header.json       <- Incremental build state
        ├── clang-lnk.par           <- Linker response file
        ├── clang-lpp.par           <- Compiler response file
        ├── compile_commands.json
        └── config.json             <- Merged config (project.json + clang-darwin.json)
```

---

### Cross-Platform — Putting It All Together

Share a single project repository across all target operating systems and run `prepare` and `build` on each platform. CppMagic keeps each toolchain's configuration, libraries, intermediate artifacts, and binaries neatly separated.

1. Prepare on each OS:

```bash
# Linux
cppmagic.py prepare -m gcc -e simple

# Windows
cppmagic.py prepare -m msvc -e simple

# macOS
cppmagic.py prepare -m clang -e simple
```

```text
.
├── cppmagic
│   ├── clang-darwin.json  <- Clang options for macOS
│   ├── gcc-linux.json     <- GCC options for Linux
│   ├── msvc.json          <- MSVC options for Windows
│   └── project.json       <- Shared project configuration
├── include
├── library
│   ├── clang-darwin/x64/debug
│   ├── gcc-linux/x64/debug
│   └── msvc-windows/x64/debug
└── source
    └── main.cpp
```

2. Build on each OS:

```bash
# Linux
cppmagic.py build -m gcc -p x64 -c debug

# Windows
cppmagic.py build -m msvc -p x64 -c debug

# macOS
cppmagic.py build -m clang -p x64 -c debug
```

```text
.
├── build
│   ├── clang-darwin/x64/debug/Example
│   ├── gcc-linux/x64/debug/Example
│   ├── msvc-windows/x64/debug/Example.exe
│   └── run
├── cppmagic
│   ├── clang-darwin.json
│   ├── gcc-linux.json
│   ├── msvc.json
│   └── project.json
├── include
├── library
│   ├── clang-darwin/x64/debug
│   ├── gcc-linux/x64/debug
│   └── msvc-windows/x64/debug
├── source
│   └── main.cpp
└── temp
    ├── clang
    ├── gcc
    └── msvc
```

---

### Simple Emscripten (WASM) Project on Linux

You need Python 3 and the [Emscripten SDK](https://emscripten.org/) activated in your environment (`emcc` / `em++` in `PATH`).

1. Create the project structure:

```bash
cppmagic.py prepare -m emcc -e simple
```

```text
.
├── cppmagic
│   ├── emcc-wasm.json  <- Emscripten options for WebAssembly
│   └── project.json    <- Shared project configuration
├── include
├── library
│   └── emcc-linux
│       └── wasm
│           └── debug
└── source
    └── main.cpp        <- Sample source file
```

2. Provide an HTML shell template by copying the default template from the Emscripten SDK (or pointing `"shell_file"` in `cppmagic/emcc-wasm.json` to your own file):

```bash
cp /emsdk/upstream/emscripten/src/shell.html source/shell.html
```

```json
  "out_file": "${OutDir}${ProjectName}.html",
  "shell_file": "${ProjectDir}source/shell.html",
```

3. Build for release (platform defaults to `wasm` when using `-m emcc`):

```bash
cppmagic.py build -m emcc -c release
```

```text
.
├── build
│   ├── emcc-linux
│   │   └── wasm
│   │       └── release
│   │           ├── Example.html    <- Generated HTML entry point
│   │           ├── Example.js      <- Generated JS glue code
│   │           ├── Example.wasm    <- Generated WebAssembly binary
│   │           └── intermediate
│   │               └── Example
│   │                   └── main.o  <- Compiled object file
│   └── run
├── compile_commands.json
├── cppmagic
│   ├── emcc-wasm.json
│   └── project.json
├── include
├── library
│   └── emcc-linux
│       └── wasm
│           └── debug
├── source
│   ├── main.cpp
│   └── shell.html
└── temp
    └── emcc
        ├── compile_commands.json
        ├── config.json             <- Merged config (project.json + emcc-wasm.json)
        ├── emcc-header.json        <- Incremental build state
        ├── emcc-lnk.par            <- Linker response file
        └── emcc-lpp.par            <- Compiler response file
```

4. Serve and open the result in your browser using CppMagic's built-in HTTP server:

```bash
cppmagic.py host -o ./build/emcc-linux/wasm/release -t 8080 -s Example.html
```

---

## Visual Studio Code Integration

CppMagic can generate and keep your [Visual Studio Code](https://code.visualstudio.com/) configuration files in sync with your project settings:

```bash
cppmagic.py prepare -e vscode
```

This creates or updates three files inside `.vscode/`:

* **[`c_cpp_properties.json`](https://code.visualstudio.com/docs/cpp/c-cpp-properties-schema-reference):** Configures IntelliSense include paths, preprocessor defines, compiler paths, and links `${workspaceFolder}/compile_commands.json`.
* **[`tasks.json`](https://code.visualstudio.com/docs/editor/tasks):** Generates `Build`, `Rebuild`, `Clean`, and `Install` tasks for each configured toolchain, platform, and configuration. For Android projects, it also creates chained `Run Android debug` / `Run Android release` tasks (`Build` → `Install` → `android_watcher.sh`).
* **[`launch.json`](https://code.visualstudio.com/docs/cpp/launch-json-reference):** Generates debugger launch configurations (`cppdbg` / `cppvsdbg`) and `Host` configurations for Emscripten builds.

Whenever you change your project configuration, run the **`CppMagic - Prepare Visual Studio Code`** task directly from VS Code to refresh these files:

```json
{
  "type": "shell",
  "command": "cppmagic.py",
  "label": "CppMagic - Prepare Visual Studio Code",
  "presentation": {
    "echo": true,
    "reveal": "always",
    "focus": true,
    "panel": "shared"
  },
  "problemMatcher": [],
  "args": [
    "prepare",
    "-e",
    "vscode"
  ]
}
```