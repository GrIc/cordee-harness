import sys

from cordee import VERSION

USAGE = "usage: cordee rope [command] | cordee install | cordee --version"


def main(argv):
    if argv[:1] == ["--version"]:
        print(f"cordee {VERSION}")
        return 0
    if argv[:1] == ["rope"]:
        from cordee import rope
        return rope.main(argv[1:])
    if argv[:1] == ["install"]:
        from cordee import install
        return install.main(argv[1:])
    print(USAGE, file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
