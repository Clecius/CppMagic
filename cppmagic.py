#!/usr/bin/python3
# coding=utf-8

#+-------
#| CppMagic - Deoclecio Freire 2019-2026
#|
#| A lightweight Python 3 build helper for cross-platform C/C++ projects —
#|   designed to work with any simple text editor or Visual Studio Code,
#|   without heavy build-system boilerplate.
#|
#| https://github.com/Clecius/CppMagic.git
#|

# pylint: disable=E1101

VERSION = '1.1.0'

import platform
import os
import sys
import shutil
import argparse
import hashlib
import shutil
import importlib.util
clrma = importlib.util.find_spec('colorama')
if clrma:
  from colorama import init
  init(autoreset=True)
  from colorama import Fore, Back, Style
else:
  class _ColorStub(object):
    def __getattr__(self, name):
      return ''
  Fore = Back = Style = _ColorStub()
import json
import fnmatch
import glob
import http.server
import socketserver
import webbrowser
import time
import xml.etree.ElementTree as ET
from concurrent.futures import CancelledError, ThreadPoolExecutor, as_completed
from subprocess import PIPE, Popen, run as subprocess_run
from threading import Lock
from timeit import default_timer as timer
from pathlib import Path


# === Magic Behavior ===
RSlash = True # Use right slash in Windows
VscGen = ['x64', 'x86', 'arm', 'wasm'] # Platforms to gerenerate Visual Studio Code Tasks and Launchers
ConfigBak = False
# ===

JVar = {}

DEF_CONFIG_DIR = 'cppmagic'
DEF_CONFIG_PRJ = 'project'

CMD_BUILD = 'build'
CMD_REBUILD = 'rebuild'
CMD_CLEAN = 'clean'
CMD_PREPARE = 'prepare'
CMD_DISCOVER = 'discover'
CMD_INSTALL = 'install'
CMD_HOST = 'host'

MODE_ALL = 'all'
MODE_MSVC = 'msvc'
MODE_GCC = 'gcc'
MODE_CLANG = 'clang'
MODE_EMCC = 'emcc'
MODE_ANDROID = 'android'

ENV_SIMPLE = 'simple'
ENV_VSCODE = 'vscode'

PROJECT_NAME = 'project_name'
INCLUDE = 'include'
SOURCE = 'source'
INSTALL = 'install'
PREFIX = 'prefix'
OUTPUT = 'output'
CLEAN = 'clean'
OUT_DIR = 'out_dir'
OUT_FILE = 'out_file'
SHELL_FILE = 'shell_file'
SETTINGS = 'settings'
LSETTINGS = 'link_settings'
EMBED_FILE = 'embed_file'
PRELOAD_FILE = 'preload-file'
INT_DIR = 'int_dir'
TMP_DIR = 'tmp_dir'
LIB_DIR = 'lib_dir'
RTLIB_DIR = 'rtlib_dir'
INTELLISENSE = 'intellisense'
LAUNCH = 'launch'
RUN = 'run'
CWD = 'cwd'
ARGS = 'args'

JENV = 'env'
JVAR = 'var'
IMPORT = 'import'
TOOL_DIR = 'tool_dir'
LIB = 'lib'

COMMON = 'common'
GCC = 'gcc'
GPP = 'gpp'
LCC = 'clang'
LPP = 'clangpp'
ECC = 'emcc'
EPP = 'em++'
EAR = 'emar'
ERANLIB = 'emranlib'
X86 = 'x86'
X64 = 'x64'
ARM = 'arm'
ARM64 = 'arm64'
WASM = 'wasm'
ANDROID = 'android'
DEBUG = 'debug'
RELEASE = 'release'
PREPROC = 'preprocessor'
COMPILE = 'compile'
LINK = 'link'
GENLIB = 'genlib'
AR = 'ar'
RANLIB = 'ranlib'
MODULES = 'modules'
PKGCONF = 'pkg-config'
LIBC = 'libc'
JAVAC = 'javac'

MSVC_CFG = 'msvc.json'
MSVC_RUN = 'msvc.bat'
MSVC_CPL = 'msvc-cpl.par'
MSVC_LNK = 'msvc-lnk.par'
MSVC_HDR = 'msvc-header.json'
FLAGS_FP = 'flags'  # fingerprint of compile flags in *-header.json

GCC_CFG = 'gcc.json'
GCC_GCC = 'gcc-gcc.par'
GCC_GPP = 'gcc-gpp.par'
GCC_LNK = 'gcc-lnk.par'
GCC_HDR = 'gcc-header.json'

CLANG_CFG = 'clang.json'
CLANG_LCC = 'clang-lcc.par'
CLANG_LPP = 'clang-lpp.par'
CLANG_LNK = 'clang-lnk.par'
CLANG_HDR = 'clang-header.json'

EMCC_CFG = 'emcc.json'
EMCC_LCC = 'emcc-lcc.par'
EMCC_LPP = 'emcc-lpp.par'
EMCC_LNK = 'emcc-lnk.par'
EMCC_HDR = 'emcc-header.json'


ANDROID_ENV = 'android'

AE_HOME = 'Home'
AE_BUILD_TOOLS = 'BuildTools'
AE_PLATFORM = 'Platform'
AE_NDK = 'NDK'
AE_GLUE = 'Glue'
AE_ABI = 'ABI'
AE_API_LEVEL = 'APILevel'
AE_SDK_VERSION = 'SDKVersion'
AE_RESOURCES = 'Resources'
AE_KEYSTOR = 'KeyStore'
AE_KEY_ALIAS = 'KeyAlias'
AE_KEY_PASSWD = 'KeyPassword'
AE_LOGCAT = 'Logcat'

AT_AAPT = 'aapt2'
AT_D8 = 'd8'
AT_ZIPALIGN = 'zipalign'
AT_APKSIGNER = 'apksigner'

ANDROID_CFG = 'android.json'
ANDROID_LCC = 'android-lcc.par'
ANDROID_LPP = 'android-lpp.par'
ANDROID_LNK = 'android-lnk.par'
ANDROID_HDR = 'android-header.json'


BuildCmd = []
BuildDef = []
BuildInc = []
ErrorLst = []
DumpMsgLst = {}
DML_Err = 'error'
DML_CMg = 'cppmag'

Command = ""
Mode = ""
Platform = ""
Configuration = ""
Host = ""
ProjectDir = ""
ConfigDir = ""
ProjectJson = ""
PrjJsonLoaded = False
ProjectName = ""
TmpDir = ""
OutDir = ""
RunDir = ""
OutFile = ""
IntDir = ""
PubDir = ""
Jobs = 1  # parallel compile workers (set from -J/--jobs)

AndroidHome: str | None = None
AndroidBuildTools: str | None = None
AndroidPlatform: str | None = None
AndroidNDK: str | None = None
AndroidGlue: str | None = None
AndroidABI: str | None = None
AndroidAPILevel: str | None = None
AndroidSDKVersion: str | None = None
AndroidResources: str | None = None
AndroidKeyStore: str | None = None
AndroidKeyAlias: str | None = None
AndroidKeyPassword: str | None = None
AndroidLogcatOpt: str | None = None
AndroidAdbPath: str | None = None

MainCPP = """#include <iostream>
int main(int argc, char *argv[])
{
  std::cout << "Hello CppMagic!" << std::endl;
}"""
GitIgnore = """.vscode
build
temp"""

OsResp = ''
OsOut = ''
OsError = ''

def DumpMessages():
  global DumpMsgLst
  CMgLst = DumpMsgLst[DML_CMg]
  if len(CMgLst) > 0:
    print(Fore.MAGENTA + "CppMagic messages:" + Fore.RESET)
    for e in CMgLst:
      print(e)
    print(Fore.RESET)
  ErrLst = DumpMsgLst[DML_Err]
  if len(ErrLst) > 0:
    print(Fore.RED + "Errors list:" + Fore.RESET)
    for e in ErrLst:
      print(e)
    print(Fore.RESET)

def FixSlash(value, force = None):
  V = os.path.normpath(value)
  slash = RSlash
  if force != None:
    slash = force
  if slash:
    V = V.replace('\\', '/')
  else:
    V = V.replace('/', '\\')
  if platform.system() == 'Windows' and (V[1] == ':'):
    # Capital drive letter on windows.
    V = '{0}{1}'.format(V[0].upper(),V[1:])
  return V

def FullMergeDict(D1, D2):
  """Merge D2 into D1. Dicts recurse; lists extend; scalars: later (D2) wins."""
  for key, value in list(D1.items()):
    if key in D2:
      if isinstance(value, dict) and isinstance(D2[key], dict):
        FullMergeDict(D1[key], D2[key])
      elif isinstance(value, list) or isinstance(D2[key], list):
        if not isinstance(value, list):
          D1[key] = [value]
        if isinstance(D2[key], list):
          D1[key].extend(D2[key])
        else:
          D1[key].append(D2[key])
      else:
        # Both scalars (str/int/float/bool/None): imported config wins
        D1[key] = D2[key]
  for key, value in D2.items():
    if key not in D1:
      D1[key] = value

def Mkd(value):
  if value and (not os.path.exists(value)):
    os.makedirs(value)
  return value

def OsCmd(cmd, wait=True, cwd=None):
  """Run a command.

  - cmd as list/tuple: exec without shell (preferred).
  - cmd as str: legacy shell path (MSVC vcvars chains, ListHeader, etc.).
  - wait=False: fire-and-forget (returns 0 immediately).
  """
  global OsResp
  global OsOut
  global OsError
  OsResp = ''
  OsOut = ''
  OsError = ''
  if isinstance(cmd, (list, tuple)):
    if not wait:
      try:
        Popen(list(cmd), cwd=cwd)
      except OSError as e:
        OsError = str(e)
        OsResp = OsError
        return 1
      return 0
    try:
      r = subprocess_run(list(cmd), capture_output=True, text=True,
                         encoding='utf-8', errors='replace', cwd=cwd)
      OsOut = r.stdout or ''
      OsError = r.stderr or ''
      if OsError:
        OsResp = OsOut + ('\n' if OsOut else '') + OsError
      else:
        OsResp = OsOut
      return r.returncode if r.returncode is not None else 0
    except OSError as e:
      OsError = str(e)
      OsResp = OsError
      return 1
  # String command via interactive shell (MSVC / multi-statement)
  Posix = 'posix' in sys.builtin_module_names
  if Posix:
    Shell = '/bin/sh'
    OsProc = Popen(Shell, shell=True, encoding='utf-8', bufsize=-1, close_fds=Posix,
                   stdout=PIPE, stderr=PIPE, stdin=PIPE, cwd=cwd)
  else:
    Shell = 'cmd.exe'
    OsProc = Popen(Shell, shell=True, universal_newlines=True, bufsize=-1, close_fds=Posix,
                   stdout=PIPE, stderr=PIPE, stdin=PIPE, cwd=cwd)
  if wait:
    OsOut, OsError = OsProc.communicate(cmd)
    OsOut = OsOut or ''
    OsError = OsError or ''
    if len(OsError) > 0:
      OsResp = OsOut + '\n' + OsError
    else:
      OsResp = OsOut
  else:
    OsProc.stdin.write(cmd)
    OsProc.stdin.flush()
  Ret = OsProc.returncode
  return Ret if Ret is not None else 0

def OsListText(text, showerrors):
  """Colorize and print compiler output from a string (thread-safe print path)."""
  global OsResp
  OsResp = text if text is not None else ''
  OsList(showerrors)

def OsList(showerrors):
  global DumpMsgLst
  EWN = 0
  Sqg = -1
  for l in OsResp.split('\n'):
    if (showerrors):
      Normal = True
      if Mode == MODE_MSVC:
        for x in [[': fatal', 3, Fore.RED], [': error', 1, Fore.RED], [': warning', 2, Fore.YELLOW], [': note', 3, Fore.CYAN]]:
          W = l.lower().find(x[0])
          if (W > -1):
            S1 = l.find(':', W +1)
            Normal = False
            PLin = l[:W + 1] + x[2] + l[W + 1:S1 + 1].upper() + Fore.RESET + l[S1 + 1:]
            print(PLin)
            if (x[2] == Fore.RED):
              DumpMsgLst[DML_Err].append(PLin)
      else:
        for x in [[' error: ', 1, Fore.RED], [' warning: ', 2, Fore.YELLOW], [' note: ', 3, Fore.CYAN]]:
          W = l.lower().find(x[0])
          if (W > -1):
            S1 = l.find(':', 0, W)
            S2 = -1
            if (S1 > -1):
              S2 = l.find(':', S1 + 1, W)
              if (S2 > -1):
                EWN = x[1]
                Normal = False
                Sqg = 3
                PLin = l[:W] + x[2] + x[0].upper() + Fore.RESET + l[W + len(x[0]):]
                print(PLin)
                if (x[2] == Fore.RED):
                  DumpMsgLst[DML_Err].append(PLin)
                break
        if Sqg > -1:
          Sqg -= 1
          if (Sqg == 0):
            if (l.strip()[:1] == '^') or (l.strip()[:1] == '~'):
              Normal = False
              if EWN == 1:
                print(Fore.RED + l)
              elif EWN == 2:
                print(Fore.YELLOW + l)
              elif EWN == 3:
                print(Fore.CYAN + l)
      if Normal:
        print(l)
    else:
      print (l)

def RemoveDict(dlist, dprop, dvalue):
  Found = True
  while Found:
    Count = 0
    Found = False
    for Conf in dlist:
      PValue = Conf.get(dprop, '-novalue-')
      if PValue == dvalue:
        Found = True
        break
      Count += 1
    if Found:
      del dlist[Count]

def Splt(value, sep):
  S = []
  if ',' in value:
    S = value.split(sep)
  else:
    S.append(value)
  return S

def versionvalue(version):
  l = [int(x, 10) for x in version.split('.')]
  l.reverse()
  return sum(x * (100 ** i) for i, x in enumerate(l))

def which(pgm):
  path = os.getenv('PATH')
  Bin = pgm
  if platform.system() == 'Windows':
    Bin = pgm + '.exe'
  for p in path.split(os.path.pathsep):
    x = os.path.join(p, Bin)
    if os.path.exists(p) and os.access(x, os.X_OK):
      return os.path.join(p, Bin)


def LoadJson(file):
  """Load JSON, allowing full-line // comments (simple JSONC)."""
  with open(file) as J:
    lines = J.readlines()
  JText = ''
  for l in lines:
    t = l.strip()
    if len(t) > 0:
      p = t.find('//')
      if not p == 0:
        JText += t
  try:
    return json.loads(JText)
  except json.JSONDecodeError as e:
    print(Fore.RED + 'JSON error in {0}: {1}'.format(file, e))
    return {}

def MsvcDiscover():
  BinPath = {}
  VsDir = []
  print (Fore.MAGENTA + 'Discovering MSVC...')
  ProgDir = []
  ProgDir.append(os.environ.get('ProgramFiles')) # Uses default PF directory.
  ProgDir.append(os.environ.get('ProgramFiles(x86)')) # Uses x86 specific PF directory.
  for pd in ProgDir:
    for f in os.listdir(pd): # Cycle through all directorys in PF;
      if 'visual studio' in f.lower(): # If path contains VS stuff,
        for root, _, files in os.walk(os.path.join(pd, f)): # Check files within;
          if 'cl.exe' in files: # If compiler found,
            VsDir.append(root) # Store path for analysis.
    if len(VsDir) > 0:
      break

  COpt = {}
  if len(VsDir) > 0: # If something to analysis,
    for v in VsDir: # Cycle through stored path;
      vd = v.lower() # To lower case for better comparison.
      Batch = ''
      cdir = os.path.split(vd) # Compiler directory AKA TARGET compiler.
      hdir = os.path.split(cdir[0]) # Upper directory AKA HOST compiler.
      if 'host' in hdir[1]: # Check if new Visual Studio installation schema,
        bdir = os.path.split(hdir[0]) # Get current directory.
        hdir = hdir[1][-3:] # Set HOST compiler.
        while bdir[1] != 'vc' and bdir[1] != '': #Seek up directories for VC;
          bdir = os.path.split(bdir[0])
        if bdir[1] != '': # If VC found, build Batch name.
          h = hdir # Host
          t = cdir[1] # Target
          ht = '' # Combination
          if h == 'x64': # Convert x64 constant to Microsoft's Bullshit 'amd64'. =P
            h = 'amd64'
          if t == 'x64':
            t = 'amd64'
          if t == h: # if Host and Target equals,
            if '86' in h: # Another conversion for Microsoft's Dismantling. XP
              ht = '32'
            else:
              ht = '64'
          else:
            ht = h + '_' + t
          bat = 'vcvars' + ht + '.bat' # Build batch file name
          Batch = os.path.join(bdir[0], 'VC', 'Auxiliary', 'Build', bat) # Batch file localization.
        cdir = cdir[1] # Set TARGET compiler.
      else: # Old Visual Studio installation,
        if "_" in cdir[1]: # Is TARGET and HOST in directory name?
          hdir = cdir[1].split("_")[0] # Set HOST compiler.
          cdir = cdir[1].split("_")[1] # Set TARGET compiler.
        else: # Assume boot TARGET and HOST equals.
          hdir = cdir[1]
          cdir = cdir[1]
        if hdir == 'amd64': # Unbullshiting Microsoft's Dismantling.
          hdir = 'x64'
        if cdir == 'amd64':
          cdir = 'x64'
        for f in os.listdir(v): # Find the Batch file,
          if 'vcvars' in f.lower(): # that starts with 'vsvars'
            if not 'phone' in f.lower(): # and not contais 'phone'
              Batch = os.path.join(v, f) # Batch file localization.
              break
      if hdir == Host and os.path.exists(Batch): # If HOST matches system host platform.
        Vers = '0' # Default compiler version. =P
        vdir = os.path.split(v)
        while '.' not in vdir[1] and vdir[1] != '': # Try to find some version within directory path.
          vdir = os.path.split(vdir[0])
        if vdir[1] != '':
          if ' ' in vdir[1]: # If thers is words amid version number.
            for w in vdir[1].split(' '):
              if '.' in w:
                vdir = w
                break
          else:
            vdir = vdir[1]
          vdir = vdir.split('.')
          Vers = vdir[0] + (vdir[1] + '000')[:3]
        Exec = os.path.join(v, 'cl.exe')
        hd = hdir + '_' + cdir
        if hd in COpt:
          if COpt[hd][0] < Vers:
            COpt[hd] = [Vers, FixSlash(Batch), FixSlash(Exec)]
        else:
          COpt[hd] = [Vers, FixSlash(Batch), FixSlash(Exec)]
  if COpt:
    for o in COpt:
      BinPath[o + '-bat'] = COpt[o][1]
      BinPath[o + '-exe'] = COpt[o][2]
  else:
    print (Fore.RED + 'No MSVC compiler found!')
  return BinPath

def GCCDiscover():
  BinPath = {}
  print (Fore.MAGENTA + 'Discovering GCC...')
  Cmd = which('g++')
  if Cmd:
    BinPath[GPP] = Cmd
  Cmd = which('gcc')
  if Cmd:
    BinPath[GCC] = Cmd
  Cmd = which('ar')
  if Cmd:
    BinPath[AR] = Cmd
  Cmd = which('ranlib')
  if Cmd:
    BinPath[RANLIB] = Cmd
  Cmd = which(PKGCONF)
  if Cmd:
    BinPath[PKGCONF] = Cmd
  return BinPath

def ClangDiscover():
  BinPath = {}
  print (Fore.MAGENTA + 'Discovering CLANG...')
  Cmd = which('clang++')
  if Cmd:
    BinPath[LPP] = Cmd
  Cmd = which('clang')
  if Cmd:
    BinPath[LCC] = Cmd
  Cmd = which('ar')
  if Cmd:
    BinPath[AR] = Cmd
  Cmd = which('ranlib')
  if Cmd:
    BinPath[RANLIB] = Cmd
  Cmd = which(PKGCONF)
  if Cmd:
    BinPath[PKGCONF] = Cmd
  return BinPath

def EmsdkDiscover():
  BinPath = {}
  print (Fore.MAGENTA + 'Discovering Emscripten...')
  Cmd = which(EPP)
  if Cmd:
    BinPath[EPP] = Cmd
  Cmd = which(ECC)
  if Cmd:
    BinPath[ECC] = Cmd
  Cmd = which(EAR)
  if Cmd:
    BinPath[EAR] = Cmd
  Cmd = which(ERANLIB)
  if Cmd:
    BinPath[ERANLIB] = Cmd
  return BinPath

def MacroResolve(data):
  Ret = data
  B = Ret.find('${')
  while B >= 0:
    E = Ret.find('}', B)
    if E >= 0:
      Id = Ret[B+2:E].lower()
      Value = ''
      if Id[:4] == JVAR + ':': # Variables
        Id = Ret[B+2:E][4:]
        Value = JVar.get(Id, '')
        if Value:
          if Id[-3:].lower() == 'dir':
            Value = FixSlash(Value) + ('/' if RSlash else os.path.sep)
        else:
          Value = f'{{var:?{Id}?}}'
      elif Id[:4] == JENV + ':': # SO Environment Variables
        Id = Ret[B+2:E][4:]
        Value = os.getenv(Id, '')
        if not Value:
          Value = f'{{env:?{Id}?}}'
      else: # Internal Variables
        if Id == 'command':
          Value = Command
        elif Id == 'mode':
          Value = Mode
        elif Id == 'platform':
          Value = Platform
        elif Id == 'configuration':
          Value = Configuration
        elif Id == 'machine':
          Value = platform.system().lower() + '-' + platform.machine().lower()
        elif Id == 'system':
          Value = platform.system().lower()
        elif Id == 'host':
          Value = Host
        elif Id == 'projectdir':
          Value = ProjectDir
        elif Id == 'configdir':
          Value = ConfigDir
        elif Id == 'tempdir':
          Value = TmpDir
        elif Id == 'outdir':
          Value = OutDir
        elif Id == 'rundir':
          Value = RunDir
        elif Id == 'outfile':
          Value = OutFile
        elif Id == 'intdir':
          Value = IntDir
        elif Id == 'projectname':
          Value = ProjectName
        elif Id == 'libc':
          libc_info = platform.libc_ver()
          Value = libc_info[0] + '_' + libc_info[1]
        elif Id == 'sep':
          Value = os.path.sep

        if Mode == MODE_ANDROID:
          if Id == 'clangabi':
            Value = '!NO_ABI!'
            if AndroidABI == 'arm64-v8a':
              Value = 'aarch64-linux-android'
            elif AndroidABI == 'armeabi-v7a':
              Value = 'armv7a-linux-androideabi'
            elif AndroidABI == 'x86_64':
              Value = 'x86_64-linux-android'
            elif AndroidABI == 'x86':
              Value = 'i686-linux-android'
          elif Id == 'ahome' or Id == 'androidhome':
            Value = AndroidHome
          elif Id == 'abuildtools' or Id == 'androidbuildtools':
            Value = AndroidBuildTools
          elif Id == 'aplatform' or Id == 'androidplatform':
            Value = AndroidPlatform
          elif Id == 'andk' or Id == 'androidndk':
            Value = AndroidNDK
          elif Id == 'aglue' or Id == 'androidglue':
            Value = AndroidGlue
          elif Id == 'aabi' or Id == 'androidabi':
            Value = AndroidABI
          elif Id == 'aapilevel' or Id == 'androidapilevel':
            Value = AndroidAPILevel
          elif Id == 'asdkversion' or Id == 'androidsdkversion':
            Value = AndroidSDKVersion
          elif Id == 'aresources' or Id == 'androidresources':
            Value = AndroidResources
          elif Id == 'akeystore' or Id == 'androidkeystore':
            Value = AndroidKeyStore
          elif Id == 'akeyalias' or Id == 'androidkeyalias':
            Value = AndroidKeyAlias
          elif Id == 'akeypassword' or Id == 'androidkeypassword':
            Value = AndroidKeyPassword

        if Value and len(Value) > 0:
          if Id[-3:] == 'dir':
            Value = FixSlash(Value) + ('/' if RSlash else os.path.sep)
        else:
          Value = '{?' + Id + '?}'
      Ret = Ret[:B] + Value + Ret[E+1:]
      B = Ret.find('${')
    else:
      B = Ret.find('${', B + 1)
  return Ret

def ProcessJsonImport(data):
  global PrjJsonLoaded
  Ret = True
  Impts = []
  for key, value in data.items():
    if key == IMPORT:
      if type(value) is list:
        Impts.extend(value)
      elif type(value) is str:
        if ',' in value:
          Impts = value.split(',')
        else:
          Impts.append(value)
      break
  data.pop(IMPORT, '')
  for i in Impts:
    i = MacroResolve(i)
    TDat = []
    if os.path.isfile(i):
      if i == ProjectJson:
        PrjJsonLoaded = True
      TDat = LoadJson(i)
      if len(TDat) > 0:
        FullMergeDict(data, TDat)
    else:
      print (Fore.RED + 'Cannot import non existent configuration file: ' + i)
  if not PrjJsonLoaded:
    if os.path.isfile(ProjectJson):
      TDat = LoadJson(ProjectJson)
      if len(TDat) > 0:
        FullMergeDict(data, TDat)
        PrjJsonLoaded = True
  if Ret:
    if IMPORT in data:
      Ret = ProcessJsonImport(data)
  return Ret

def ProcessJVar(data):
  if data.get(JVAR, {}):
    for k, v in data[JVAR].items():
      if type(v) is str:
        JVar[k] = MacroResolve(v)

def WriteLibFlag(stream, v):
  """Write a library entry for Unix-like linkers. Pass-through raw -flags."""
  v = v.strip()
  if not v:
    return
  if v.startswith('-'):
    stream.write('{0} '.format(v))
  else:
    stream.write('-l{0} '.format(MacroResolve(v)))

def IsStaticLib(data):
  if data.get(COMMON, {}) and (GENLIB in data[COMMON]):
    return True
  if data.get(Platform, {}) and data[Platform].get(Configuration, {}) and (GENLIB in data[Platform][Configuration]):
    return True
  return False

def NormalizeUnixStaticLib(outfile):
  """Ensure static library path is libNAME.a; remove existing file if present."""
  if os.path.isfile(outfile):
    os.remove(outfile)
  if not outfile.lower().endswith('.a'):
    outfile += '.a'
  Of = os.path.basename(outfile)
  Op = os.path.dirname(outfile)
  if Of.lower()[:3] != 'lib':
    Of = 'lib' + Of
  return os.path.join(Op, Of)

def WriteUnixCompileFlags(stream, data, compiler, pkgcfg, emcc_settings=False):
  """Write shared compile flags (no -c, no sources) for GCC/Clang/EMCC response files."""
  if data.get(COMMON, {}):
    if data[COMMON].get(COMPILE, {}):
      for v in data[COMMON][COMPILE].get(COMMON, {}) or []:
        stream.write('{0} '.format(MacroResolve(str(v).strip())))
      for v in data[COMMON][COMPILE].get(compiler, {}) or []:
        stream.write('{0} '.format(MacroResolve(str(v).strip())))
    if emcc_settings and data[COMMON].get(SETTINGS, {}):
      for v in data[COMMON][SETTINGS].get(COMMON, {}) or []:
        stream.write('-s {0} '.format(MacroResolve(str(v).strip())))
      for v in data[COMMON][SETTINGS].get(compiler, {}) or []:
        stream.write('-s {0} '.format(MacroResolve(str(v).strip())))
  if data.get(Platform, {}) and data[Platform].get(Configuration, {}):
    cfg = data[Platform][Configuration]
    if cfg.get(COMPILE, {}):
      for v in cfg[COMPILE].get(COMMON, {}) or []:
        stream.write('{0} '.format(MacroResolve(str(v).strip())))
      for v in cfg[COMPILE].get(compiler, {}) or []:
        stream.write('{0} '.format(MacroResolve(str(v).strip())))
    if emcc_settings and cfg.get(SETTINGS, {}):
      for v in cfg[SETTINGS].get(COMMON, {}) or []:
        stream.write('-s {0} '.format(MacroResolve(str(v).strip())))
      for v in cfg[SETTINGS].get(compiler, {}) or []:
        stream.write('-s {0} '.format(MacroResolve(str(v).strip())))
  if pkgcfg.get('Bld'):
    for v in pkgcfg['Bld']:
      stream.write('{0} '.format(v))
  for v in BuildDef:
    stream.write('-D"{0}" '.format(v.strip()))
  if pkgcfg.get('Pre'):
    for v in pkgcfg['Pre']:
      stream.write('-D{0} '.format(v))
  for v in BuildInc:
    stream.write('-I"{0}" '.format(v.strip()))
  if pkgcfg.get('Inc'):
    for v in pkgcfg['Inc']:
      stream.write('-I{0} '.format(v))

def _compile_one_unix(compiler_bin, flags_file, obj, src, use_pipe, cwd):
  """Worker: compile one TU without touching OsCmd globals (thread-safe)."""
  cmd = [compiler_bin]
  if use_pipe:
    cmd.append('--pipe')
  cmd.extend(['-c', '@' + flags_file, '-o', obj, src])
  try:
    r = subprocess_run(cmd, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=cwd)
    out = r.stdout or ''
    err = r.stderr or ''
    text = out + (('\n' + err) if err else '')
    return src, r.returncode if r.returncode is not None else 0, text
  except OSError as e:
    return src, 1, str(e)

def CompileUnixSources(compiler_bin, flags_file, sources, lstobj, use_pipe=True, jobs=None):
  """Compile each source with explicit -o. Parallel when jobs > 1."""
  if jobs is None:
    jobs = Jobs
  work = []
  for s in sources:
    o = lstobj.get(s)
    if o:
      work.append((s, o))
  if not work:
    return 0
  cwd = os.getcwd()
  Ok = 0
  if jobs <= 1 or len(work) == 1:
    for s, o in work:
      src, code, text = _compile_one_unix(compiler_bin, flags_file, o, s, use_pipe, cwd)
      OsListText(text, True)
      if code != 0:
        return code
    return 0
  # Parallel: print results as they finish; stop submitting on first failure
  print(Fore.CYAN + '  (parallel jobs: {0})'.format(jobs))
  print_lock = Lock()
  Ok = 0
  with ThreadPoolExecutor(max_workers=jobs) as pool:
    futures = {
      pool.submit(_compile_one_unix, compiler_bin, flags_file, o, s, use_pipe, cwd): s
      for s, o in work
    }
    for fut in as_completed(futures):
      if fut.cancelled():
        continue
      try:
        src, code, text = fut.result()
      except CancelledError:
        continue

      with print_lock:
        if text and text.strip():
          print(Fore.RESET + '--- ' + src)
          OsListText(text, True)
        if code != 0 and Ok == 0:          # registra só o primeiro erro
          Ok = code
          # Cancela apenas os que ainda não começaram
          for f in futures:
            if not f.done():
              f.cancel()
  return Ok

def BuildCompileCommandEntries(compiler_bin, flags_file, lstobj, use_pipe=True):
  """Build compile_commands.json entries for clangd / VS Code."""
  flags = ''
  if flags_file and os.path.isfile(flags_file):
    with open(flags_file, 'r') as f:
      flags = f.read().strip()
  pipe = '--pipe ' if use_pipe else ''
  entries = []
  directory = ProjectDir if ProjectDir else os.getcwd()
  for src, obj in sorted(lstobj.items()):
    # Expand @flags into the command line so tools without response-file support work
    cmd = '"{0}" {1}-c {2} -o "{3}" "{4}"'.format(compiler_bin, pipe, flags, obj, src)
    entries.append({
      'directory': directory,
      'command': cmd,
      'file': src,
      'output': obj
    })
  return entries

def WriteCompileCommands(entries, merge=True):
  """Write compile_commands.json at project root (merged by file path)."""
  if not entries:
    return
  path = FixSlash(os.path.join(ProjectDir, 'compile_commands.json'))
  existing = []
  if merge and os.path.isfile(path):
    try:
      existing = json.load(open(path))
      if not isinstance(existing, list):
        existing = []
    except (json.JSONDecodeError, OSError):
      existing = []
  by_file = {}
  for e in existing:
    if isinstance(e, dict) and e.get('file'):
      by_file[e['file']] = e
  for e in entries:
    by_file[e['file']] = e
  merged = [by_file[k] for k in sorted(by_file.keys())]
  try:
    with open(path, 'w') as f:
      json.dump(merged, f, indent=2)
    # Also keep a copy next to temp artifacts for this mode
    if TmpDir:
      Mkd(TmpDir)
      with open(FixSlash(os.path.join(TmpDir, 'compile_commands.json')), 'w') as f:
        json.dump(entries, f, indent=2)
  except OSError as e:
    print(Fore.YELLOW + 'Could not write compile_commands.json: ' + str(e))

def RunOutput(data, outfile):
  """Execute build product using run.cwd / run.args from project config."""
  if not outfile or not os.path.exists(outfile):
    print(Fore.RED + 'Output file not found to run: ' + str(outfile))
    return 1
  cwd = RunDir if RunDir else OutDir
  run_args = []
  if data and data.get(RUN, {}):
    rcwd = data[RUN].get(CWD, '')
    if rcwd:
      cwd = FixSlash(MacroResolve(rcwd))
    for a in data[RUN].get(ARGS, []) or []:
      run_args.append(MacroResolve(str(a)))
  if not cwd or not os.path.isdir(cwd):
    cwd = os.path.dirname(outfile) or ProjectDir
  print(Fore.MAGENTA + 'Running...')
  print(Fore.CYAN + outfile + ((' ' + ' '.join(run_args)) if run_args else ''))
  print(Fore.RESET + '  cwd: ' + cwd)
  try:
    cmd = [outfile] + run_args
    r = subprocess_run(cmd, cwd=cwd)
    return r.returncode if r.returncode is not None else 0
  except OSError as e:
    print(Fore.RED + 'Failed to run: ' + str(e))
    return 1

def ValidateConfig(data):
  """fatals and warnings for common config issues."""
  global PrjJsonLoaded
  if not PrjJsonLoaded:
    print(Fore.RED + 'Cannot proceed without a project configuration file.' + Fore.RESET)
    return False

  src = data.get(SOURCE, {}) or {}
  c_list = src.get('c', []) or []
  cpp_list = src.get('cpp', []) or []
  if not c_list and not cpp_list:
    print(Fore.RED + 'No source files listed in configuration.')
    return False

  if TOOL_DIR in data:
    tools = data.get(TOOL_DIR, {}) or {}
    missing_tools = []
    for k, v in tools.items():
      if v and isinstance(v, str):
        tools[k] = FixSlash(MacroResolve(v))
        if not os.path.isfile(tools[k]):
          missing_tools.append('{0}={1}'.format(k, tools[k]))
    if missing_tools:
      print(Fore.YELLOW + 'Warning: tool path(s) not found:')
      for t in missing_tools:
        print(Fore.YELLOW + '  ' + t)
  else:
    print (Fore.WHITE + Back.RED + 'Missing building tools!')
    return False

  for inc in data.get(INCLUDE, []) or []:
    if not isinstance(inc, str):
      continue
    p = FixSlash(MacroResolve(inc.strip()))
    if p and not os.path.isdir(p):
      print(Fore.YELLOW + 'Warning: include path not found: ' + p)
  for ld in data.get(LIB_DIR, []) or []:
    if not isinstance(ld, str):
      continue
    p = FixSlash(MacroResolve(ld.strip()))
    if p and not os.path.isdir(p):
      print(Fore.YELLOW + 'Warning: library path not found: ' + p)

  return True

def WriteGenlibModules(stream, data, mod_list, obj_link):
  """Resolve genlib module list (.o / .a) into link response file entries."""
  ModSeek = [IntDir]
  if data.get(LIB_DIR, {}):
    for v in data[LIB_DIR]:
      ModSeek.append(FixSlash(MacroResolve(v.strip())))
  for Ml in mod_list:
    MOk = False
    for Ms in ModSeek:
      Mfile = os.path.join(Ms, Ml)
      if os.path.isfile(Mfile):
        if Mfile.endswith('.a'):
          ADir = os.path.join(IntDir, Ml)
          if os.path.exists(ADir):
            shutil.rmtree(ADir)
          Mkd(ADir)
          CDir = os.path.abspath(os.getcwd())
          os.chdir(ADir)
          ar_bin = BuildCmd[2] if len(BuildCmd) > 2 and BuildCmd[2] else AR
          if OsCmd('"{0}" x {1}'.format(ar_bin, Mfile)) == 0:
            if OsCmd('"{0}" t {1}'.format(ar_bin, Mfile)) == 0:
              for o in OsResp.split('\n'):
                if len(o) > 0:
                  MExt = os.path.join(ADir, o)
                  if os.path.isfile(MExt):
                    stream.write('{0} '.format(MExt))
                  else:
                    print(Fore.YELLOW + 'Bad module [' + o + "] extracted from " + Ml + " !")
          os.chdir(CDir)
        else:
          stream.write('{0} '.format(Mfile))
        MOk = True
        break
      else:
        for Ol in obj_link:
          if Ol == Mfile:
            stream.write('{0} '.format(Mfile))
            MOk = True
            break
        if MOk:
          break
    if not MOk:
      print(Fore.YELLOW + 'Module [' + Ml + "] not found!")

def ObjectFilePath(source, objext, stem_counts):
  """Unique object path under IntDir. Keeps basename when unique among TUs."""
  base = os.path.basename(source)
  stem = base[:base.rfind('.')] if '.' in base else base
  if stem_counts.get(stem, 0) <= 1:
    name = stem + objext
  else:
    digest = hashlib.md5(FixSlash(source).encode('utf-8')).hexdigest()[:8]
    name = '{0}.{1}{2}'.format(stem, digest, objext)
  return FixSlash(os.path.join(IntDir, name))

def BuildFlagsFingerprint(data):
  """Fingerprint of defines, includes and compile flags for incremental rebuild."""
  parts = []
  for v in BuildDef:
    parts.append('D:' + str(v))
  for v in BuildInc:
    parts.append('I:' + str(v))
  def add_compile(section):
    if not section:
      return
    comp = section.get(COMPILE, {})
    if isinstance(comp, dict):
      for k in (COMMON, GCC, GPP, LCC, LPP, ECC, EPP):
        for fl in comp.get(k, []) or []:
          parts.append('C:{0}:{1}'.format(k, fl))
    elif isinstance(comp, list):
      for fl in comp:
        parts.append('C:' + str(fl))
  if data.get(COMMON):
    add_compile(data[COMMON])
  if data.get(Platform) and data[Platform].get(Configuration):
    add_compile(data[Platform][Configuration])
  return hashlib.sha256('\n'.join(parts).encode('utf-8')).hexdigest()[:16]

def ListHeader(data, source, ccpp, object):
  Ret = []
  Cmd = ''
  Ppd = ''
  Inc = ''
  Tag = 'including file:'
  if Mode == MODE_MSVC:
    for v in BuildDef:
      Ppd += '/D"{0}" '.format(v)
    for v in BuildInc:
      Inc += '/I"{0}" '.format(v)
    if ccpp == 0:
      Cmd = '"{0}" /c /EP /w /showIncludes {1} {2} /Tc"{3}" & exit\n'.format(BuildCmd[1], Ppd, Inc, source)
    else:
      Cmd = '"{0}" /c /EP /w /showIncludes {1} {2} /Tp"{3}" & exit\n'.format(BuildCmd[1], Ppd, Inc, source)
    OsCmd(Cmd)
    if len(OsResp) > 0:
      for l in OsResp.split('\n'):
        if (l.lower().find(Tag) > -1):
          l = FixSlash(l)
          P = l.lower().find(':/')
          if (P > -1):
            l = l[P-1:]
            for v in BuildInc:
              B = v.lower()
              D = l.lower()
              if D.find(B) == 0:
                Ret.append(l)
                break
  elif Mode in (MODE_GCC, MODE_CLANG, MODE_EMCC):
    for v in BuildDef:
      Ppd += '-D"{0}" '.format(v)
    for v in BuildInc:
      Inc += '-I"{0}" '.format(v)
    BCmd = ''
    if ccpp == 0:
      BCmd = BuildCmd[0]
    else:
      BCmd = BuildCmd[1]
    if not BCmd:
      return Ret
    Cmd = '"{0}" -c -MM {1} {2} {3}\n'.format(BCmd, Ppd, Inc, source)
    OsCmd(Cmd)
    S = 0
    if len(OsOut) > 0:
      while True:
        S = OsOut.find(' /', S)
        if S >= 0:
          E = S
          while True:
            E = OsOut.find(' ', E + 1)
            if E >= 0:
              if OsOut[E-1] != '\\':
                f = OsOut[S+1:E]
                if not f.endswith(os.path.basename(source)):
                  Ret.append(f)
                S = E
                break
            else:
              f = OsOut[S+1:].rstrip()
              if not f.endswith(os.path.basename(source)):
                Ret.append(f)
              S = E
              break
        else:
          break
  return Ret

def ListSource(data, rebuild, lstcomp, lstlink, lstobj=None):
  """Fill lstcomp (sources to compile), lstlink (object paths), optional lstobj map."""
  if lstobj is None:
    lstobj = {}
  SrcCode = {}
  ObjExt = ''
  HdrFile = ''
  if Mode == MODE_MSVC:
    ObjExt = '.obj'
    HdrFile = MSVC_HDR
  elif Mode == MODE_GCC:
    ObjExt = '.o'
    HdrFile = GCC_HDR
  elif Mode == MODE_CLANG:
    ObjExt = '.o'
    HdrFile = CLANG_HDR
  elif Mode == MODE_EMCC:
    ObjExt = '.o'
    HdrFile = EMCC_HDR
  elif Mode == MODE_ANDROID:
    ObjExt = '.o'
    HdrFile = ANDROID_HDR
  if data.get(SOURCE, {}):
    for v in data[SOURCE].get('c', []):
      Sg = glob.glob(FixSlash(MacroResolve(v.strip())))
      if len(Sg) > 0:
        for s in Sg:
          SrcCode[FixSlash(s)] = 0
      else:
        DmlMsg = Fore.YELLOW + "Nothing found for: " + v
        print (DmlMsg)
        DumpMsgLst[DML_CMg].append(DmlMsg)
    for v in data[SOURCE].get('cpp', []):
      Sg = glob.glob(FixSlash(MacroResolve(v.strip())))
      if len(Sg) > 0:
        for s in Sg:
          SrcCode[FixSlash(s)] = 1
      else:
        DmlMsg = Fore.YELLOW + "Nothing found for: " + v
        print (DmlMsg)
        DumpMsgLst[DML_CMg].append(DmlMsg)

  # Count basenames to detect object-file collisions
  stem_counts = {}
  for s in SrcCode:
    base = os.path.basename(s)
    stem = base[:base.rfind('.')] if '.' in base else base
    stem_counts[stem] = stem_counts.get(stem, 0) + 1

  HdrFile = FixSlash(os.path.join(TmpDir, HdrFile))
  JHdr = {}
  if os.path.exists(HdrFile):
    JHdr = LoadJson(HdrFile)
  BDef = ''
  for v in BuildDef:
    if len(BDef) > 0:
      BDef += ','
    BDef += v
  BFlags = BuildFlagsFingerprint(data)

  if not JHdr.get(Platform, {}):
    JHdr.update({Platform: {Configuration: {PREPROC: ''}}})
  elif not JHdr[Platform].get(Configuration, {}):
    JHdr[Platform].update({Configuration: {PREPROC: ''}})
  elif not JHdr[Platform][Configuration].get(PREPROC, {}):
    JHdr[Platform][Configuration].update({PREPROC: ''})

  if not rebuild:
    if not JHdr[Platform][Configuration].get(INCLUDE, {}):
      rebuild = True
    else:
      JDef = JHdr[Platform][Configuration][PREPROC]
      JFlg = JHdr[Platform][Configuration].get(FLAGS_FP, '')
      rebuild = (JDef != BDef) or (JFlg != BFlags)

  JInc = {}
  if not rebuild:
    JInc = JHdr[Platform][Configuration].get(INCLUDE, {})
    for s in SrcCode:
      if os.path.exists(s):
        if s not in JInc:
          JInc[s] = []
        o = ObjectFilePath(s, ObjExt, stem_counts)
        lstlink.append(o)
        lstobj[s] = o
        DoComp = False
        if os.path.exists(o):
          if (os.path.getmtime(s) > os.path.getmtime(o)):
            DoComp = True
          else:
            # Empty header list is valid (e.g. only system includes via -MM).
            # Only force recompile when a known user header is newer/missing.
            for h in JInc.get(s, []):
              if (not os.path.exists(h)) or (os.path.getmtime(h) > os.path.getmtime(o)):
                DoComp = True
                break
        else:
          DoComp = True
        if DoComp:
          if SrcCode[s] == 0:
            print ('Build: (C  ) ' + s)
          else:
            print ('Build: (C++) ' + s)
          lstcomp[s] = SrcCode[s]
          JInc[s] = ListHeader(data, s, SrcCode[s], o)
  else:
    JHdr[Platform][Configuration].update({PREPROC: BDef, FLAGS_FP: BFlags})
    for s in SrcCode:
      if os.path.exists(s):
        if SrcCode[s] == 0:
          print ('Rebuild: (C  ) ' + s)
        else:
          print ('Rebuild: (C++) ' + s)
        o = ObjectFilePath(s, ObjExt, stem_counts)
        lstlink.append(o)
        lstobj[s] = o
        lstcomp[s] = SrcCode[s]
        JInc.update({s : ListHeader(data, s, SrcCode[s], o)})

  JHdr[Platform][Configuration].update({INCLUDE: JInc, PREPROC: BDef, FLAGS_FP: BFlags})
  with open(HdrFile, 'w') as Hdr:
    json.dump(JHdr, Hdr, indent=2)

def PkgConfig(data):
  PkgCfg = {'Pre':[],'Inc':[],'Bld':[],'Lpt':[],'Lib':[],'Lnk':[]}
  if data.get(PKGCONF, []):
    Cmd = FixSlash(data[TOOL_DIR].get(PKGCONF, ''))
    if os.path.exists(Cmd):
      Ok = 1
      MList = ''
      for m in data[PKGCONF]:
        if OsCmd('"{0}" --exists {1}'.format(Cmd, m)) != 0:
          DmlMsg = Back.YELLOW + ' ' + Fore.YELLOW + Back.RESET + ' ' + PKGCONF + ' module [' + m + '] not exist! ' + Back.YELLOW + ' '
          print (DmlMsg)
          DumpMsgLst[DML_CMg].append(DmlMsg)
          Ok = 0
          break
        else:
          MList += m + ' '
      if Ok == 1:
        if OsCmd('"{0}" --cflags {1}'.format(Cmd, MList)) == 0:
          for o in OsResp.split(' '):
            if o.startswith('-D'):
              PkgCfg['Pre'].append(o[2:]) # Preprocessors
            elif o.startswith('-I'):
              PkgCfg['Inc'].append(o[2:]) # Include path
            else:
              PkgCfg['Bld'].append(o) # Build option
        if OsCmd('"{0}" --libs {1}'.format(Cmd, MList)) == 0:
          for o in OsResp.split(' '):
            if o.startswith('-L'):
              PkgCfg['Lpt'].append(o[2:]) # Library path
            elif o.startswith('-l'):
              PkgCfg['Lib'].append(o[2:]) # Libraries
            else:
              PkgCfg['Lnk'].append(o) # Link options
    else:
      DmlMsg = Back.YELLOW + ' ' + Fore.YELLOW + Back.RESET + ' No ' + PKGCONF + ' found! ' + Back.YELLOW + ' '
      print (DmlMsg)
      DumpMsgLst[DML_CMg].append(DmlMsg)
  return PkgCfg

def DefaultProject():
  PDat = {
      JVAR: {'ExampleVar': '${ProjectDir}source/platform/example'},
      PROJECT_NAME: os.path.basename(os.getcwd()),
      INTELLISENSE: {
        'cStandard': 'c11',
        'cppStandard': 'c++17'
        },
      COMMON: {
        PREPROC: ['USE_IN_ALL_PLATFORMS']
      },
      INCLUDE: ['${ProjectDir}source',
                '${ProjectDir}include'],
      SOURCE: {
        'c': [],
        'cpp': ['${ProjectDir}source/main.cpp']
      },
      RUN: {CWD:'${ProjectDir}build/run', ARGS:['-p', 'parameter']},
      OUT_DIR: '${ProjectDir}build/${Mode}-${System}/${Platform}/${Configuration}',
      INT_DIR: '${OutDir}intermediate/${ProjectName}',
      TMP_DIR: '${ProjectDir}temp/${Mode}',
      LIB_DIR: [
        '${ProjectDir}library/${Mode}-${System}/${Platform}/${Configuration}',
        '${ProjectDir}library/${Mode}-${System}/${Platform}'
      ]
    }
  return PDat

def CheckConfig(force):
  CFile = ''
  if force:
    PFile = os.path.join(ConfigDir, ProjectJson)
    TDat = []
    if not os.path.exists(PFile):
      TDat = DefaultProject()
      with open(PFile, 'w') as Cfg:
        json.dump(TDat, Cfg, indent=2)
  FAll = {
    MODE_CLANG: os.path.join(ConfigDir, CLANG_CFG),
    MODE_EMCC: os.path.join(ConfigDir, EMCC_CFG),
    MODE_GCC: os.path.join(ConfigDir, GCC_CFG),
    MODE_MSVC: os.path.join(ConfigDir, MSVC_CFG),
    MODE_ANDROID: os.path.join(ConfigDir, ANDROID_CFG)
  }
  if not Mode == MODE_ALL:
    CFile = FAll[Mode]
  else:
    CFile = ''
  for k, v in FAll.items():
    if (Mode == k) or (Mode == MODE_ALL):
      TDat = {}
      if not os.path.exists(v):
        if (k == MODE_MSVC) and (platform.system().lower() == 'windows'):
          TDat = {
            TOOL_DIR: MsvcDiscover(),
            JVAR: {'winsdk_version': '10.0', 'vc_version': '14.0'},
            INCLUDE: ['${var:WinSrcDir}'],
            INTELLISENSE: {
              'browse': {
                  'limitSymbolsToIncludedHeaders': True,
                  'databaseFilename': '${workspaceFolder}/.vscode/msvc/browse.vc.db'
                }
              },
            LIB: ['kernel32.lib','user32.lib','gdi32.lib','winspool.lib','comdlg32.lib',
                  'advapi32.lib','shell32.lib','ole32.lib','oleaut32.lib','uuid.lib',
                  'odbc32.lib','odbccp32.lib'],
            CLEAN: ['*.exe', '*.obj', '*.pdb', '*.ilk', '*.pch', '*.idb', '*.iobj', '*.ipdb'],
            OUT_FILE: '${OutDir}${ProjectName}.exe',
            COMMON: {
              PREPROC: ['_CONSOLE', '_UNICODE', 'UNICODE', '_CRT_SECURE_NO_WARNINGS'],
              COMPILE: ['/fp:precise', '/GS', '/W3', '/Zc:wchar_t', '/sdl', '/Zc:inline', '/Zc:forScope', '/WX-',
                        '/Gd', '/FC', '/EHsc', '/nologo', '/diagnostics:classic', '/errorReport:none',
                        '/Fo:\"${IntDir}\\\"', '/Fd:\"${IntDir}\\\"', '/MP4', '/Zf', '/wd4996'],
              LINK: ['/NXCOMPAT', '/NOLOGO', '/ERRORREPORT:NONE', '/SUBSYSTEM:CONSOLE',
                    '/MACHINE:${Platform}', '/OUT:"${OutFile}"']
            },
            X64:{
              DEBUG: {
                PREPROC: ['_DEBUG', 'DEBUG'],
                COMPILE: ['/RTC1', '/JMC', '/Od', '/MTd', '/Zi'],
                LINK: ['/DEBUG', '/INCREMENTAL', '/DEBUG:FASTLINK']
              },
              RELEASE: {
                PREPROC: ['NDEBUG'],
                COMPILE: ['/O2', '/Oi', '/GL', '/Gy' ,'/Ox', '/MT'],
                LINK: ['/LTCG:incremental', '/INCREMENTAL:NO']
              }
            },
            X86:{
              DEBUG: {
                PREPROC: ['WIN32', '_DEBUG', 'DEBUG'],
                COMPILE: ['/RTC1', '/JMC', '/Od', '/MTd', '/ZI'],
                LINK: ['/DEBUG', '/INCREMENTAL', '/DEBUG:FASTLINK']
              },
              RELEASE: {
                PREPROC: ['WIN32', 'NDEBUG'],
                COMPILE: ['/O2', '/Oi', '/GL', '/Gy' ,'/Ox', '/MT'],
                LINK: ['/LTCG:incremental', '/INCREMENTAL:NO']
              }
            },
            ARM64:{
              DEBUG: {
                PREPROC: ['_DEBUG', 'DEBUG'],
                COMPILE: [],
                LINK: ['/DEBUG']
              },
              RELEASE: {
                PREPROC: ['NDEBUG'],
                COMPILE: ['/Ox'],
                LINK: []
              }
            },
            ARM:{
              DEBUG: {
                PREPROC: ['_DEBUG', 'DEBUG'],
                COMPILE: [],
                LINK: ['/DEBUG']
              },
              RELEASE: {
                PREPROC: ['NDEBUG'],
                COMPILE: ['/Ox'],
                LINK: []
              }
            }
          }
        elif k == MODE_GCC:
          TDat = {
            TOOL_DIR: GCCDiscover(),
            LAUNCH: {
              'linux': {
                'MIMode': 'gdb',
                'miDebuggerPath': '/usr/bin/gdb',
                'setupCommands': [
                  {
                    'description': 'Enable pretty-printing',
                    'text': '-enable-pretty-printing'
                  }
                ]
              }
            },
            INTELLISENSE: {
              'browse': {
                  'limitSymbolsToIncludedHeaders': True,
                  'databaseFilename': '${workspaceFolder}/.vscode/gcc-linux/browse.vc.db'
                }
              },
            LIB: ['stdc++', 'pthread'],
            CLEAN: [],
            OUT_FILE: '${OutDir}${ProjectName}',
            INSTALL: {
              PREFIX: "/somedir/libs/project",
              OUTPUT: [
                {
                  'sub_dir': 'include',
                  'files': [
                    '${ProjectDir}src/header.hpp',
                  ]
                },
                {
                  'sub_dir': 'lib/${Mode}-${System}/${Platform}',
                  'files': [
                    '${OutFile}'
                  ]
                }
              ]
            },
            COMMON: {
              PREPROC: [],
              COMPILE: {
                COMMON: ['-Wall', '-Wextra', '-Wshadow', '-Wformat-security', '-Winit-self', '-fPIC'],
                GCC: ["-Wmissing-prototypes"],
                GPP: ["-std=c++17", "-Werror=return-type"]
              },
              LINK: ['-o${outfile}']
            },
            X64:{
              DEBUG: {
                PREPROC: ['DEBUG', '_DEBUG'],
                COMPILE: {
                  COMMON: ['-m64', '-O0', '-g3', '-ggdb3', '-gdwarf', '-gdwarf-4', '-fvar-tracking-assignments']
                },
                LINK: ['-m64']
              },
              RELEASE: {
                PREPROC: ['NDEBUG'],
                COMPILE: {
                  COMMON: ['-m64', '-O2']
                },
                LINK: ['-m64']
              }
            },
            X86:{
              DEBUG: {
                PREPROC: ['DEBUG', '_DEBUG'],
                COMPILE: {
                  COMMON: ['-m32', '-g', '-Og']
                },
                LINK: ['-m32']
              },
              RELEASE: {
                PREPROC: ['NDEBUG'],
                COMPILE: {
                  COMMON: ['-m32', '-O2']
                },
                LINK: ['-m32']
              }
            }
          }
        elif k == MODE_CLANG:
          TDat = {
            TOOL_DIR: ClangDiscover(),
            LAUNCH: {
              'linux': {
                'MIMode': 'gdb',
                'miDebuggerPath': '/usr/bin/gdb',
                'setupCommands': [
                  {
                    'description': 'Enable pretty-printing',
                    'text': '-enable-pretty-printing'
                  }
                ]
              }
            },
            INTELLISENSE: {
              'browse': {
                  'limitSymbolsToIncludedHeaders': True,
                  'databaseFilename': '${workspaceFolder}/.vscode/clang-linux/browse.vc.db'
                }
              },
            LIB: ['stdc++', 'pthread'],
            CLEAN: [],
            OUT_FILE: '${OutDir}${ProjectName}',
            COMMON: {
              PREPROC: [],
              COMPILE: {
                COMMON: ['-Wall', '-Wextra', '-Wshadow', '-Wformat-security', '-Winit-self', '-fPIC'],
                GCC: ["-Wmissing-prototypes"],
                GPP: ["-std=c++17", "-Werror=return-type"]
              },
              LINK: ['-o${outfile}']
            },
            X64:{
              DEBUG: {
                PREPROC: ['DEBUG', '_DEBUG'],
                COMPILE: {
                  COMMON: ['-m64', '-O0', '-g3', '-ggdb3', '-gdwarf', '-gdwarf-4']
                },
                LINK: ['-m64']
              },
              RELEASE: {
                PREPROC: ['NDEBUG'],
                COMPILE: {
                  COMMON: ['-m64', '-O2']
                },
                LINK: ['-m64']
              }
            },
            X86:{
              DEBUG: {
                PREPROC: ['DEBUG', '_DEBUG'],
                COMPILE: {
                  COMMON: ['-m32', '-g', '-Og']
                },
                LINK: ['-m32']
              },
              RELEASE: {
                PREPROC: ['NDEBUG'],
                COMPILE: {
                  COMMON: ['-m32', '-O2']
                },
                LINK: ['-m32']
              }
            }
          }
        elif k == MODE_EMCC:
          TDat = {
            TOOL_DIR: EmsdkDiscover(),
            LIB: ['stdc++', 'pthread'],
            CLEAN: ['*.js', '*.wasm', '*.data'],
            OUT_FILE: '${OutDir}${ProjectName}.html',
            SHELL_FILE: '${ProjectDir}source/shell.html',
            COMMON: {
              PREPROC: [],
              SETTINGS: {
                COMMON: [],
                ECC: [],
                EPP: []
              },
              COMPILE: {
                COMMON: ['-Os', '-Wall'],
                ECC: [],
                EPP: []
              },
              LSETTINGS: [],
              LINK: ['-o${outfile}']
            },
            WASM:{
              DEBUG: {
                PREPROC: ['DEBUG', '_DEBUG'],
                COMPILE: {
                  COMMON: ['-O0', '-g3', '-ggdb3', '-gdwarf', '-gdwarf-4']
                },
                LINK: []
              },
              RELEASE: {
                PREPROC: ['NDEBUG'],
                COMPILE: {
                  COMMON: ['-O2']
                },
                LINK: []
              }
            }
          }
      else:
        if force:
          TDat = LoadJson(v)
          if k == MODE_MSVC:
            TDat[TOOL_DIR] = MsvcDiscover()
          elif k == MODE_GCC:
            TDat[TOOL_DIR] = GCCDiscover()
          elif k == MODE_CLANG:
            TDat[TOOL_DIR] = ClangDiscover()
      if TDat:
        with open(v, 'w') as Cfg:
          json.dump(TDat, Cfg, indent=2)
  return CFile

def LoadConfig(cfile):
  TDat = {}
  if os.path.exists(cfile):
    TDat = LoadJson(cfile)
    os.chdir(ConfigDir)
    if ProcessJsonImport(TDat):
      ProcessJVar(TDat)
    else:
      TDat = {}
  return TDat

def MakeEnv(cfile, skipmkd = False):
  TDat = LoadConfig(cfile)
  if len(TDat) > 0:
    global ProjectName, OutDir, RunDir, OutFile, IntDir, TmpDir

    ProjectName = MacroResolve(TDat.get(PROJECT_NAME,''))
    if ProjectName == '':
      ProjectName = os.path.basename(os.getcwd())

    OutDir = FixSlash(MacroResolve(TDat.get(OUT_DIR,'')))
    if OutDir == '':
      OutDir = MacroResolve('${ProjectDir}build/${Platform}/${Configuration}')

    if TDat.get(RUN, {}):
      RunDir = MacroResolve(TDat[RUN].get(CWD, OutDir))
    if RunDir == '':
      RunDir = OutDir

    IntDir = FixSlash(MacroResolve(TDat.get(INT_DIR,'')))
    if IntDir == '':
      IntDir = MacroResolve('${OutDir}intermediate')

    TmpDir = FixSlash(MacroResolve(TDat.get(TMP_DIR,'')))
    if TmpDir == '':
      TmpDir = MacroResolve('${ProjectDir}temp/${Mode}')

    OutFile = FixSlash(MacroResolve(TDat.get(OUT_FILE,'')))
    if OutFile == '':
      Ext = '.out'
      if Mode == MODE_ANDROID:
        Ext = '.apk'
      else:
        if platform.system() == 'Windows':
          Ext = '.exe'
      OutFile = MacroResolve('${OutDir}${ProjectName}' + Ext)

    if not skipmkd:
      Mkd(OutDir)
      Mkd(RunDir)
      Mkd(IntDir)
      Mkd(TmpDir)
      OutFileDir = os.path.dirname(OutFile)
      Mkd(OutFileDir)

    if Mode == MODE_ANDROID and ANDROID_ENV in TDat:
      global AndroidHome, AndroidBuildTools, AndroidPlatform, AndroidNDK
      global AndroidGlue, AndroidABI, AndroidAPILevel, AndroidSDKVersion
      global AndroidResources, AndroidKeyStore, AndroidKeyAlias, AndroidKeyPassword
      global AndroidLogcatOpt, AndroidAdbPath
      AEnv = TDat.get(ANDROID_ENV)
      AndroidHome = FixSlash(MacroResolve(AEnv.get(AE_HOME,'')))
      AndroidBuildTools = FixSlash(MacroResolve(AEnv.get(AE_BUILD_TOOLS,'')))
      AndroidPlatform = FixSlash(MacroResolve(AEnv.get(AE_PLATFORM,'')))
      AndroidNDK = FixSlash(MacroResolve(AEnv.get(AE_NDK,'')))
      AndroidGlue = FixSlash(MacroResolve(AEnv.get(AE_GLUE,'')))
      AndroidABI = MacroResolve(AEnv.get(AE_ABI,''))
      AndroidAPILevel = MacroResolve(AEnv.get(AE_API_LEVEL,''))
      AndroidSDKVersion = MacroResolve(AEnv.get(AE_SDK_VERSION,''))
      AndroidResources = FixSlash(MacroResolve(AEnv.get(AE_RESOURCES,'')))
      AndroidKeyStore = FixSlash(MacroResolve(AEnv.get(AE_KEYSTOR,'')))
      AndroidKeyAlias = MacroResolve(AEnv.get(AE_KEY_ALIAS,''))
      AndroidKeyPassword = MacroResolve(AEnv.get(AE_KEY_PASSWD,''))
      AndroidLogcatOpt = MacroResolve(AEnv.get(AE_LOGCAT,''))
      AndroidAdbPath = f'{AndroidHome}/platform-tools/adb'

  return TDat

def GetToolDir(data, tool):
  if not data:
    return ''
  if TOOL_DIR not in data:
    return ''
  Value = data[TOOL_DIR].get(tool, '')
  Value = MacroResolve(Value)
  return FixSlash(Value)

def AndroidManifest(mpath: str | Path):
  AttrName = None
  PackageName = None
  ActivityName = None
  for event, elem in ET.iterparse(mpath, events=["start-ns", "start"]):
    if event == "start-ns":
      prefix, uri = elem
      if prefix == 'android':
        AttrName = f'{{{uri}}}name'
    elif event == "start":
      if elem.tag == 'manifest':
        PackageName = elem.get('package')
      elif elem.tag == 'activity':
        ActivityName = elem.get(AttrName)
  return PackageName, ActivityName

def ADB_Devices():
  Devices = []
  Retry = 2
  while Retry > 0:
    OsCmd(f'{AndroidAdbPath} devices')
    for L in OsOut.splitlines():
      Pos = L.find('\tdevice')
      if Pos > -1:
        Devices.append(L[:Pos])
    if not Devices:
      time.sleep(3)
    Retry -= 1
  if not Devices:
    print(Fore.RED + 'No Androind devices available.' + Fore.RESET)
  return Devices

def ADB_Install(apkpath):
  if ADB_Devices():
    FApkName = Path(apkpath).name
    print (Fore.YELLOW + f'Installing Android APK [{FApkName}]...')
    Ok = OsCmd(f'{AndroidAdbPath} install -r -t "{apkpath}"')
    print(OsResp.strip())
    if Ok == 0:
      print (Fore.GREEN + f'Installation succeded.')
    else:
      print (Fore.RED + f'Installation failed.')
    return Ok
  else:
    return 1

def _check_python_version():
  Ret = False
  major_ver = sys.version_info[0]
  if major_ver < 3:
    print ('The python version is %d.%d. But python 3.x is required.\n' % (major_ver, sys.version_info[1]))
  else:
    Ret = True
  return Ret

def _check_modules():
  # Colorama is optional; stubs are used when unavailable.
  if not clrma:
    print("Note: colorama not installed; colored output disabled.")
  return True

def choicesDescriptions():
  R = Fore.RESET
  M = Fore.MAGENTA
  Y = Fore.YELLOW
  G = Fore.GREEN
  C = Fore.CYAN
  CppMagic = os.path.basename(sys.argv[0])

  Desc = M + "Commands:\n"
  Desc += Y + '  build' + R + ' ...: Generate C++ binaries.\n'
  Desc += Y + '  rebuild' + R + ' .: Generate C++ binaries compiling entire project.\n'
  Desc += Y + '  clean' + R + ' ...: Erase C++ binaries.\n'
  Desc += Y + '  discover' + R + ' : Try to locate C++ compilers available.\n'
  Desc += Y + '  prepare' + R + ' .: Prepare environments.\n'
  Desc += Y + '  install' + R + ' .: Install files to a specific location.\n'
  Desc += Y + '  host' + R + ' ....: Host a webserver.\n'

  Desc += M + "\nOptions:\n"
  Desc += R + '  -m MODE ........: ' + G + 'Set compiler to use. (clang, emcc, gcc, msvc or android)\n'
  Desc += R + '  -p PLATFORM ....: ' + G + 'Set platform to use. (arm, arm64, wasm, x64, x86 or android)\n'
  Desc += R + '  -c CONFIG ......: ' + G + 'Set configuration. (debug or release)\n'
  Desc += R + '  -e ENVIRONMENT .: ' + G + 'Set environment to prepare. (simple or vscode)\n'
  Desc += G + '                    simple' + R + '   - Prepare a simple C++ project structure.\n'
  Desc += G + '                    vscode' + R + '   - Prepare Json files for Visual Studio Code.\n'
  Desc += R + '  -r Run .........: ' + G + 'Execute binary product of build on the end.\n'
  Desc += G + '                      (uses project.json "run" cwd/args)\n'
  Desc += R + '  -d Directory ...: ' + G + 'Project directory to work within.\n'
  Desc += R + '  -j JsonFile ....: ' + G + 'Project Json configuration file.\n'
  Desc += R + '  -J N / --jobs N : ' + G + 'Parallel compile jobs (default: half of the available CPUs; 1=serial).\n'
  Desc += R + '  -u Directory ...: ' + G + 'Directory to copy the output file.\n'
  Desc += R + '  -o Directory ...: ' + G + 'Directory to host in http server.\n'
  Desc += R + '  -t Port ........: ' + G + 'Port to host in http server.\n'
  Desc += R + '  -s File ........: ' + G + 'Start page file in host.\n'

  Desc += M + "\nExamples:\n"
  Desc += R + '  ' + CppMagic + Y + ' prepare\n'
  Desc += C + '    *' + R + 'Try to discover all available compilers;\n'
  Desc += C + '    *' + R + 'Generate a basic C++ structure project;\n'
  Desc += C + '    *' + R + 'Generate Visual Studio Code Json files in .vscode directory.\n'

  Desc += R + '  ' + CppMagic + Y + ' prepare ' + R + '-e' + G + ' vscode\n'
  Desc += C + '    *' + R + 'Create or update Json files for Visual Studio Code.\n'

  Desc += R + '  ' + CppMagic + Y + ' build ' + R + '-m' + G + ' gcc ' + R + '-p' + G + ' x64 ' + R + '-c' + G + ' debug\n'
  Desc += C + '    *' + R + 'Build project using GCC for X64 in Debug.\n'

  return Desc

# =================================================================================================
# // ===== MAIN =====
if __name__ == '__main__':

  if not _check_python_version():
    exit(1)
  if not _check_modules():
    exit(1)

  print (Fore.YELLOW + '\nCppMagic - v' + VERSION + Fore.RESET + ' by Deoclecio Freire 2019-2026')

  parser = argparse.ArgumentParser(formatter_class=argparse.RawTextHelpFormatter,
                                   epilog=choicesDescriptions())
  parser.add_argument('command', action='store', type= lambda s: s.lower(),
                      choices=[CMD_BUILD, CMD_REBUILD, CMD_CLEAN, CMD_PREPARE, CMD_DISCOVER, CMD_INSTALL, CMD_HOST],
                      help='See commands below.')
  parser.add_argument('-m', '--mode', type= lambda s: s.lower(),
                      choices=[MODE_ALL, MODE_MSVC, MODE_GCC, MODE_CLANG, MODE_EMCC, MODE_ANDROID],
                      help='Compiler to use.')
  parser.add_argument('-p', '--platform', type= lambda s: s.lower(),
                      choices=[ARM, ARM64, X64, X86, WASM, ANDROID],
                      help='Building platform.')
  parser.add_argument('-c', '--config', type= lambda s: s.lower(),
                      choices=[DEBUG, RELEASE],
                      help='Building configuration.')
  parser.add_argument('-e', '--environment', type= lambda s: s.lower(),
                      choices=[ENV_SIMPLE, ENV_VSCODE],
                      help='Environmento to prepare.')
  parser.add_argument('-r', '--run', action='store_true', default=False,
                      help='Execute binary after build.')
  parser.add_argument('-d', '--directory', dest='prjdir',
                      help='Project directory to process.')
  parser.add_argument('-j', '--project', dest='prjjson',
                      help='Project configuration file (.json).')
  parser.add_argument('-J', '--jobs', dest='jobs', type=int, default=None,
                      help='Parallel compile jobs (default: CPU count). Use 1 for serial.')
  parser.add_argument('-u', '--publish', dest='pubdir',
                      help='Directory to copy the out file.')

  parser.add_argument('-o', '--hostdir', dest='hostdir',
                      help='Directory to host in http server.')
  parser.add_argument('-t', '--port', dest='hostport',
                      help='Port to host in http server.')
  parser.add_argument('-s', '--startpage', dest='startpage',
                      help='Start page file in host.')

  args = parser.parse_args()

  DumpMsgLst[DML_Err] = []
  DumpMsgLst[DML_CMg] = []

  if args.jobs is not None:
    Jobs = max(1, int(args.jobs))
  else:
    Jobs = max(1, ((os.cpu_count() // 2) or 1))

  ShowCustom = False
  ProjectDir = args.prjdir
  if ProjectDir:
    ProjectDir = FixSlash(ProjectDir)
    if not os.path.isdir(ProjectDir):
      print(Fore.RED + 'Directory not found! (-d option)')
      print(Fore.RESET + '[' + ProjectDir + ']')
      exit(1)
    else:
      ShowCustom = True
      os.chdir(ProjectDir)
  else:
    ProjectDir = FixSlash(os.getcwd())

  ConfigDir = Mkd(os.path.join(ProjectDir, DEF_CONFIG_DIR))

  ProjectJson = args.prjjson
  if not ProjectJson:
    ProjectJson = DEF_CONFIG_PRJ
  else:
    ShowCustom = True
  ProjectJson = os.path.splitext(ProjectJson)[0] + '.json'

  PubDir = args.pubdir
  if PubDir:
    PubDir = FixSlash(PubDir)
    if not os.path.isdir(PubDir):
      print(Fore.RED + 'Directory not found! (-u option)')
      print(Fore.RESET + '[' + PubDir + ']')
      exit(1)

  if ShowCustom:
    print (Fore.RESET + '  Project:[{0}] in {1}'.format(ProjectJson, ProjectDir))

  Command = args.command
  Command = Command.lower()
  Mode = args.mode
  if Mode:
    Mode = Mode.lower()
  Platform = args.platform
  if Platform:
    Platform = Platform.lower()
  Configuration = args.config
  if Configuration:
    Configuration = Configuration.lower()
  Host = platform.machine().lower()
  if Host == 'amd64':
    Host = X64

  if Mode == MODE_EMCC:
    Platform = WASM
  if Platform == WASM:
    Mode = MODE_EMCC

  if Mode == MODE_ANDROID:
    Platform = ANDROID
  if Platform == ANDROID:
    Mode = MODE_ANDROID

  cfg = GCC_CFG.split('.')
  GCC_CFG = cfg[0] + "-" + platform.system().lower() + "." + cfg[1]
  cfg = CLANG_CFG.split('.')
  CLANG_CFG = cfg[0] + "-" + platform.system().lower() + "." + cfg[1]
  cfg = EMCC_CFG.split('.')
  EMCC_CFG = cfg[0] + "-" + WASM + "." + cfg[1]

  Ret = 1 # Error
  tmrProcess = timer()
  if Command == CMD_DISCOVER: # --== DISCOVER ==--
    print (Fore.GREEN + 'Discovering...')
    if not Mode:
      Mode = MODE_ALL
      print(Fore.YELLOW + '(all modes)')
    CheckConfig(True)
    print (Fore.GREEN + 'Done.')
    Ret = 0

  elif Command == CMD_PREPARE: # --== PREPARE ==--
    print (Fore.GREEN + 'Preparing...')
    if not Mode:
      Mode = MODE_ALL
      print(Fore.YELLOW + '(all modes)')
    if not Platform:
      if '64' in Host:
        Platform = X64
      elif '86' in Host:
        Platform = X86
      else:
        Platform = ARM

    if not Configuration:
      Configuration = DEBUG
    MAll = {}
    if (Mode == MODE_ALL) or ((Mode == MODE_MSVC) and (platform.system().lower() == 'windows')):
      MAll.update({MODE_MSVC: FixSlash(os.path.join(ConfigDir, MSVC_CFG))})
    if (Mode == MODE_ALL) or (Mode == MODE_GCC):
      MAll.update({MODE_GCC: FixSlash(os.path.join(ConfigDir, GCC_CFG))})
    if (Mode == MODE_ALL) or (Mode == MODE_CLANG):
      MAll.update({MODE_CLANG: FixSlash(os.path.join(ConfigDir, CLANG_CFG))})
    if (Mode == MODE_ALL) or (Mode == MODE_EMCC):
      MAll.update({MODE_EMCC: FixSlash(os.path.join(ConfigDir, EMCC_CFG))})
    if (Mode == MODE_ALL) or (Mode == MODE_ANDROID):
      MAll.update({MODE_ANDROID: FixSlash(os.path.join(ConfigDir, ANDROID_CFG))})

    CppMagic = os.path.basename(sys.argv[0])
    Env = args.environment
    DefEnv = False
    if not Env:
      DefEnv = True
      CheckConfig(True)

    if Env == ENV_SIMPLE or DefEnv:
      print (Fore.MAGENTA + 'Simple Project Structure ...')
      if not DefEnv:
        CheckConfig(True)
      PData = DefaultProject()
      SDir = ''
      Tmp = ''

      for k, v in MAll.items():
        Mode = k
        if PData.get(INCLUDE, {}):
          for v in PData[INCLUDE]:
            Mkd(FixSlash(MacroResolve(v)))
        if PData.get(LIB_DIR, {}):
          for v in PData[LIB_DIR]:
            Mkd(FixSlash(MacroResolve(v)))

      SDir = Mkd(os.path.join(ProjectDir, 'source'))
      SDir = os.path.join(SDir, 'main.cpp')
      if not os.path.exists(SDir):
        with open(SDir, 'w') as Cpp:
          Cpp.write(MainCPP)
      SDir = os.path.join(ProjectDir, '.gitignore')
      if not os.path.exists(SDir):
        with open(SDir, 'w') as Cpp:
          Cpp.write(GitIgnore)

    if Env == ENV_VSCODE or DefEnv:
      print (Fore.MAGENTA + 'Visual Studio Code ...')
      VscDir = Mkd(os.path.join(ProjectDir, '.vscode'))

      # C CPP PROPERTIES
      FProp = FixSlash(os.path.join(VscDir, 'c_cpp_properties.json'))
      CProp = {}
      if os.path.exists(FProp):
        CProp = LoadJson(FProp)
      else:
        CProp = {"configurations": [], 'version': 4}
      MLst = MAll
      if not Mode == MODE_ALL:
        MLst = {Mode: MAll[Mode]}
      for k, v in MLst.items():
        if k != MODE_ANDROID and os.path.exists(v):
          PrjJsonLoaded = False
          MDat = LoadConfig(v)

          # if platform.system().lower() == 'linux':
          PkgCfg = PkgConfig(MDat)

          if MDat.get(TOOL_DIR, {}):
            Inte = MDat.get(INTELLISENSE, {})
            IPath = []
            if MDat.get(INCLUDE, {}):
              for i in MDat[INCLUDE]:
                P = FixSlash(MacroResolve(i))
                IPath.append(P)
            if PkgCfg['Inc']:
              for v in PkgCfg['Inc']:
                IPath.append(v)
            if not Inte.get('includePath', {}):
              Inte['includePath'] = IPath
            else:
              Inte['includePath'].extend(IPath)
            PProc = []
            if MDat.get(COMMON, {}):
              if MDat[COMMON].get(PREPROC, {}):
                PProc = MDat[COMMON][PREPROC]
            if PkgCfg['Pre']:
              for v in PkgCfg['Pre']:
                PProc.append(v)
            IMode = k
            IName = 'C++ {0} {1}'.format(k.upper(), platform.system().upper())
            CPath = MDat.get(TOOL_DIR)[IMode]
            if MDat.get(X64, {}):
              IMode += '-' + X64
              IName += ' ' + X64
              if MDat[X64].get(DEBUG, {}):
                if MDat[X64][DEBUG].get(PREPROC, {}):
                  PProc.extend(MDat[X64][DEBUG][PREPROC])
              elif MDat[X64].get(RELEASE, {}):
                if MDat[X64][RELEASE].get(PREPROC, {}):
                  PProc.extend(MDat[X64][RELEASE][PREPROC])
            elif MDat.get(X86, {}):
              IMode += '-' + X86
              IName += ' ' + X86
              if MDat[X86].get(DEBUG, {}):
                if MDat[X86][DEBUG].get(PREPROC, {}):
                  PProc.extend(MDat[X86][DEBUG][PREPROC])
              elif MDat[X86].get(RELEASE, {}):
                if MDat[X86][RELEASE].get(PREPROC, {}):
                  PProc.extend(MDat[X86][RELEASE][PREPROC])
            elif MDat.get(WASM, {}):
              IMode += '-' + WASM
              IName += ' ' + WASM
              if MDat[WASM].get(DEBUG, {}):
                if MDat[WASM][DEBUG].get(PREPROC, {}):
                  PProc.extend(MDat[WASM][DEBUG][PREPROC])
              elif MDat[WASM].get(RELEASE, {}):
                if MDat[WASM][RELEASE].get(PREPROC, {}):
                  PProc.extend(MDat[WASM][RELEASE][PREPROC])
            else:
              IMode += '-' + X64
              IName += ' ' + X64
            if not Inte.get('name', {}):
              Inte['name'] = IName.upper()
            if not Inte.get('intelliSenseMode', {}):
              Inte['intelliSenseMode'] = IMode.lower()
            if not Inte.get('compilerPath', {}):
              Inte['compilerPath'] = CPath
            if not Inte.get('defines', {}):
              Inte['defines'] = PProc
            else:
              Inte['defines'].extend(PProc)

            if not Inte.get('compileCommands', {}):
              Inte['compileCommands'] = '${workspaceFolder}/compile_commands.json'

            if not Inte.get('cStandard', {}):
              Inte['cStandard'] = 'c11'
            if not Inte.get('cppStandard', {}):
              Inte['cppStandard'] = 'c++11'

            if CProp['configurations']:
              RemoveDict(CProp['configurations'], 'name', Inte['name'])
            CProp['configurations'].append(Inte)

      if os.path.exists(FProp) and ConfigBak:
        Bak = FProp + '.bak'
        if os.path.exists(Bak):
          os.remove(Bak)
        os.rename(FProp, Bak)
      with open(FProp, 'w') as Pro:
        json.dump(CProp, Pro, indent=2)

      # TASKS
      FTask = os.path.join(VscDir, 'tasks.json')
      VsTask = {}
      if os.path.exists(FTask):
        VsTask = LoadJson(FTask)
      else:
        VsTask = {'version': '2.0.0', 'tasks': []}
      def AddTsk(label, args, prob = [], group = False, deps = []):
        RemoveDict(VsTask['tasks'], 'label', label)
        if deps:
          T = {'label': label,
              'presentation': {'echo': True, 'reveal': 'always', 'focus': True, 'panel': 'shared'},
              'problemMatcher': prob, 'dependsOn': deps, 'dependsOrder': 'sequence'}
        else:
          T = {'type': 'shell', 'command': 'cppmagic.py', 'label': label,
              'presentation': {'echo': True, 'reveal': 'always', 'focus': True, 'panel': 'shared'},
              'problemMatcher': prob, 'args': args}
        if group:
          T['group'] = {'kind': 'build', 'isDefault': True}
        VsTask['tasks'].append(T)
      AddTsk('CppMagic - Discovery', [CMD_DISCOVER])
      AddTsk('CppMagic - Prepare Project', [CMD_PREPARE])

      PrepMode = ''
      if (Mode == MODE_ALL):
        if (platform.system().lower() == 'windows'):
          PrepMode = MODE_MSVC
        else:
          PrepMode = MODE_GCC
      else:
        PrepMode = Mode
      if len(PrepMode) > 0:
        AddTsk('CppMagic - Prepare Visual Studio Code', [CMD_PREPARE, '-e', ENV_VSCODE, '-m', PrepMode])
      else:
        AddTsk('CppMagic - Prepare Visual Studio Code', [CMD_PREPARE, '-e', ENV_VSCODE])

      for m, d in MAll.items():
        PrjJsonLoaded = False
        # MDat = LoadConfig(d)
        Mode = m
        MDat = MakeEnv(d, True)

        if m == MODE_ANDROID:
          for c in [DEBUG, RELEASE]:
            BuildAndr = f'Build Android {c}'
            InstaAndr = f'Install Android {c}'
            AddTsk(BuildAndr, [CMD_BUILD, '-m', m, '-c', c])
            AddTsk(f'Rebuild Android {c}', [CMD_REBUILD, '-m', m, '-c', c])
            AddTsk(f'Clean Android {c}', [CMD_CLEAN, '-m', m, '-c', c])
            AddTsk(InstaAndr, [CMD_INSTALL, '-m', m, '-c', c])
            RunAndr = f'Run Android {c}'
            RemoveDict(VsTask['tasks'], 'label', RunAndr)
            T = {'type': 'shell', 'command': 'bash', 'label': RunAndr,
                'group': {'kind': 'build', 'isDefault': True},
                'presentation': {'echo': True, 'reveal': 'always', 'focus': True, 'panel': 'shared'},
                'problemMatcher': [], 'args': [f"{TmpDir}/android_watcher.sh"],
                'dependsOn': [BuildAndr, InstaAndr], 'dependsOrder': 'sequence'}
            VsTask['tasks'].append(T)

        elif MDat.get(TOOL_DIR, {}):
          Prob = ''
          if m == MODE_MSVC:
            Prob = '$msCompile'
          elif m == MODE_GCC:
            Prob = '$gcc'
          elif m == MODE_CLANG:
            Prob = ''
          for p in VscGen:
            if MDat.get(p, {}):
              for c in [DEBUG, RELEASE]:
                Desc = ' ' + m + ' ' + p + ' ' + c
                AddTsk('Build' + Desc, [CMD_BUILD, '-m', m, '-p', p, '-c', c], Prob, True)
                AddTsk('Rebuild' + Desc, [CMD_REBUILD, '-m', m, '-p', p, '-c', c], Prob)
                AddTsk('Clean' + Desc, [CMD_CLEAN, '-m', m, '-p', p, '-c', c])
                AddTsk('Install' + Desc, [CMD_INSTALL, '-m', m, '-p', p, '-c', c])
      if os.path.exists(FTask) and ConfigBak:
        Bak = FTask + '.bak'
        if os.path.exists(Bak):
          os.remove(Bak)
        os.rename(FTask, Bak)
      with open(FTask, 'w') as Task:
        json.dump(VsTask, Task, indent=2)

      # LAUNCH
      FLaunch = os.path.join(VscDir, 'launch.json')
      VsLaunch = {}
      if os.path.exists(FLaunch):
        VsLaunch = LoadJson(FLaunch)
      else:
        VsLaunch = {'version': '0.2.0', 'configurations': []}
      for m, d in MAll.items():
        if os.path.exists(d):
          for p in VscGen:
            Mode = m
            Platform = p
            if Mode == MODE_EMCC:
              Platform = WASM
            if Platform == WASM:
              Mode = MODE_EMCC
            for c in [DEBUG, RELEASE]:
              Configuration = c
              PrjJsonLoaded = False
              MDat = MakeEnv(d, True)
              if MDat.get(TOOL_DIR, {}):
                if MDat.get(p, {}):
                  PreDsc = ' {0} {1} {2}'.format(m, p, c)
                  if m == MODE_MSVC:
                    Desc = PreDsc
                  else:
                    Desc = ' {0} ({1}) {2} {3}'.format(m, platform.system().lower(), p, c)
                  Cwd = OutDir
                  Args = []
                  if MDat.get(RUN, {}):
                    Cwd = MacroResolve(MDat[RUN].get(CWD, OutDir))
                    TArgs = MDat[RUN].get(ARGS, [])
                    if len(TArgs) > 0:
                      for a in TArgs:
                        Args.append(MacroResolve(a))
                  NewL = MDat.get(LAUNCH, {})
                  if m == MODE_EMCC:
                    LName = 'Host' + Desc
                  else:
                    LName = 'Run' + Desc
                  NewL['name'] = LName
                  NewL['request'] = 'launch'

                  if Mode == MODE_EMCC:
                    NewL['program'] = which('cppmagic.py')
                    WsCwd = os.path.dirname(OutFile)
                    NewL['cwd'] = WsCwd
                    WsArgs = ['host', '-o', WsCwd, '-t', '8080', '-s']
                    WsArgs.append(os.path.basename(OutFile))
                    NewL['args'] = WsArgs
                  else:
                    NewL['program'] = OutFile
                    NewL['cwd'] = Cwd
                    NewL['args'] = Args

                  NewL['preLaunchTask'] = 'Build' + PreDsc
                  if not NewL.get('type'):
                    if Mode == MODE_MSVC:
                      NewL['type'] = 'cppvsdbg'
                      NewL.update({'symbolSearchPath': OutDir})
                    elif Mode == MODE_EMCC:
                      NewL['type'] = 'python'
                    else:
                      NewL['type'] = 'cppdbg'
                  if not NewL.get('externalConsole'):
                    NewL['externalConsole'] = False
                  RemoveDict(VsLaunch['configurations'], 'name', LName)
                  VsLaunch['configurations'].append(NewL)

      PDebugName = 'Python CppMagic Debug'
      PDebug = { 'name': PDebugName, 'type': 'python',
        'request': 'launch', 'program': sys.argv[0], #os.path.basename(sys.argv[0]),
        'console': 'integratedTerminal',
        'args': ['prepare', '-e', 'vscode'
        ]}
      RemoveDict(VsLaunch['configurations'], 'name', PDebugName)
      VsLaunch['configurations'].append(PDebug)

      if os.path.exists(FLaunch) and ConfigBak:
        Bak = FLaunch + '.bak'
        if os.path.exists(Bak):
          os.remove(Bak)
        os.rename(FLaunch, Bak)
      with open(FLaunch, 'w') as Launch:
        json.dump(VsLaunch, Launch, indent=2)

    print (Fore.GREEN + 'Done.')
    Ret = 0

  elif Command == CMD_BUILD or Command == CMD_REBUILD or Command == CMD_CLEAN: # --== BUILD ==--
    if not Mode:
      print(Fore.YELLOW + 'Inform a compiler! (-m option)')
      exit(1)
    if Mode == MODE_EMCC:
      Platform = WASM
    if not Platform:
      print(Fore.YELLOW + 'Inform a platform! (-p option)')
      exit(1)
    if Platform == WASM:
      Mode = MODE_EMCC
    if not Configuration:
      print(Fore.YELLOW + 'Inform a configuration! (-c option)')
      exit(1)

    CData = MakeEnv(CheckConfig(False))
    if not ValidateConfig(CData):
      exit(1)

    with open(FixSlash(os.path.join(TmpDir, 'config.json')), 'w') as JAll:
      json.dump(CData, JAll)

    if Command != CMD_CLEAN:
      print(Fore.CYAN + 'Jobs: {0}'.format(Jobs))

    Rebuild = (Command == CMD_REBUILD)
    Fcompile = ""
    Fcompile2 = ""
    FLink = ""
    if Mode == MODE_MSVC:
        Fcompile = MSVC_CPL
        FLink = MSVC_LNK
    elif Mode == MODE_GCC:
        Fcompile = GCC_GCC
        Fcompile2 = GCC_GPP
        FLink = GCC_LNK
    elif Mode == MODE_CLANG:
        Fcompile = CLANG_LCC
        Fcompile2 = CLANG_LPP
        FLink = CLANG_LNK
    elif Mode == MODE_EMCC:
        Fcompile = EMCC_LCC
        Fcompile2 = EMCC_LPP
        FLink = EMCC_LNK
    elif Mode == MODE_ANDROID:
        Fcompile = ANDROID_LCC
        Fcompile2 = ANDROID_LPP
        FLink = ANDROID_LNK
    Fcompile = FixSlash(os.path.join(TmpDir, Fcompile))
    Fcompile2 = FixSlash(os.path.join(TmpDir, Fcompile2))
    FLink = FixSlash(os.path.join(TmpDir, FLink))
    if os.path.isfile(Fcompile):
      os.remove(Fcompile)
    if os.path.isfile(Fcompile2):
      os.remove(Fcompile2)
    if os.path.isfile(FLink):
      os.remove(FLink)
    if CData.get(COMMON, {}):
      for v in CData[COMMON].get(PREPROC, {}):
        BuildDef.append(MacroResolve(v.strip()))
    if CData.get(Platform, {}) and CData[Platform].get(Configuration, {}):
      for v in CData[Platform][Configuration].get(PREPROC, {}):
        BuildDef.append(MacroResolve(v.strip()))
    if CData.get(INCLUDE, {}):
      for v in CData[INCLUDE]:
        BuildInc.append(FixSlash(MacroResolve(v.strip())))

    #                       === CLEAN ===
    if Command == CMD_CLEAN:
      print (Fore.CYAN + '[' + Mode + ' ' + Command + ' ' + Platform + ' ' + Configuration + ']')
      print (Fore.MAGENTA + 'Cleaning...')
      tmrCounter = timer()
      CleanList = CData.get(CLEAN, [])
      for i, cl in enumerate(CleanList):
        CleanList[i] = FixSlash(MacroResolve(cl))
      CleanList.insert(0, f'{OutFile}')
      CleanList.insert(0, f'{IntDir}')
      Count = 0

      def RemoveItem(itempath: str | Path, cnt: int) -> None:
        IPath = Path(itempath)
        if IPath.is_file():
          os.remove(IPath)
          cnt += 1
        elif IPath.is_symlink():
          IPath.unlink()
          cnt += 1
        elif IPath.is_dir():
          for It in IPath.iterdir():
            cnt = RemoveItem(It, cnt)
          os.rmdir(IPath)
        return cnt

      for cl in CleanList:
        Count = RemoveItem(cl, Count)

      print (Fore.YELLOW + '{0} files deleted.'.format(Count))
      print ('(Elapsed {:.1f}s)'.format(timer() - tmrCounter))
      Ret = 0
    else:
      #                    === MSVC ===
      if Mode == MODE_MSVC:
        print (Fore.GREEN + '-= Microsoft Visual C++ =-')
        #https://docs.microsoft.com/en-us/cpp/build/reference/compiler-options-listed-by-category?view=vs-2019
        print (Fore.CYAN + '[' + Command + ' ' + Platform + ' ' + Configuration + ']')
        if platform.system() == 'Windows':
          if len(CData[TOOL_DIR]) > 0:
            BTool = Host + '_' + Platform
            BuildCmd = [''] * 4
            BuildCmd[0] = FixSlash(CData[TOOL_DIR].get(BTool + '-bat', ''), False)
            BuildCmd[1] = FixSlash(CData[TOOL_DIR].get(BTool + '-exe', ''), False)
            BuildCmd[2] = FixSlash(os.path.join(os.path.dirname(BuildCmd[1]), 'link.exe'), False)
            BuildCmd[3] = FixSlash(os.path.join(os.path.dirname(BuildCmd[1]), 'lib.exe'), False)
            if os.path.exists(BuildCmd[0]) and os.path.exists(BuildCmd[1]) and os.path.exists(BuildCmd[2]):
              print (Fore.MAGENTA + 'CppMagic is preparing the arguments...')
              tmrCounter = timer()

              SDK_Ver = MacroResolve('${var:winsdk_version}')
              VC_Ver = MacroResolve('${var:vc_version}')
              PrepCmd = '"' + BuildCmd[0] + '"'
              if SDK_Ver.find('{') >= 0:
                SDK_Ver = ''
              else:
                PrepCmd += ' ' + SDK_Ver
              if VC_Ver.find('{') >= 0:
                VC_Ver = ''
              else:
                PrepCmd += ' -vcvars_ver=' + VC_Ver
              PrepCmd += ' & set\n'
              if OsCmd(PrepCmd) == 0:
                for l in OsResp.split('\n'):
                  if 'not found' in l.lower():
                    print (Fore.YELLOW + l)
                  if '=' in l:
                    v = l.split('=')
                    if v[0].find(' ') < 0:
                      if v[0] in os.environ:
                        if v[1] != os.environ[v[0]]:
                          os.environ[v[0]] = v[1]
                      else:
                        os.environ[v[0]] = v[1]

              #Incremental build
              SrcCompile = {}
              ObjLink = []
              os.chdir(IntDir)
              ListSource(CData, Rebuild, SrcCompile, ObjLink)
              os.chdir(TmpDir)
              RSlash = False

              StaticLib = False
              if CData.get(COMMON, {}) and (GENLIB in CData[COMMON]):
                StaticLib = True
              if CData.get(Platform, {}) and CData[Platform].get(Configuration, {}) and (GENLIB in CData[Platform][Configuration]):
                StaticLib = True
              if StaticLib:
                if (not OutFile.lower().endswith('.lib')):
                  OutFile += '.lib'
              else:
                if (not OutFile.lower().endswith('.exe')):
                  OutFile += '.exe'

              if SrcCompile:
                with open(Fcompile, 'w') as MsPar:
                  MsPar.write('/c ') # Only compile
                  # Compile parameters
                  if CData.get(COMMON, {}):
                    for v in CData[COMMON].get(COMPILE, {}):
                      MsPar.write('{0} '.format(MacroResolve(v.strip())))
                  if CData.get(Platform, {}) and CData[Platform].get(Configuration, {}):
                    for v in CData[Platform][Configuration].get(COMPILE, {}):
                      MsPar.write('{0} '.format(MacroResolve(v.strip())))
                  # Preprocessor Definitions
                  for v in BuildDef:
                    MsPar.write('/D"{0}" '.format(v.strip()))
                  # Includes
                  for v in BuildInc:
                    MsPar.write('/I"{0}" '.format(v.strip()))
                  # Source Files
                  for s in SrcCompile:
                    if SrcCompile[s] == 0:
                      MsPar.write('/Tc"{0}" '.format(s))
                    else:
                      MsPar.write('/Tp"{0}" '.format(s))
              if SrcCompile or (not os.path.exists(OutFile)):
                with open(FLink, 'w') as MsPar:
                  # Link parameters
                  if CData.get(COMMON, {}):
                    for v in CData[COMMON].get(LINK, {}):
                      MsPar.write('{0} '.format(MacroResolve(v.strip())))
                  if CData.get(Platform, {}) and CData[Platform].get(Configuration, {}):
                    for v in CData[Platform][Configuration].get(LINK, {}):
                      MsPar.write('{0} '.format(MacroResolve(v.strip())))
                  # Library Path
                  if CData.get(LIB_DIR, {}):
                    for v in CData[LIB_DIR]:
                      MsPar.write('/LIBPATH:"{0}" '.format(FixSlash(MacroResolve(v.strip()))))
                  CustomMods = False
                  if StaticLib:
                    # TODO: Possivelmente ajustar para alteracao feita no GCC, onde ficou possivel "linkar" .obj(.o) junto com .lib(.a)
                    if CData.get(COMMON, {}) and (GENLIB in CData[COMMON]):
                      CustomMods = True
                      for v in CData[COMMON].get(GENLIB, {}):
                        if (not v.lower().endswith(".obj")):
                          v += ".obj"
                        v = os.path.join(IntDir, v)
                        MsPar.write('"{0}" '.format(MacroResolve(v.strip())))
                    if CData.get(Platform, {}) and CData[Platform].get(Configuration, {}) and (GENLIB in CData[Platform][Configuration]):
                      CustomMods = True
                      for v in CData[Platform][Configuration].get(GENLIB, {}):
                        if (not v.lower().endswith(".obj")):
                          v += ".obj"
                        v = os.path.join(IntDir, v)
                        MsPar.write('"{0}" '.format(MacroResolve(v.strip())))
                  else:
                    # Library Files
                    if CData.get(LIB, {}):
                      for v in CData[LIB]:
                        MsPar.write('"{0}" '.format(MacroResolve(v.strip())))
                  # Object Files
                  if not CustomMods:
                    for o in ObjLink:
                      MsPar.write('"{0}" '.format(o))

              if os.path.exists(Fcompile) or os.path.exists(FLink):
                print ('(Elapsed {:.1f}s)'.format(timer() - tmrCounter))
                print (Fore.MAGENTA + 'Building...')
                tmrCounter = timer()
                Ok = 0
                if os.path.exists(Fcompile):
                  print (Fore.YELLOW + 'MSVC is compiling sources...')
                  Ok = OsCmd('"' + BuildCmd[1] + '" @' + Fcompile + ' & exit\n')
                  OsList(True)
                if Ok == 0:
                  LinkType = 2
                  if StaticLib:
                    LinkType = 3
                    print (Fore.YELLOW + 'MSVC is linking the library...')
                  else:
                    print (Fore.YELLOW + 'MSVC is linking the executable...')
                  Ok = OsCmd('"' + BuildCmd[LinkType] + '" @' + FLink + ' & exit\n')
                  OsList(True)
                if Ok > 0:
                  DumpMessages()
                  print (Back.RED + ' ' + Fore.RED + Back.RESET + ' Build error! ' + Fore.RESET + '(Elapsed {:.1f}s)'.format(timer() - tmrCounter))
                else:
                  print (Back.GREEN + ' ' + Fore.GREEN + Back.RESET + ' Build Ok. ' + Fore.RESET + '(Elapsed {:.1f}s)'.format(timer() - tmrCounter))
                  Ret = 0
              else:
                print (Back.YELLOW + ' ' + Fore.YELLOW + Back.RESET + ' Nothing to build. ' + Fore.RESET + '(Elapsed {:.1f}s)'.format(timer() - tmrCounter))
                Ret = 0
              if args.run and (Ret == 0) and os.path.exists(OutFile):
                RunOutput(CData, OutFile)
            else:
              print (Fore.WHITE + Back.RED + 'Missing building tools!')
          else:
            print (Fore.WHITE + Back.RED + 'No MSVC compiler found!')
        else:
          print (Fore.BLACK + Back.RED + 'This is not a Windows system!')

      #                     === GCC ===
      elif Mode == MODE_GCC:
        print (Fore.GREEN + '-= GNU Compiler Collection =-')
        #https://gcc.gnu.org/onlinedocs/gcc/Option-Summary.html
        print (Fore.CYAN + '[' + Command + ' ' + Platform + ' ' + Configuration + ']')
        if len(CData[TOOL_DIR]) > 0:
          BuildCmd = [''] * 4
          BuildCmd[0] = FixSlash(CData[TOOL_DIR].get(GCC, ''))
          BuildCmd[1] = FixSlash(CData[TOOL_DIR].get(GPP, ''))
          BuildCmd[2] = FixSlash(CData[TOOL_DIR].get(AR, ''))
          BuildCmd[3] = FixSlash(CData[TOOL_DIR].get(RANLIB, ''))
          if os.path.exists(BuildCmd[0]):
            print (Fore.MAGENTA + 'CppMagic is preparing the arguments...')
            tmrCounter = timer()

            #Incremental build
            SrcCompile = {}
            GCCFiles = []
            GPPFiles = []
            ObjLink = []
            ObjMap = {}
            os.chdir(IntDir)
            ListSource(CData, Rebuild, SrcCompile, ObjLink, ObjMap)
            os.chdir(TmpDir)
            PkgCfg = PkgConfig(CData)

            for s in SrcCompile:
              if SrcCompile[s] == 0:
                GCCFiles.append(s)
              else:
                GPPFiles.append(s)
            AllC = [s for s in ObjMap if s.lower().endswith('.c')]
            AllCpp = [s for s in ObjMap if s not in AllC]
            if AllC:
              with open(Fcompile, 'w') as GccPar:
                WriteUnixCompileFlags(GccPar, CData, GCC, PkgCfg)
            if AllCpp:
              with open(Fcompile2, 'w') as GccPar:
                WriteUnixCompileFlags(GccPar, CData, GPP, PkgCfg)
            cc_entries = []
            if AllC and os.path.exists(Fcompile):
              cc_entries.extend(BuildCompileCommandEntries(BuildCmd[0], Fcompile, {s: ObjMap[s] for s in AllC}, True))
            if AllCpp and os.path.exists(Fcompile2):
              cc_entries.extend(BuildCompileCommandEntries(BuildCmd[1], Fcompile2, {s: ObjMap[s] for s in AllCpp}, True))
            WriteCompileCommands(cc_entries)

            StaticLib = IsStaticLib(CData)
            if StaticLib:
              OutFile = NormalizeUnixStaticLib(OutFile)

            NeedBuild = bool(SrcCompile) or (not os.path.exists(OutFile))
            if NeedBuild:
              with open(FLink, 'w') as GccPar:
                # Build static library
                if StaticLib:
                  print ('Modules will be archived (static lib):')
                  if (CData.get(COMMON, {}) and (AR in CData[COMMON])):
                    for v in CData[COMMON].get(AR, []):
                      GccPar.write('{0} '.format(v.strip()))
                  if CData.get(Platform, {}) and CData[Platform].get(Configuration, {}) and (AR in CData[Platform][Configuration]):
                    for v in CData[Platform][Configuration].get(AR, []):
                      GccPar.write('{0} '.format(v.strip()))
                  GccPar.write('{0} '.format(OutFile))
                  CustomMods = False
                  ModList = []
                  if (CData.get(COMMON, {}) and (GENLIB in CData[COMMON])):
                    CustomMods = True
                    for m in CData[COMMON].get(GENLIB, []):
                      ModList.append(m)
                  if CData.get(Platform, {}) and CData[Platform].get(Configuration, {}) and (GENLIB in CData[Platform][Configuration]):
                    CustomMods = True
                    for m in CData[Platform][Configuration].get(GENLIB, []):
                      ModList.append(m)
                  if not CustomMods:
                    for o in ObjLink:
                      GccPar.write('{0} '.format(o))
                  else:
                    WriteGenlibModules(GccPar, CData, ModList, ObjLink)
                else:
                  # Link parameters
                  if CData.get(COMMON, {}):
                    for v in CData[COMMON].get(LINK, {}):
                      GccPar.write('{0} '.format(MacroResolve(v.strip())))
                  if CData.get(Platform, {}) and CData[Platform].get(Configuration, {}):
                    for v in CData[Platform][Configuration].get(LINK, {}):
                      GccPar.write('{0} '.format(MacroResolve(v.strip())))
                  if PkgCfg['Lnk']:
                    for v in PkgCfg['Lnk']:
                      GccPar.write('{0} '.format(v))
                  # Library Path
                  if CData.get(LIB_DIR, {}):
                    for v in CData[LIB_DIR]:
                      GccPar.write('-L{0} '.format(FixSlash(MacroResolve(v.strip()))))
                  if PkgCfg['Lpt']:
                    for v in PkgCfg['Lpt']:
                      GccPar.write('-L{0} '.format(v))
                  # Object Files
                  for o in ObjLink:
                    GccPar.write('{0} '.format(o))
                  # Library Files
                  if CData.get(LIB, {}):
                    for v in CData[LIB]:
                      WriteLibFlag(GccPar, v)
                  if PkgCfg['Lib']:
                    for v in PkgCfg['Lib']:
                      WriteLibFlag(GccPar, v)
                  # Runtime library path
                  if CData.get(RTLIB_DIR, {}):
                    for v in CData[RTLIB_DIR]:
                      GccPar.write('-Wl,-rpath,{0}: '.format(MacroResolve(v.strip())))

            if NeedBuild:
              print ('(Elapsed {:.1f}s)'.format(timer() - tmrCounter))
              print (Fore.MAGENTA + 'Building...')
              tmrCounter = timer()
              os.chdir(IntDir)
              Ok = 0
              if GCCFiles or GPPFiles:
                print (Fore.YELLOW + 'GCC is compiling sources...')
              if os.path.exists(Fcompile) and GCCFiles:
                Ok = CompileUnixSources(BuildCmd[0], Fcompile, GCCFiles, ObjMap, use_pipe=True)
              if os.path.exists(Fcompile2) and GPPFiles and (Ok == 0):
                Ok = CompileUnixSources(BuildCmd[1], Fcompile2, GPPFiles, ObjMap, use_pipe=True)
              if os.path.exists(FLink) and (Ok == 0):
                if StaticLib:
                  print (Fore.YELLOW + 'GCC is linking the library...')
                  if len(BuildCmd[2]) > 1:
                    Ok = OsCmd('"{0}" @"{1}"'.format(BuildCmd[2], FLink))
                    OsList(True)
                    if (Ok == 0) and CData.get(COMMON, {}) and (RANLIB in CData[COMMON]):
                      if len(BuildCmd[3]) > 1:
                        RlPar = ''
                        for v in CData[COMMON].get(RANLIB, []):
                          RlPar += '"{0}" '.format(v.strip())
                        Ok = OsCmd('"{0}" {1} "{2}"'.format(BuildCmd[3], RlPar, OutFile))
                        OsList(True)
                      else:
                        print (Fore.YELLOW + 'No RANLIB command found to update symbol table.')
                  else:
                    print (Fore.YELLOW + 'No AR command found to link statically!')
                    Ok =1
                else:
                  print (Fore.YELLOW + 'GCC is linking the binary application...')
                  Ok = OsCmd('"{0}" @"{1}"'.format(BuildCmd[1], FLink))
                  OsList(True)
              if Ok > 0:
                DumpMessages()
                print (Back.RED + ' ' + Fore.RED + Back.RESET + ' Build error! ' + Fore.RESET + '(Elapsed {:.1f}s)'.format(timer() - tmrCounter))
              else:
                print (Back.GREEN + ' ' + Fore.GREEN + Back.RESET + ' Build Ok. ' + Fore.RESET + '(Elapsed {:.1f}s)'.format(timer() - tmrCounter))
                Ret = 0
            else:
              print (Back.YELLOW + ' ' + Fore.YELLOW + Back.RESET + ' Nothing to build. ' + Fore.RESET + '(Elapsed {:.1f}s)'.format(timer() - tmrCounter))
              Ret = 0
            if args.run and (Ret == 0) and os.path.exists(OutFile):
              RunOutput(CData, OutFile)
          else:
            print (Fore.WHITE + Back.RED + 'Missing building tools!')
        else:
          print (Fore.WHITE + Back.RED + 'No GCC compiler found!')

      #                     === CLANG ===
      elif Mode == MODE_CLANG:
        print (Fore.GREEN + '-= LLVM native C C++ Objective-C compiler =-')
        #https://llvm.org/docs/CommandGuide/index.html
        print (Fore.CYAN + '[' + Command + ' ' + Platform + ' ' + Configuration + ']')
        if len(CData[TOOL_DIR]) > 0:
          BuildCmd = [''] * 4
          BuildCmd[0] = FixSlash(CData[TOOL_DIR].get(LCC, ''))
          BuildCmd[1] = FixSlash(CData[TOOL_DIR].get(LPP, ''))
          BuildCmd[2] = FixSlash(CData[TOOL_DIR].get(AR, ''))
          BuildCmd[3] = FixSlash(CData[TOOL_DIR].get(RANLIB, ''))
          if os.path.exists(BuildCmd[0]):
            print (Fore.MAGENTA + 'CppMagic is preparing the arguments...')
            tmrCounter = timer()

            #Incremental build
            SrcCompile = {}
            LCCFiles = []
            LPPFiles = []
            ObjLink = []
            ObjMap = {}
            os.chdir(IntDir)
            ListSource(CData, Rebuild, SrcCompile, ObjLink, ObjMap)
            os.chdir(TmpDir)
            PkgCfg = PkgConfig(CData)

            for s in SrcCompile:
              if SrcCompile[s] == 0:
                LCCFiles.append(s)
              else:
                LPPFiles.append(s)
            AllC = [s for s in ObjMap if s.lower().endswith('.c')]
            AllCpp = [s for s in ObjMap if s not in AllC]
            if AllC:
              with open(Fcompile, 'w') as LccPar:
                WriteUnixCompileFlags(LccPar, CData, LCC, PkgCfg)
            if AllCpp:
              with open(Fcompile2, 'w') as LccPar:
                WriteUnixCompileFlags(LccPar, CData, LPP, PkgCfg)
            cc_entries = []
            if AllC and os.path.exists(Fcompile):
              cc_entries.extend(BuildCompileCommandEntries(BuildCmd[0], Fcompile, {s: ObjMap[s] for s in AllC}, True))
            if AllCpp and os.path.exists(Fcompile2):
              cc_entries.extend(BuildCompileCommandEntries(BuildCmd[1], Fcompile2, {s: ObjMap[s] for s in AllCpp}, True))
            WriteCompileCommands(cc_entries)

            StaticLib = IsStaticLib(CData)
            if StaticLib:
              OutFile = NormalizeUnixStaticLib(OutFile)

            NeedBuild = bool(SrcCompile) or (not os.path.exists(OutFile))
            if NeedBuild:
              with open(FLink, 'w') as LccPar:
                # Build static library
                if StaticLib:
                  print ('Modules will be archived (static lib):')
                  if (CData.get(COMMON, {}) and (AR in CData[COMMON])):
                    for v in CData[COMMON].get(AR, []):
                      LccPar.write('{0} '.format(v.strip()))
                  if CData.get(Platform, {}) and CData[Platform].get(Configuration, {}) and (AR in CData[Platform][Configuration]):
                    for v in CData[Platform][Configuration].get(AR, []):
                      LccPar.write('{0} '.format(v.strip()))
                  LccPar.write('{0} '.format(OutFile))
                  CustomMods = False
                  ModList = []
                  if (CData.get(COMMON, {}) and (GENLIB in CData[COMMON])):
                    CustomMods = True
                    for m in CData[COMMON].get(GENLIB, []):
                      ModList.append(m)
                  if CData.get(Platform, {}) and CData[Platform].get(Configuration, {}) and (GENLIB in CData[Platform][Configuration]):
                    CustomMods = True
                    for m in CData[Platform][Configuration].get(GENLIB, []):
                      ModList.append(m)
                  if not CustomMods:
                    for o in ObjLink:
                      LccPar.write('{0} '.format(o))
                  else:
                    WriteGenlibModules(LccPar, CData, ModList, ObjLink)
                else:
                  # Link parameters
                  if CData.get(COMMON, {}):
                    for v in CData[COMMON].get(LINK, {}):
                      LccPar.write('{0} '.format(MacroResolve(v.strip())))
                  if CData.get(Platform, {}) and CData[Platform].get(Configuration, {}):
                    for v in CData[Platform][Configuration].get(LINK, {}):
                      LccPar.write('{0} '.format(MacroResolve(v.strip())))
                  if PkgCfg['Lnk']:
                    for v in PkgCfg['Lnk']:
                      LccPar.write('{0} '.format(v))
                  # Library Path
                  if CData.get(LIB_DIR, {}):
                    for v in CData[LIB_DIR]:
                      LccPar.write('-L{0} '.format(FixSlash(MacroResolve(v.strip()))))
                  if PkgCfg['Lpt']:
                    for v in PkgCfg['Lpt']:
                      LccPar.write('-L{0} '.format(v))
                  # Object Files
                  for o in ObjLink:
                    LccPar.write('{0} '.format(o))
                  # Library Files
                  if CData.get(LIB, {}):
                    for v in CData[LIB]:
                      WriteLibFlag(LccPar, v)
                  if PkgCfg['Lib']:
                    for v in PkgCfg['Lib']:
                      WriteLibFlag(LccPar, v)
                  # Runtime library path
                  if CData.get(RTLIB_DIR, {}):
                    for v in CData[RTLIB_DIR]:
                      LccPar.write('-Wl,-rpath,{0} '.format(MacroResolve(v.strip())))

            if NeedBuild:
              print ('(Elapsed {:.1f}s)'.format(timer() - tmrCounter))
              print (Fore.MAGENTA + 'Building...')
              tmrCounter = timer()
              os.chdir(IntDir)
              Ok = 0
              if LCCFiles or LPPFiles:
                print (Fore.YELLOW + 'Clang is compiling sources...')
              if os.path.exists(Fcompile) and LCCFiles:
                Ok = CompileUnixSources(BuildCmd[0], Fcompile, LCCFiles, ObjMap, use_pipe=True)
              if os.path.exists(Fcompile2) and LPPFiles and (Ok == 0):
                Ok = CompileUnixSources(BuildCmd[1], Fcompile2, LPPFiles, ObjMap, use_pipe=True)
              if os.path.exists(FLink) and (Ok == 0):
                if StaticLib:
                  print (Fore.YELLOW + 'Clang is linking the library...')
                  if len(BuildCmd[2]) > 1:
                    Ok = OsCmd('"{0}" @"{1}"'.format(BuildCmd[2], FLink))
                    OsList(True)
                    if (Ok == 0) and CData.get(COMMON, {}) and (RANLIB in CData[COMMON]):
                      if len(BuildCmd[3]) > 1:
                        RlPar = ''
                        for v in CData[COMMON].get(RANLIB, []):
                          RlPar += '"{0}" '.format(v.strip())
                        Ok = OsCmd('"{0}" {1} "{2}"'.format(BuildCmd[3], RlPar, OutFile))
                        OsList(True)
                      else:
                        print (Fore.YELLOW + 'No RANLIB command found to update symbol table.')
                  else:
                    print (Fore.YELLOW + 'No AR command found to link statically!')
                    Ok =1
                else:
                  print (Fore.YELLOW + 'Clang is linking the binary application...')
                  Ok = OsCmd('"{0}" @"{1}"'.format(BuildCmd[1], FLink))
                  OsList(True)
              if Ok > 0:
                DumpMessages()
                print (Back.RED + ' ' + Fore.RED + Back.RESET + ' Build error! ' + Fore.RESET + '(Elapsed {:.1f}s)'.format(timer() - tmrCounter))
              else:
                print (Back.GREEN + ' ' + Fore.GREEN + Back.RESET + ' Build Ok. ' + Fore.RESET + '(Elapsed {:.1f}s)'.format(timer() - tmrCounter))
                Ret = 0
            else:
              print (Back.YELLOW + ' ' + Fore.YELLOW + Back.RESET + ' Nothing to build. ' + Fore.RESET + '(Elapsed {:.1f}s)'.format(timer() - tmrCounter))
              Ret = 0
            if args.run and (Ret == 0) and os.path.exists(OutFile):
              RunOutput(CData, OutFile)
          else:
            print (Fore.WHITE + Back.RED + 'Missing building tools!')
        else:
          print (Fore.WHITE + Back.RED + 'No Clang compiler found!')

      #                     === EMCC ===
      elif Mode == MODE_EMCC:
        print (Fore.GREEN + '-= Emscripten Compiler Frontend =-')
        #https://emscripten.org/docs/tools_reference/emcc.html
        print (Fore.CYAN + '[' + Command + ' ' + Platform + ' ' + Configuration + ']')
        if len(CData[TOOL_DIR]) > 0:
          BuildCmd = [''] * 4
          BuildCmd[0] = FixSlash(CData[TOOL_DIR].get(ECC, ''))
          BuildCmd[1] = FixSlash(CData[TOOL_DIR].get(EPP, ''))
          BuildCmd[2] = FixSlash(CData[TOOL_DIR].get(EAR, ''))
          BuildCmd[3] = FixSlash(CData[TOOL_DIR].get(ERANLIB, ''))
          if os.path.exists(BuildCmd[0]):
            print (Fore.MAGENTA + 'CppMagic is preparing the arguments...')
            tmrCounter = timer()

            #Incremental build
            SrcCompile = {}
            ECCFiles = []
            EPPFiles = []
            ObjLink = []
            ObjMap = {}
            os.chdir(IntDir)
            ListSource(CData, Rebuild, SrcCompile, ObjLink, ObjMap)
            os.chdir(TmpDir)
            PkgCfg = PkgConfig(CData)

            for s in SrcCompile:
              if SrcCompile[s] == 0:
                ECCFiles.append(s)
              else:
                EPPFiles.append(s)
            AllC = [s for s in ObjMap if s.lower().endswith('.c')]
            AllCpp = [s for s in ObjMap if s not in AllC]
            if AllC:
              with open(Fcompile, 'w') as LccPar:
                WriteUnixCompileFlags(LccPar, CData, ECC, PkgCfg, emcc_settings=True)
            if AllCpp:
              with open(Fcompile2, 'w') as LccPar:
                WriteUnixCompileFlags(LccPar, CData, EPP, PkgCfg, emcc_settings=True)
            cc_entries = []
            if AllC and os.path.exists(Fcompile):
              cc_entries.extend(BuildCompileCommandEntries(BuildCmd[0], Fcompile, {s: ObjMap[s] for s in AllC}, False))
            if AllCpp and os.path.exists(Fcompile2):
              cc_entries.extend(BuildCompileCommandEntries(BuildCmd[1], Fcompile2, {s: ObjMap[s] for s in AllCpp}, False))
            WriteCompileCommands(cc_entries)

            StaticLib = IsStaticLib(CData)
            if StaticLib:
              OutFile = NormalizeUnixStaticLib(OutFile)

            EmccPacker = False
            NeedBuild = bool(SrcCompile) or (not os.path.exists(OutFile))
            if NeedBuild:
              with open(FLink, 'w') as LccPar:
                # Build static library
                if StaticLib:
                  print ('Modules will be archived (static lib):')
                  if (CData.get(COMMON, {}) and (AR in CData[COMMON])):
                    for v in CData[COMMON].get(AR, []):
                      LccPar.write('{0} '.format(v.strip()))
                  if CData.get(Platform, {}) and CData[Platform].get(Configuration, {}) and (AR in CData[Platform][Configuration]):
                    for v in CData[Platform][Configuration].get(AR, []):
                      LccPar.write('{0} '.format(v.strip()))
                  LccPar.write('{0} '.format(OutFile))
                  CustomMods = False
                  ModList = []
                  if (CData.get(COMMON, {}) and (GENLIB in CData[COMMON])):
                    CustomMods = True
                    for m in CData[COMMON].get(GENLIB, []):
                      ModList.append(m)
                  if CData.get(Platform, {}) and CData[Platform].get(Configuration, {}) and (GENLIB in CData[Platform][Configuration]):
                    CustomMods = True
                    for m in CData[Platform][Configuration].get(GENLIB, []):
                      ModList.append(m)
                  if not CustomMods:
                    for o in ObjLink:
                      LccPar.write('{0} '.format(o))
                  else:
                    WriteGenlibModules(LccPar, CData, ModList, ObjLink)
                else:
                  # Link parameters
                  if CData.get(COMMON, {}):
                    for v in CData[COMMON].get(LINK, {}):
                      LccPar.write('{0} '.format(MacroResolve(v.strip())))
                    for v in CData[COMMON].get(LSETTINGS, {}): # Settings
                      LccPar.write('-s {0} '.format(MacroResolve(v.strip())))

                  if CData.get(Platform, {}) and CData[Platform].get(Configuration, {}):
                    for v in CData[Platform][Configuration].get(LINK, {}):
                      LccPar.write('{0} '.format(MacroResolve(v.strip())))
                    for v in CData[Platform][Configuration].get(LSETTINGS, {}): # Settings
                      LccPar.write('-s {0} '.format(MacroResolve(v.strip())))

                  if CData.get(SHELL_FILE, {}): # Shell File
                    LccPar.write('--shell-file {0} '.format(MacroResolve(CData.get(SHELL_FILE,''))))
                  if CData.get(EMBED_FILE, {}): # Embed File
                    LccPar.write('--embed-file {0} '.format(MacroResolve(CData.get(EMBED_FILE,''))))
                    EmccPacker = True
                  if CData.get(PRELOAD_FILE, {}): # Preload File
                    LccPar.write('--preload-file {0} '.format(MacroResolve(CData.get(PRELOAD_FILE,''))))
                    EmccPacker = True

                  if PkgCfg['Lnk']:
                    for v in PkgCfg['Lnk']:
                      LccPar.write('{0} '.format(v))
                  # Library Path
                  if CData.get(LIB_DIR, {}):
                    for v in CData[LIB_DIR]:
                      LccPar.write('-L{0} '.format(FixSlash(MacroResolve(v.strip()))))
                  if PkgCfg['Lpt']:
                    for v in PkgCfg['Lpt']:
                      LccPar.write('-L{0} '.format(v))
                  # Object Files
                  for o in ObjLink:
                    LccPar.write('{0} '.format(o))
                  # Library Files
                  if CData.get(LIB, {}):
                    for v in CData[LIB]:
                      WriteLibFlag(LccPar, v)
                  if PkgCfg['Lib']:
                    for v in PkgCfg['Lib']:
                      WriteLibFlag(LccPar, v)
                  # Runtime library path
                  if CData.get(RTLIB_DIR, {}):
                    for v in CData[RTLIB_DIR]:
                      LccPar.write('-Wl,-rpath,{0} '.format(MacroResolve(v.strip())))

            if NeedBuild:
              print ('(Elapsed {:.1f}s)'.format(timer() - tmrCounter))
              print (Fore.MAGENTA + 'Building...')
              tmrCounter = timer()
              os.chdir(IntDir)
              Ok = 0
              if ECCFiles or EPPFiles:
                print (Fore.YELLOW + 'Emcc is compiling sources...')
              if os.path.exists(Fcompile) and ECCFiles:
                Ok = CompileUnixSources(BuildCmd[0], Fcompile, ECCFiles, ObjMap, use_pipe=False)
              if os.path.exists(Fcompile2) and EPPFiles and (Ok == 0):
                Ok = CompileUnixSources(BuildCmd[1], Fcompile2, EPPFiles, ObjMap, use_pipe=False)
              if os.path.exists(FLink) and (Ok == 0):
                if StaticLib:
                  print (Fore.YELLOW + 'Emcc is linking the library...')
                  if len(BuildCmd[2]) > 1:
                    Ok = OsCmd('"{0}" @"{1}"'.format(BuildCmd[2], FLink))
                    OsList(True)
                    if (Ok == 0) and CData.get(COMMON, {}) and (RANLIB in CData[COMMON]):
                      if len(BuildCmd[3]) > 1:
                        RlPar = ''
                        for v in CData[COMMON].get(RANLIB, []):
                          RlPar += '"{0}" '.format(v.strip())
                        Ok = OsCmd('"{0}" {1} "{2}"'.format(BuildCmd[3], RlPar, OutFile))
                        OsList(True)
                      else:
                        print (Fore.YELLOW + 'No RANLIB command found to update symbol table.')
                  else:
                    print (Fore.YELLOW + 'No AR command found to link statically!')
                    Ok =1
                else:
                  print (Fore.YELLOW + 'Emcc is linking the binary application...')
                  if EmccPacker:
                    os.chdir(RunDir)
                  Ok = OsCmd('"{0}" @"{1}"'.format(BuildCmd[1], FLink))
                  OsList(True)
              if Ok > 0:
                DumpMessages()
                print (Back.RED + ' ' + Fore.RED + Back.RESET + ' Build error! ' + Fore.RESET + '(Elapsed {:.1f}s)'.format(timer() - tmrCounter))
              else:
                print (Back.GREEN + ' ' + Fore.GREEN + Back.RESET + ' Build Ok. ' + Fore.RESET + '(Elapsed {:.1f}s)'.format(timer() - tmrCounter))
                Ret = 0
            else:
              print (Back.YELLOW + ' ' + Fore.YELLOW + Back.RESET + ' Nothing to build. ' + Fore.RESET + '(Elapsed {:.1f}s)'.format(timer() - tmrCounter))
              Ret = 0
            if args.run and (Ret == 0) and os.path.exists(OutFile):
              # WASM/html is not a native binary; prefer host for web products
              if OutFile.lower().endswith(('.html', '.js', '.wasm')):
                print(Fore.YELLOW + 'Use "host" command to serve EMCC output in a browser.')
              else:
                RunOutput(CData, OutFile)
          else:
            print (Fore.WHITE + Back.RED + 'Missing building tools!')
        else:
          print (Fore.WHITE + Back.RED + 'No Emcc compiler found!')

      #                     === ANDROID ===
      elif Mode == MODE_ANDROID:
        print (Fore.GREEN + '-= Android SDK =-')
        print (Fore.CYAN + '[' + Command + ' ' + Platform + ' ' + Configuration + ']')
        ToolLcc = FixSlash(MacroResolve(CData[TOOL_DIR].get(LCC, '')))
        ToolLpp = FixSlash(MacroResolve(CData[TOOL_DIR].get(LPP, '')))
        ToolAr = FixSlash(MacroResolve(CData[TOOL_DIR].get(AR, '')))
        ToolAapt = FixSlash(MacroResolve(CData[TOOL_DIR].get(AT_AAPT, '')))
        ToolJavac = FixSlash(MacroResolve(CData[TOOL_DIR].get(JAVAC, '')))
        ToolD8 = FixSlash(MacroResolve(CData[TOOL_DIR].get(AT_D8, '')))
        ToolZipAlign = FixSlash(MacroResolve(CData[TOOL_DIR].get(AT_ZIPALIGN, '')))
        ToolApkSigner = FixSlash(MacroResolve(CData[TOOL_DIR].get(AT_APKSIGNER, '')))
        print (Fore.MAGENTA + 'CppMagic is preparing the arguments...')
        tmrCounter = timer()

        #Incremental build
        SrcCompile = {}
        LCCFiles = []
        LPPFiles = []
        ObjLink = []
        ObjMap = {}
        os.chdir(IntDir)
        ListSource(CData, Rebuild, SrcCompile, ObjLink, ObjMap)
        os.chdir(TmpDir)
        PkgCfg = PkgConfig(CData)

        for s in SrcCompile:
          if SrcCompile[s] == 0:
            LCCFiles.append(s)
          else:
            LPPFiles.append(s)
        AllC = [s for s in ObjMap if s.lower().endswith('.c')]
        AllCpp = [s for s in ObjMap if s not in AllC]
        if AllC:
          with open(Fcompile, 'w') as LccPar:
            WriteUnixCompileFlags(LccPar, CData, LCC, PkgCfg)
        if AllCpp:
          with open(Fcompile2, 'w') as LccPar:
            WriteUnixCompileFlags(LccPar, CData, LPP, PkgCfg)
        cc_entries = []
        if AllC and os.path.exists(Fcompile):
          cc_entries.extend(BuildCompileCommandEntries(ToolLcc, Fcompile, {s: ObjMap[s] for s in AllC}, True))
        if AllCpp and os.path.exists(Fcompile2):
          cc_entries.extend(BuildCompileCommandEntries(ToolLpp, Fcompile2, {s: ObjMap[s] for s in AllCpp}, True))
        WriteCompileCommands(cc_entries)

        StaticLib = IsStaticLib(CData)
        if StaticLib:
          OutFile = NormalizeUnixStaticLib(OutFile)

        NeedBuild = bool(SrcCompile) or (not os.path.exists(OutFile))
        if NeedBuild:
          with open(FLink, 'w') as LccPar:
            # Build static library
            if StaticLib:
              print ('Modules will be archived (static lib):')
              if (CData.get(COMMON, {}) and (AR in CData[COMMON])):
                for v in CData[COMMON].get(AR, []):
                  LccPar.write('{0} '.format(v.strip()))
              if CData.get(Platform, {}) and CData[Platform].get(Configuration, {}) and (AR in CData[Platform][Configuration]):
                for v in CData[Platform][Configuration].get(AR, []):
                  LccPar.write('{0} '.format(v.strip()))
              LccPar.write('{0} '.format(OutFile))
              CustomMods = False
              ModList = []
              if (CData.get(COMMON, {}) and (GENLIB in CData[COMMON])):
                CustomMods = True
                for m in CData[COMMON].get(GENLIB, []):
                  ModList.append(m)
              if CData.get(Platform, {}) and CData[Platform].get(Configuration, {}) and (GENLIB in CData[Platform][Configuration]):
                CustomMods = True
                for m in CData[Platform][Configuration].get(GENLIB, []):
                  ModList.append(m)
              if not CustomMods:
                for o in ObjLink:
                  LccPar.write('{0} '.format(o))
              else:
                WriteGenlibModules(LccPar, CData, ModList, ObjLink)
            else:
              # Link parameters
              if CData.get(COMMON, {}):
                for v in CData[COMMON].get(LINK, {}):
                  Tmp = MacroResolve(v.strip()).strip()
                  if Tmp.startswith('-o'):
                    OutPath = os.path.dirname(Tmp[2:])
                    Mkd(OutPath)
                  LccPar.write('{0} '.format(Tmp))
              if CData.get(Platform, {}) and CData[Platform].get(Configuration, {}):
                for v in CData[Platform][Configuration].get(LINK, {}):
                  LccPar.write('{0} '.format(MacroResolve(v.strip())))
              if PkgCfg['Lnk']:
                for v in PkgCfg['Lnk']:
                  LccPar.write('{0} '.format(v))
              # Library Path
              if CData.get(LIB_DIR, {}):
                for v in CData[LIB_DIR]:
                  LccPar.write('-L{0} '.format(FixSlash(MacroResolve(v.strip()))))
              if PkgCfg['Lpt']:
                for v in PkgCfg['Lpt']:
                  LccPar.write('-L{0} '.format(v))
              # Object Files
              for o in ObjLink:
                LccPar.write('{0} '.format(o))
              # Library Files
              if CData.get(LIB, {}):
                for v in CData[LIB]:
                  WriteLibFlag(LccPar, v)
              if PkgCfg['Lib']:
                for v in PkgCfg['Lib']:
                  WriteLibFlag(LccPar, v)
              # Runtime library path
              if CData.get(RTLIB_DIR, {}):
                for v in CData[RTLIB_DIR]:
                  LccPar.write('-Wl,-rpath,{0} '.format(MacroResolve(v.strip())))

        if NeedBuild:
          print ('(Elapsed {:.1f}s)'.format(timer() - tmrCounter))
          print (Fore.MAGENTA + 'Building...')
          tmrCounter = timer()
          os.chdir(IntDir)
          Ok = 0
          if LCCFiles or LPPFiles:
            print (Fore.YELLOW + 'Android Clang is compiling sources...')
          if os.path.exists(Fcompile) and LCCFiles:
            Ok = CompileUnixSources(ToolLcc, Fcompile, LCCFiles, ObjMap, use_pipe=True)
          if os.path.exists(Fcompile2) and LPPFiles and (Ok == 0):
            Ok = CompileUnixSources(ToolLpp, Fcompile2, LPPFiles, ObjMap, use_pipe=True)
          if os.path.exists(FLink) and (Ok == 0):
            if StaticLib:
              print (Fore.YELLOW + 'Android Clang is linking the library...')
              if len(ToolAr) > 1:
                Ok = OsCmd('"{0}" @"{1}"'.format(ToolAr, FLink))
                OsList(True)
              else:
                print (Fore.YELLOW + 'No AR command found to link statically!')
                Ok =1
            else:
              print (Fore.YELLOW + 'Android Clang is linking the binary application...')
              Ok = OsCmd('"{0}" @"{1}"'.format(ToolLpp, FLink))
              OsList(True)
          if Ok > 0:
            DumpMessages()
            print (Back.RED + ' ' + Fore.RED + Back.RESET + ' Build error! ' + Fore.RESET + '(Elapsed {:.1f}s)'.format(timer() - tmrCounter))
          else:
            print (Back.GREEN + ' ' + Fore.GREEN + Back.RESET + ' Build Ok. ' + Fore.RESET + '(Elapsed {:.1f}s)'.format(timer() - tmrCounter))
            Ret = 0
        else:
          print (Back.YELLOW + ' ' + Fore.YELLOW + Back.RESET + ' Nothing to build. ' + Fore.RESET + '(Elapsed {:.1f}s)'.format(timer() - tmrCounter))
          Ret = 0

        if Ret == 0: # Android Package APK
          tmrCounter = timer()
          print (Fore.MAGENTA + 'Android package genetarion.')

          def PrepDir(dpath: str | Path) -> None:
            DPath = Path(dpath)
            Mkd(DPath)
            for item in DPath.iterdir():
              if item.is_dir() and not item.is_symlink():
                shutil.rmtree(item)
              else:
                item.unlink()
          def PrepFile(fpath: str | Path) -> None:
            FPath = Path(fpath)
            if FPath.is_file():
              os.remove(FPath)

          DBack = os.getcwd()
          ResComp = f'{IntDir}/res-compiled'
          FManifest = f'{ProjectDir}/AndroidManifest.xml'
          FApkBase = f'{IntDir}/base.apk'
          JavaGen = f'{IntDir}/gen'
          BuildClasses = f'{IntDir}/classes'
          PackageName, ActivityName = AndroidManifest(FManifest)
          PackageDir = PackageName.replace('.', '/')
          DexDir = f'{IntDir}/dex'
          FApkUnsigned = f'{IntDir}/unsigned.apk'
          FApkAligned = f'{IntDir}/aligned.apk'
          FApk = f'{OutDir}/{ProjectName}.apk'

          GenAPK = True
          if (not Rebuild) and os.path.exists(FApk):
            GenAPK = False
            if CData.get(COMMON, {}):
              for v in CData[COMMON].get(LINK, {}):
                Tmp = MacroResolve(v.strip()).strip()
                if Tmp.startswith('-o'):
                  if os.path.getmtime(Tmp[2:]) > os.path.getmtime(FApk):
                    GenAPK = True
                    break
            # TODO: Check for other files generated on packaging.

          if GenAPK:
            print (Fore.YELLOW + 'Android Asset Packaging Tool is compiling resources...')
            PrepDir(ResComp)
            PrepDir(JavaGen)
            PrepDir(BuildClasses)
            PrepDir(DexDir)
            PrepFile(FApkBase)
            PrepFile(FApkUnsigned)
            PrepFile(FApkAligned)
            PrepFile(FApk)

            Ok = OsCmd(f'"{ToolAapt}" compile --dir "{AndroidResources}" -o {ResComp}')
            if Ok == 0: # Asset Pack
              print (Fore.YELLOW + 'Android Asset Packaging Tool is linking resources and manifest...')
              AaptLink = (
                f'"{ToolAapt}" link -I "{AndroidPlatform}" --manifest "{FManifest}" '
                f'--min-sdk-version {AndroidAPILevel} --target-sdk-version {AndroidSDKVersion} '
                f'--java {JavaGen} -o {FApkBase}'
              )
              for FFlat in Path(ResComp).iterdir():
                if FFlat.is_file() and FFlat.suffix == '.flat':
                  AaptLink += f' {ResComp}/*.flat'
                  break
              Ok = OsCmd(AaptLink)

            if Ok == 0: # Java Compile
              print (Fore.YELLOW + 'Compiling Java sources...')
              JDebug = '-g:none'
              if Configuration == DEBUG:
                JDebug = '-g'
              Javac = (
                f'"{ToolJavac}" {JDebug} -source 17 -target 17 -classpath "{AndroidPlatform}" '
                f'-d "{BuildClasses}" "{ProjectDir}/src/java/{PackageDir}/MainActivity.java" '
              )
              Tmp = f'{JavaGen}/{PackageDir}/R.java'
              if Path(Tmp).is_file():
                Javac += ' ' + Tmp
              Ok = OsCmd(Javac)

            if Ok == 0: # Generate Dex
              print (Fore.YELLOW + 'Generating classes.dex (d8)...')
              D8Debug = '--release'
              if Configuration == DEBUG:
                D8Debug = '--debug'
              D8 = (
                f'"{ToolD8}" {D8Debug} --lib "{AndroidPlatform}" --output "{DexDir}" '
                f'"{BuildClasses}/{PackageDir}"/*.class'
              )
              Ok = OsCmd(D8)

            if Ok == 0: # Assemble APK
              print (Fore.YELLOW + 'Assembling APK...')
              shutil.copyfile(FApkBase, FApkUnsigned)
              os.chdir(DexDir)
              Ok = OsCmd(f'zip -j {FApkUnsigned} classes.dex')
              if Ok == 0:
                os.chdir(IntDir)
                Ok = OsCmd(f'zip -r {FApkUnsigned} lib/')
              os.chdir(DBack)

            if Ok == 0: # Align APK
              print (Fore.YELLOW + 'Aligning (zipalign)...')
              ZipAlign = (
                f'"{ToolZipAlign}" -P 16 -f 4 "{FApkUnsigned}" "{FApkAligned}"'
              )
              Ok = OsCmd(ZipAlign)

            if Ok == 0: # Sign APK
              print (Fore.YELLOW + 'Signing up (apksigner)...')
              ApkSigner = (
                f'"{ToolApkSigner}" sign --ks "{AndroidKeyStore}" '
                f'--ks-key-alias {AndroidKeyAlias} --ks-pass {AndroidKeyPassword} '
                f'--out "{FApk}" "{FApkAligned}"'
              )
              Ok = OsCmd(ApkSigner)

            if Ok > 0: # List Errors
              print (Back.RED + ' ' + Fore.RED + Back.RESET + ' Packaging error! ' + Fore.RESET + '(Elapsed {:.1f}s)'.format(timer() - tmrCounter))
              Err = OsError.split('\n')
              for E in Err:
                print(E)
              Ret = 1
            else:
              FWatcher = f"{TmpDir}/android_watcher.sh"
              if os.path.exists(FWatcher):
                os.remove(FWatcher)
              Component = f'{PackageName}/{ActivityName}'

              Bash = (f'#!/usr/bin/env bash\nset -euo pipefail\n'
                f'{AndroidAdbPath} logcat -c\n'
                f'echo Starting {Component}...\n'
                f'{AndroidAdbPath} shell am start -n {Component}\n'
                f'sleep 2\n'
                f'{AndroidAdbPath} logcat -v color -s {AndroidLogcatOpt} DEBUG:V AndroidRuntime:E\n'
              )
              with open(FWatcher, 'w') as Watcher:
                Watcher.write(Bash)
              OsCmd(f"chmod +x {FWatcher}")
              print (Back.GREEN + ' ' + Fore.GREEN + Back.RESET + ' Package generation Ok. ' + Fore.RESET + '(Elapsed {:.1f}s)'.format(timer() - tmrCounter))
              Ret = 0
          else:
            print (Back.YELLOW + ' ' + Fore.YELLOW + Back.RESET + ' No package generarion needed. ' + Fore.RESET + '(Elapsed {:.1f}s)'.format(timer() - tmrCounter))
            Ret = 0


  elif Command == CMD_INSTALL: # --== INSTALL ==--
    print (Fore.MAGENTA + 'Installing...')
    if not Mode:
      print(Fore.YELLOW + 'Inform a compiler! (-m option)')
      exit(1)
    if Mode == MODE_EMCC:
      Platform = WASM
    if not Platform:
      print(Fore.YELLOW + 'Inform a platform! (-p option)')
      exit(1)
    if Platform == WASM:
      Mode = MODE_EMCC
    if not Configuration:
      print(Fore.YELLOW + 'Inform a configuration! (-c option)')
      exit(1)
    print (Fore.CYAN + '[' + Mode + ' ' + Platform + ' ' + Configuration + ']')
    Ok = False
    CData = MakeEnv(CheckConfig(False))

    if Mode == MODE_ANDROID:
      Ret = 1
      FApk = f'{OutDir}/{ProjectName}.apk'
      if os.path.exists(FApk):
        Ret = ADB_Install(FApk)
      else:
        print (Fore.RED + f'Android APK [{FApk}] not found.')
    else:
      if len(CData) > 0:
        if PrjJsonLoaded:

          if CData.get(INSTALL, {}):
            if CData[INSTALL].get(PREFIX, {}) and (CData[INSTALL][PREFIX] != ''):
              if CData[INSTALL].get(OUTPUT, {}) and CData[INSTALL][OUTPUT]:
                Ok = True
              else:
                print(Fore.RED + 'No output options available for install.' + Fore.RESET)
                exit(1)
            else:
              print(Fore.RED + 'No prefix options available for install.' + Fore.RESET)
              exit(1)
          else:
            print(Fore.RED + 'No install options available.' + Fore.RESET)
            exit(1)

        else:
          print(Fore.RED + 'Cannot proceed without a project configuration file.' + Fore.RESET)
          exit(1)
      else:
        print(Fore.RED + 'Cannot proceed with bad or empty configuration file.' + Fore.RESET)
        exit(1)

      if Ok:
        Prefix = os.path.abspath(MacroResolve(CData[INSTALL][PREFIX].strip()))
        Output = []
        for o in CData[INSTALL][OUTPUT]:
          if o.get('sub_dir', {}) and (o['sub_dir'] != ''):
            ToPath = os.path.join(Prefix, MacroResolve(o['sub_dir'].strip()))
            if o.get('files', {}) and o['files']:
              for f in o['files']:
                FromFile = f.strip()
                if FromFile != '':
                  FromFile = MacroResolve(FromFile)
                  ToFile = os.path.basename(FromFile)
                  ToFile = os.path.join(ToPath, ToFile)
                  Otp = {}
                  Otp['FFrom'] = FromFile
                  Otp['FTo'] = ToFile
                  Output.append(Otp)
            else:
              print(Fore.RED + 'No files option available.' + Fore.RESET)
              exit(1)
          else:
            print(Fore.RED + 'No subdir option available.' + Fore.RESET)
            exit(1)
        if not os.path.exists(Prefix):
          os.makedirs(Prefix)
        if os.path.exists(Prefix):
          print('Installing on ' + Fore.YELLOW + Prefix)
          Count = 0
          for o in Output:
            if os.path.exists(o['FFrom']):
              OPath = os.path.dirname(o['FTo'])
              if not os.path.exists(OPath):
                os.makedirs(OPath)
              shutil.copyfile(o['FFrom'], o['FTo'])
              print('  ' + o['FFrom'] + ' -> ' + Fore.YELLOW + o['FTo'])
              Count += 1
            else:
              print('  ' + o['FFrom'] + Fore.RED + ' ( NOT FOUND )')
          print (Fore.YELLOW + '{0} files copied.'.format(Count))
          Ret = 0
        else:
          print(Fore.RED + 'Cannot create destination install path (prefix).' + Fore.RESET + '[' + ToPath + ']')
          exit(1)

  elif Command == CMD_HOST:
    HDir = args.hostdir
    if not HDir:
      HDir = os.getcwd()
    HPort = int(args.hostport) if args.hostport else 8080
    SPage = args.startpage
    if not SPage:
      SPage = 'index.html'
    Url = 'http://127.0.0.1:' + str(HPort) + '/' + SPage
    class Handler(http.server.SimpleHTTPRequestHandler):
      def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=HDir, **kwargs)
    with socketserver.TCPServer(("", HPort), Handler) as httpd:
      print('Starting http server...')
      print('Accessing ' + Url + '...')
      webbrowser.open(Url)
      httpd.serve_forever()

  else:
    print ('Invalid command ' + Fore.YELLOW + Command)

  print ('Total Time {:.1f}s'.format(timer() - tmrProcess))
  if (Ret == 0):
    if PubDir:
      if os.path.exists(OutFile):
        PubFile = os.path.join(PubDir, os.path.basename(OutFile))
        shutil.copy2(OutFile, PubFile)
  exit(Ret)
