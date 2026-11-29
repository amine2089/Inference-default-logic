
import sys


def main(argv):
    if "--demo" in argv:
        from exemples import demo
        demo()
        return 0
    if "--tests" in argv:
        try:
            import pytest
        except ImportError:
            print("pytest n'est pas installé : pip install -r requirements.txt")
            return 1
        return int(pytest.main([]))
    try:
        import tkinter  # noqa: F401
    except ImportError:
        print("Tkinter n'est pas installé.\n"
              "  Linux (Debian/Ubuntu) : sudo apt install python3-tk\n"
              "  Windows / macOS       : réinstallez Python depuis python.org\n"
              "En attendant, 'python main.py --demo' fonctionne sans interface.")
        return 1
    from interface import Application
    Application().mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
