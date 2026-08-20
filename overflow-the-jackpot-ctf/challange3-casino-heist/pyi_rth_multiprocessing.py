# Source Generated with Decompyle++
# File: pyi_rth_multiprocessing.pyc (Python 3.10)


def _pyi_rthook():
    import sys
    import multiprocessing
    import multiprocessing.spawn as multiprocessing
    _args_from_interpreter_flags = _args_from_interpreter_flags
    import subprocess
    multiprocessing.process.ORIGINAL_DIR = None
    
    def _divert_multiprocessing_helper():
        pass
    # WARNING: Decompyle incomplete

    
    def _freeze_support():
        _divert_multiprocessing_helper()
    # WARNING: Decompyle incomplete

    multiprocessing.freeze_support = multiprocessing.spawn.freeze_support = _freeze_support

_pyi_rthook()
del _pyi_rthook
