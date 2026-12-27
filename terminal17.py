import connect16
if __name__=='__main__':
    try:
        raise SystemExit(connect16.main())
    except ValueError as exc:
        print(str(exc))
        raise SystemExit(2)
    except OSError as exc:
        print('Check the agent installation, project path and task.',type(exc).__name__)
        raise SystemExit(2)
    finally:
        if connect16.sys.stdin.isatty():
            input('Press Enter to close CodeLens.')
