import concurrent.futures as cf
import subprocess as sp
import pathlib as p
import sys
import os
import shutil
import filecmp

P = p.Path

# ============================================================
# CONFIGURATION
# ============================================================

root = P(__file__).resolve().parent

# Newton Dynamics 4.00 source directory
src = P(
    r'C:\Users\New User\Downloads'
    r'\glscene-newton-dynamics-a9c460c(2)'
    r'\glscene-newton-dynamics-a9c460c'
    r'\newton-4.00'
)

# RAD Studio 13
studio = P(
    r'C:\Program Files (x86)\Embarcadero\Studio\37.0'
)

b = studio / 'bin'

# Build directory
n = root / 'build'

# ============================================================
# CHECK ENVIRONMENT
# ============================================================

print('========================================')
print(' Newton Dynamics 4.00 Build')
print(' RAD Studio 13 / Win32')
print('========================================')

print('Python:', sys.version.split()[0])
print('Project:', root)
print('Newton:', src)
print('RAD Studio:', studio)
print('Build:', n)

if not src.is_dir():
    raise FileNotFoundError(
        f'Newton Dynamics directory not found:\n{src}'
    )

required_dirs = [
    src / 'sdk',
    src / 'applications' / 'ndSandbox',
    src / 'applications' / 'media',
    src / 'thirdParty',
]

for directory in required_dirs:
    if not directory.is_dir():
        raise FileNotFoundError(
            f'Required directory not found:\n{directory}'
        )

if not b.is_dir():
    raise FileNotFoundError(
        f'RAD Studio bin directory not found:\n{b}'
    )

compiler = b / 'bcc32x.exe'
linker = b / 'ilink32.exe'
implib = b / 'implib.exe'

for tool in [compiler, linker, implib]:
    if not tool.is_file():
        raise FileNotFoundError(
            f'Required RAD Studio tool not found:\n{tool}'
        )

print('Environment checks passed.')

n.mkdir(parents=True, exist_ok=True)
os.chdir(n)

# ============================================================
# PATCH FUNCTION
# ============================================================

def patch(path, old, new):
    f = n / path

    if not f.is_file():
        raise FileNotFoundError(f)

    data = f.read_bytes()

    if old not in data:
        raise RuntimeError(
            f'Patch pattern not found in {f}'
        )

    data = data.replace(old, new)

    f.write_bytes(
        b'// Adapted for C++Builder Win32\n' + data
    )

# ============================================================
# COPY AND PATCH NEWTON SDK
# ============================================================

if not P('sdk').exists():

    print('Copying Newton SDK...')

    shutil.copytree(
        src / 'sdk',
        'sdk'
    )

    f = P('sdk/dCore/ndTypes.h')

    data = f.read_bytes()

    a = data.split(
        b'#define D_LIBRARY_EXPORT'
    )[0].rfind(
        b'#if defined(_MSC_VER)'
    )

    if a <= 0:
        raise RuntimeError(
            'Cannot patch ndTypes.h'
        )

    f.write_bytes(
        b'// Adapted for C++Builder Win32\n'
        + data[:a]
        + data[a:].replace(
            b'#if defined(_MSC_VER)',
            b'#if defined(_WIN32)',
            1
        )
    )

    patch(
        'sdk/dCore/ndThread.cpp',
        b'handle = std::thread::native_handle();',
        b'handle = std::thread::native_handle()._Hnd;'
    )

    patch(
        'sdk/dCore/ndVectorScalar.h',
        b'inline ndVector Floor()',
        (
            b'inline ndVector Ceiling() const '
            b'{ return ndVector(ceilf(m_x),ceilf(m_y),'
            b'ceilf(m_z),ceilf(m_w)); }\n '
            b'inline ndVector Floor()'
        )
    )

    patch(
        'sdk/dCollision/ndBodyKinematic.cpp',
        b'const ndFastRay& ray, ndFloat32 maxT',
        b'const ndFastRay& ray, const ndFloat32 maxT'
    )

# ============================================================
# INCLUDE DIRECTORIES
# ============================================================

dirs = [
    n / 'sdk' / s
    for s in (
        'dCore '
        'dNewton '
        'dCollision '
        'dCore/tinyxml '
        'dNewton/dModels '
        'dNewton/dJoints '
        'dCollision/dMesh '
        'dNewton/dIkSolver '
        'dNewton/dModels/dVehicle '
        'dDependencies/hacd/src/VHACD_Lib/src '
        'dDependencies/hacd/src/VHACD_Lib/public '
        'dDependencies/hacd/src/VHACD_Lib/inc'
    ).split()
]

# ============================================================
# COMPILER FLAGS
# ============================================================

flags = (
    '-c '
    '-DD_USE_DEFAULT_NEW_AND_DELETE '
    '-w '
    '-D_D_CORE_DLL '
    '-D_D_NEWTON_DLL '
    '-D_D_COLLISION_DLL '
    '-D_D_TINY_DLL '
    '-DD_SCALAR_VECTOR_CLASS '
    '-D_D_SINGLE_LIBRARY '
    '-D_D_CORE_EXPORT_DLL '
    '-D_D_NEWTON_EXPORT_DLL '
    '-D_D_TINYXML_EXPORT_DLL '
    '-D_D_COLLISION_EXPORT_DLL'
).split()

# ============================================================
# COMPILE FUNCTION
# ============================================================

def build(f):

    obj = P(f.stem + '.obj')
    log = P(f.stem + '.log')

    options = []

    if f.stem == 'ndThreadSyncUtils':
        options = ['-msse2']

    if obj.exists():
        if obj.stat().st_mtime > f.stat().st_mtime:
            return True

    command = [
        str(compiler),
        *flags,
        *options,
        *['-I' + str(d) for d in dirs],
        str(f)
    ]

    result = sp.run(
        command,
        stdout=sp.PIPE,
        stderr=sp.STDOUT,
        check=False
    )

    log.write_bytes(result.stdout)

    if result.returncode != 0:
        print(
            f.name,
            'failed',
            'See:',
            log,
            flush=True
        )
        return False

    return True

# ============================================================
# COMPILE ALL
# ============================================================

def compile_all(files):

    print(
        'Compiling',
        len(files),
        'modules',
        flush=True
    )

    with cf.ThreadPoolExecutor(max_workers=9) as ex:

        results = list(ex.map(build, files))

    if not all(results):
        raise SystemExit(
            'Compilation failed. Check *.log files.'
        )

# ============================================================
# BUILD NEWTON LIBRARY
# ============================================================

files = [
    f
    for d in dirs
    for f in d.glob('*.cpp')
]

compile_all(files)

lib = b.parent / 'lib'

paths = ';'.join(
    str(lib / x)
    for x in [
        'win32c/release',
        'win32/release',
        'win32/release/psdk'
    ]
)

objs = ' '.join(
    f.stem + '.obj'
    for f in files
)

P('dll.rsp').write_text(
    f'-Tpd -aa -Gn -m -L"{paths}" '
    f'c0d32.obj {objs},'
    f'ndNewton.dll,,'
    f'import32.lib cw32mti.lib,,'
)

print('Linking ndNewton.dll...')

sp.run(
    [str(linker), '@dll.rsp'],
    check=True
)

sp.run(
    [
        str(implib),
        'ndNewton.lib',
        'ndNewton.dll'
    ],
    check=True
)

# ============================================================
# COPY SANDBOX AND THIRD PARTY
# ============================================================

for sub in [
    'applications/ndSandbox',
    'thirdParty'
]:

    if not P(sub).exists():

        shutil.copytree(
            src / sub,
            sub,
            ignore=shutil.ignore_patterns(
                'opencl',
                'swigwin',
                'tracy'
            )
        )

if not P('applications/media').exists():

    shutil.copytree(
        src / 'applications/media',
        'applications/media',
        ignore=shutil.ignore_patterns('*.exe')
    )

# ============================================================
# PATCH THIRD PARTY
# ============================================================

if not P('thirdParty/.patched').exists():

    patch(
        'thirdParty/imgui/imgui_draw.cpp',
        b'const ImVec2* points, const int points_count',
        b'const ImVec2* points, int points_count'
    )

    patch(
        'thirdParty/glatter/include/glatter/glatter_def.h',
        b'static __declspec(thread) DWORD thread_id;',
        b'static DWORD thread_id;'
    )

    patch(
        'thirdParty/glfw/src/osmesa_context.h',
        b'inline ',
        b'static inline '
    )

    P('thirdParty/.patched').touch()

# ============================================================
# ADAPT SCENES
# ============================================================

from scenes import adapt

adapt(n, src)

# ============================================================
# SANDBOX INCLUDE DIRECTORIES
# ============================================================

extra = [
    n / d
    for d in (
        'sdk/dBrain '
        'sdk/dBrain/cpuEmulation '
        'sdk/dModel '
        'sdk/dRender '
        'sdk/dRender/Backends/RenderOpenGl '
        'applications/ndSandbox '
        'applications/ndSandbox/demos '
        'applications/ndSandbox/toolbox '
        'thirdParty/imgui '
        'thirdParty/openFBX/src '
        'thirdParty/png'
    ).split()
]

dirs += extra + [
    n / 'thirdParty' / d
    for d in (
        'glfw '
        'glfw/include '
        'glfw/include/GLFW '
        'glatter/include/glatter '
        'glatter/include '
        'imgui/backends'
    ).split()
]

flags = [
    x for x in flags
    if 'EXPORT' not in x
] + ['-D_GLFW_WIN32']

# ============================================================
# SANDBOX SOURCE FILES
# ============================================================

files = [
    f
    for d in extra
    for f in d.glob('*.cpp')
]

files += [
    n / 'thirdParty' / d
    for d in (
        'imgui/backends/imgui_impl_glfw.cpp '
        'imgui/backends/imgui_impl_opengl3.cpp '
        'openFBX/src/miniz.c '
        'glatter/src/glatter/glatter.c'
    ).split()
]

files += [
    f
    for f in P('thirdParty/glfw/src').glob('*.c')
    if (
        f.name.startswith(('win32', 'wgl'))
        or f.stem in (
            'init input vulkan window '
            'context monitor egl_context'
        ).split()
    )
]

files += list(
    P('applications/ndSandbox/plaforms/opengl').glob('*.cpp')
)

files += list(
    P('applications/ndSandbox/reiforcementLearning').glob('*.cpp')
)

# ============================================================
# BUILD SANDBOX
# ============================================================

compile_all(files)

objs = ' '.join(
    f.stem + '.obj'
    for f in files
)

P('exe.rsp').write_text(
    f'-Tpe -ap -Gn -m -L"{paths}" '
    f'c0x32.obj {objs},'
    f'ndSandbox.exe,,'
    f'ndNewton.lib '
    f'opengl32.lib '
    f'glu32.lib '
    f'import32.lib '
    f'cw32mti.lib,,'
)

print('Linking ndSandbox.exe...')

sp.run(
    [str(linker), '@exe.rsp'],
    check=True
)

# ============================================================
# COPY OUTPUT FILES
# ============================================================

for name in [
    'ndNewton.dll',
    'ndSandbox.exe'
]:

    dest = P('applications') / name

    if (
        not dest.exists()
        or not filecmp.cmp(
            name,
            dest,
            shallow=False
        )
    ):

        shutil.copy2(
            name,
            dest
        )

# ============================================================
# GENERATE SANDBOX OBJECT HEADER
# ============================================================

P('SandboxObjects.h').write_text(
    ''.join(
        '#pragma link "build\\\\'
        + f.stem
        + '.obj"\n'
        for f in files
    )
)

print('========================================')
print(' BUILD COMPLETED SUCCESSFULLY')
print('========================================')
print('Output directory:', n)
print('DLL:', n / 'ndNewton.dll')
print('Sandbox:', n / 'ndSandbox.exe')