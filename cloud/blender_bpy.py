"""Stand-in for the `blender` program, built on the official `bpy` package from PyPI (for cloud machines where
download.blender.org is not reachable). Supports the options this project uses:
    -b  --factory-startup  --python-expr CODE  --python FILE  -- ARGS...
"""
import runpy
import sys
import traceback

import bpy  # noqa: F401  (must load before any script)


def main():
    argv = sys.argv[1:]
    rest = argv[argv.index("--"):] if "--" in argv else []
    head = argv[:len(argv) - len(rest)]
    sys.argv = ["blender"] + head + rest          # scripts read their own options after "--"
    i = 0
    while i < len(head):
        if head[i] == "--python-expr":
            exec(head[i + 1], {"__name__": "__main__"})
            i += 1
        elif head[i] in ("--python", "-P"):
            runpy.run_path(head[i + 1], run_name="__main__")
            i += 1
        elif head[i] not in ("-b", "--background", "--factory-startup"):
            sys.exit("blender_bpy: unsupported option " + head[i])
        i += 1


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
        sys.exit(1)
